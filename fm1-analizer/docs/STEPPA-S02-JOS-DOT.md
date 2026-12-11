# STEPPA-S02-JOS-DOT — Regresión y perfil RX ONLY de ANALIZER

**Fecha:** 2026-12-07 UTC. **Resultado:** PASS de software local; ver la pestaña Checks del PR para CI remoto. **Fuera de alcance:** compatibilidad física y corrección de SCREEN. **Rama:** `test/steppa-s02-jos-dot`. No se inició S03, S07 ni S08.

## Referencias fijadas

- [Registro de autorización](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/e6a047f63a896c0090782ac2f53bde456d637a78/fm1-practice/knowledge-base/reports/STEPPA-S01-S04-CONTROL.md) en PR #142. [Informe y código aceptados de S01](https://github.com/josxtm/FM1-USB-MULTIBOOT-/tree/90ea0a993ca2ec4be93ac6ed837b87c658f9514b/docs/steppa-integration).
- ANALIZER stock: `b7140bbe28ca208aaeeb0f89859e16247735bd62`, rama `feat/fm1-analizer-android`, tar SHA‑256 `9c0fe83400bc3eead7771005a51c204b8e7e54eeeb76f790d66da844469b0ce8`. SCREEN de referencia S01: `e8c171b74c38ea83741f8a906e221286ae263b24`. SCREEN no se modifica ni se declara corregido.
- [fm1-base](https://github.com/charlesvestal/fm1-base/blob/94bfb85395073f8816bba439e72fd1acc48c9f52/device/mirror.c) (MPL-2.0) y [Big Screen](https://github.com/konsumer/foma/tree/885100f027356014b42a1d9c7d9902eb3ac41801/bigscreen) (MIT). Son referencias del formato, no binarios, estados privados ni código copiado. Vectores originales, código y perfil en contexto del módulo GPL-3.0-only.

## Implementación y límites

Hipótesis comprobable: ampliar inspección de fracciones de eventos v5 con el validador de trama BASE existente no debe introducir eventos de pantalla, MIDI incrustado, llamadas de salida ni cambios en el comportamiento gráfico previo.

- [MirrorPackets.kt](../core/src/main/kotlin/com/josxtm/fm1screen/protocol/MirrorPackets.kt): un solo desempaquetador y validación común BASE de framing/pack7 canónico, longitud LE24 y checksum del body. No se crea un decoder gráfico adicional ni se cambia el framing de Big Screen. `identify/decode` siguen limitando BASE gráfico a 0x50–0x54. `inspectBaseV5` es un punto de inspección **explícito, offline, no conectado a sesiones, puertos, UI, automatización ni exportación**. Entrada: un frame SysEx RX completo y previamente separado de la sesión por el llamador. Salida: metadatos estructurales tipados; si no hay sobre reconocible devuelve nulo, si hay candidato y falla envolvente o forma devuelve el estado correspondiente. No se interpreta el payload ni se concede soporte a un firmware.
- **0x55:** 4–128 B en múltiplos de cuatro, CIN 0/1 excluidos como reservados. La salida contiene solo número de paquetes; no certifica semántica USB-MIDI ni orden entre cables, y no reemite notas.
- **0x56:** 4 B exactos. La salida no expone el hash como identidad. No se verifica contra estados ni se solicita actualización.
- **0x57:** cabecera LE offset/total, 1–968 B de datos, total 1–6144 y fragmento íntegramente dentro del snapshot anunciado. Son límites explícitos de la revisión fijada, no negociación. La salida no incluye bytes del estado. Cada fragmento se inspecciona de forma independiente; duplicados, intercalación, solape o completitud de una transferencia no se resuelven ni se consideran restaurables. Estado final: **METADATA_ONLY_OFFLINE**, no soportado operacionalmente.
- [Perfil declarativo](../core/src/main/resources/fm1-mirror-rx-profile.json) `fm1-mirror-rx/1`: no autoactivación ni TX, geometría, capacidades por protocolo, política ante desconocidos y evidencia por transporte/familia. Sigue siendo un contrato diagnóstico **sin consumidor activo**, no una entrada al sistema de permisos. HELLO futuros conservan observabilidad 6–255 en el decoder y no acreditan capacidades. STEPPA 1.0.1 y el visor BANG BANG 1.2 permanecen sin wire instalado o captura física verificados. No se otorga autoridad basándose en el JSON.
- Ni `QueryGate.kt` ni `Analyzer.kt`, rutas de salida, SCREEN, workflows o infraestructura física se modifican. El replay observa un sumidero que falla ante el primer evento TX. ANALIZER core no tiene adaptador físico en estas pruebas: **cero eventos/intentos al sumidero y cero bytes TX** no equivale a certificar un puerto Android.

## Ensayo reproducible y resultados

[Vectores congelados](../core/src/test/resources/steppa-s02-rx-vectors.json), generador independiente [Python](../tools/generate_steppa_s02_fixtures.py) y [JUnit](../core/src/test/kotlin/com/josxtm/fm1analizer/SteppaS02Test.kt). Los valores de los oráculos gráficos se construyen desde una cuadrícula RGB565 explícita (LE, fila mayor), independientemente de las salidas Kotlin.

| Ensayo | Resultado local |
|---|---|
| JUnit core, Linux x86‑64, JDK 21, Kotlin 2.1.21, target JVM17 | 37/37 PASS: 31 pruebas heredadas y 6 nuevas. Este recuento corresponde al árbol fijado y no suma otras fases ni importador. |
| Control stock con la misma batería gráfica | 36/36 PASS: 31 heredadas + 5 métodos de casos y replay, omitiendo solo aserciones del inspector nuevo y el test del perfil. Las 71 expectativas gráficas son iguales en stock y S02. |
| Importador documental Python | 12/12 PASS. |
| Paquetes nombrados dentro de JUnit | 71 vectores: 29 inválidos, 23 ignorados, 9 gráficos, 5 HELLO, 3 panel, 1 ACK y 1 SYNC. Son aserciones parametrizadas, no 71 casos JUnit independientes. |
| V5, subconjunto de los ignorados para gráficos | 18 vectores: 6 solo metadatos, 11 forma inválida, 1 sobre inválido. Ninguno se vuelve nota, píxel o identidad. |
| Framing | 51 cortes posibles sobre un paquete válido de cada familia, con Clock F8 intercalado. Recuperación tras truncado/GAP o nueva sesión, controles de longitud, RGB565, cache/run y límites. |
| Cobertura | 7 pasos en el oráculo compartido. Dos hashes de pantalla previamente calculados comprobados; salto, pérdida, recuperación por trama RX completa, sesión nueva y Big2 SYNC parcial. |
| RX ONLY | 0 intentos al sumidero, 0 bytes TX. Sin dispositivos físicos ni adaptador vivo. |

Bytes repetibles con `python3 tools/generate_steppa_s02_fixtures.py` desde `fm1-analizer/`; la salida JSON repetida tiene SHA‑256 `08e0be32db3ecb6f97c035ba95e20e611743a16d607eedd71824e5ddd78da84c`. Perfil SHA‑256 `5dbf8132480c8c295bc62e33b797bbe9e8aa795c3db496bdad46c0783b45d03f`. [Evidencia local](./STEPPA-S02-JVM.txt). Para repetir la suite en el proyecto: `./gradlew --no-daemon :core:test` en `fm1-analizer/` con JDK 17 y entorno Gradle/SDK configurado. Ruta local ejecutada sin APK: Kotlin compiler JVM + JUnitCore sobre las fuentes core y sus recursos desde ese mismo directorio; después `python3 -m unittest discover -s tools -p 'test_import_practice_knowledge.py' -v`. El workflow ANALIZER existente ejecuta core/test, compilación Kotlin y lint según configuración, no se modifica. Próximas fases no autorizadas por un run exitoso.

## Entrega para futura S03, sin comenzarla

Usar `screenS03Oracle` del JSON. Mapear `inputLostBytes` a pérdida explícita y `closeAndNew` a cerrar/separar sesión; para ANALIZER se prueban como registro GAP y nueva instancia. Tras rollover y duplicado, cobertura vigente 57.600; tras salto, **1** (único patch nuevo); tras pérdida de ingreso, **0** aunque el último framebuffer visible conserve datos; tras frame entero RX, 57.600; nueva sesión 0, y Big2 SYNC parcial 2, no completo. La cobertura histórica de SCREEN 57.600 tras salto/pérdida es el resultado reproducido en S01, no una prueba verde de S03. El simulador de sesión no acredita tiempos, colas, BLE/USB o portabilidad física. Mantener el sumidero sin TX y la última imagen etiquetada como antigua, no eliminar funcionalidad ni inferir recuperación por SYNC, HELLO o timeout.

**Rollback:** descartar esta rama/PR sin fusionar. Ningún branch canónico se cambia. S03 requiere auditoría y nueva orden.
