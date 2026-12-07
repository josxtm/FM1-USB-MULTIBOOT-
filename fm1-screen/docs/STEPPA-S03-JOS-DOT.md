# STEPPA-S03-JOS-DOT — Vigencia de pantalla y recuperación RX ONLY

**Fecha:** 2026-12-07 UTC. **Rama de auditoría:** `test/steppa-s03-jos-dot`. **Estado de esta instantánea:** software local aprobado; el resultado de CI y de 30 minutos de pared se publica en la PR de auditoría del mismo candidato, no se presume aquí. Sin cambios de firmware, bootloader, hardware, QueryGate, decoder, checkout de producción ni workflows. S07 no iniciado.

## Baselines y procedencia

- SCREEN remoto `feat/fm1-screen-android` recuperado: `e8c171b74c38ea83741f8a906e221286ae263b24`. SHA‑256 del tar de codeload: `8f429aae386f603bae9561356a6e9ad46b4848283132f3ad9afda4e7aa441c6a`.
- [S02 aceptada, PR #146](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/146), código y oráculo fijados en `c1578a51299d084fa30c3ef4d4f477e1935bc324`. Copia byte por byte del fixture sintético: [steppa-s02-rx-vectors.json](../core/src/test/resources/steppa-s02-rx-vectors.json), SHA‑256 `08e0be32db3ecb6f97c035ba95e20e611743a16d607eedd71824e5ddd78da84c`. Oráculo escrito independientemente del decoder. Los datos son sintéticos y licenciados GPL-3.0-only.
- [CI previo 47549740937](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47549740937): APK, JVM/lint y tablet PASS; [teléfono FAIL](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47549740937/job/145767733724) después de los ciclos de los tres modos, ruta de ajustes Colores → CUSTOM → Fondo principal → Muestras en orientación vertical. Endurance previo SKIPPED. El APK de esa ejecución no certifica el estado físico.

## Cambio de cobertura

**Hipótesis:** conservar los píxeles para visualización tras una discontinuidad conocida no obliga a conservar sus bits de cobertura. Separar estos conceptos sin cambiar formatos wire, control de sesión autorizado ni límites de la cola.

- `MirrorSession` inicia un nuevo intervalo de cobertura con `FrameBuffer.forgetCoverage()`: se invalidan posiciones conocidas y el SYNC pendiente, no los píxeles conservados ni las regiones ya listas para presentar. Cambios del epoch: salto secuencial confirmado por BASE, bytes perdidos notificados por la cola, frame inválido del protocolo activo o HELLO apagado. También se usa al renovar un refresco autorizado ya existente. Los errores desconocidos de otros protocolos no cuentan como gráficos.
- El primer patch válido tras un salto cuenta únicamente su propia área. Rollover 255→0 no es pérdida, y un duplicado inmediato no repinta. Una discontinuidad de secuencia es modular, no una medida exacta de pérdidas físicas/reordenamiento. No detectar un salto en Big Screen no prueba que no haya pérdidas: ni V1 ni V2 llevan contador de patches.
- La vista de diagnóstico informa **cobertura vigente del LCD** e indica cuándo la imagen visible puede conservar píxeles anteriores. El indicador se retira al recuperar todas las posiciones. Reconexión física modelada como cierre y nueva sesión: no se mezcla imagen, fragmentos o contador del origen previo. Mantener el último framebuffer dentro de una sesión degradada no lo convierte en captura válida después de cambiar de dispositivo.
- Big Screen V2 SYNC sigue disparando presentación; un SYNC de solo dos píxeles no suma un frame completo. Cobertura espacial no significa coherencia temporal absoluta. 0x55–0x57 siguen sin interpretación ni reenvío en SCREEN; no se copia el inspector v5 de ANALIZER. Nada activa sondeos, respuestas, keepalive, control o refresh en el ensayo pasivo.
- `LatestFrame`, `MidiIngress`, RGB565, formatos y decoder se reutilizan sin cambios. No se toca el adaptador USB/BLE, QueryGate ni el permiso de salida.

## Navegación móvil

La ruta que falló estaba en una columna con scroll vertical, con **Muestras** después del selector HSV, que captura gestos bidimensionales dentro de su canvas. Es un mecanismo plausible de interferencia con el gesto vertical del test; la captura antigua no permite afirmar que sea la única causa. Se colocó **Muestras** antes de esa superficie de arrastre. Se conservan el selector, slider, campo HEX, aplicar, cancelar, muestras y los accesos anteriores. No se relaja ni se edita el smoke test que fallaba: debe volver a alcanzar la opción, aplicar Mint y comprobar el color real. El resultado depende del CI de emulador del candidato; este cambio no se presenta como reparación acreditada de congelaciones físicas.

## Pruebas y oráculos

[SteppaS03Test](../core/src/test/kotlin/com/josxtm/fm1screen/SteppaS03Test.kt) corre sobre las clases existentes y el JSON fijado. El receptor de salida registra intentos y bytes, y aborta al primero. La prueba no abre puertos (hardware, USB, BLE y audio: no probados).

| Comprobación | Resultado local |
|---|---|
| JUnit core, OpenJDK 21, Kotlin 2.1.21, target 17; 49 descubiertas | 47 ejecutadas PASS, 2 opt-in de reloj omitidas en suite rápida. |
| Oráculo S02 | 7 pasos: 57.600 tras base/rollover, 1 tras salto, 0 tras pérdida conservando el píxel azul histórico, 57.600 tras FILL RX, 0 tras sesión nueva y 2 tras Big2 SYNC parcial. Dos imágenes comparadas por SHA-256 RGB565 (LE, fila mayor), 240×240. |
| Fragmentación y errores | 51 cortes con F8 en BASE/FS/BS; checksum inválido, HELLO apagado, fragmento incompleto descartado por pérdida antes de la cola recuperable. Duplicado, rollover y RX-only. |
| Modelo acelerado de 30 min | 90.000 ticks, 30 pérdidas inyectadas, 14 reconexiones, 90 comparaciones de los 57.600 píxeles vía `LatestFrame`; pico de cola observado 19 B/3 chunks, aparte de la pérdida sintética de entrada que supera el límite. Cero intentos y bytes TX. SHA‑256 final `a14c495a2793a1c04648df704dc99f3b456fe94325dfb67db52f7981f60c6ee8`. No es tiempo real. |
| Ejecución de pared separada | Lanzada con `FM1_S03_WALL_CLOCK=1`; exige ≥1.800.000 ms de reloj monotónico, 90.000 ticks, el mismo oráculo y desviación máxima <5 s. Su resultado se informa en la PR al finalizar. La prueba es del núcleo/receptor/renderizado por transferencia RGB565 en JVM, no de GPU Android, USB o captura física. |

Repetir desde `fm1-screen/`: suite `./gradlew --no-daemon :core:test`; duración real `FM1_S03_WALL_CLOCK=1 ./gradlew --no-daemon :core:test --tests '*SteppaS03Test.thirtyMinuteWallClockRx' --rerun`. En Linux local ejecuté compilación directa del core y sus tests con Kotlin JVM y JUnitCore. Dependencia `org.json:json:20250107` añadida **solo para tests**. La rama canónica y los artefactos de distribución no se actualizan por esta entrega. **Rollback:** descartar la rama propuesta; no fusionar antes de auditoría.
