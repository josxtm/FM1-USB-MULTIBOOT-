# FM1 NEXUS · informe final de la candidata 0.5.0-dev
**24 de diciembre de 2026 UTC · MWAVE-FM1 · DOTJAV · PR #280**

## 1. Dictamen ejecutivo
Se completan las cinco fases iniciales admisibles del piloto local y su entrada
única. **GO técnico para revisión independiente del piloto de solo lectura**;
**NO-GO para producción, instalación global, envío de trabajos a motores,
activación de módulos, permisos nuevos, cambios a firmware/hardware o merge.**
No es un nuevo agente, una automatización ni un sustituto de los módulos.
No se promete ejecución autónoma de tareas ajenas. Dirección no ha emitido
admisión al cierre de esta consulta. Los siguientes incrementos condicionados
(R1) requieren puertas independientes; no se declaran realizados.

## 2. Qué resuelve
NEXUS sirve para que los agentes existentes utilicen un punto común de consulta
local, comprobación y diagnóstico, con respuestas JSON, revisiones y límites
de evidencia. Inspirado en CLI-Anything, sin adoptar su Hub ni copiar su
implementación. No sustituye a los motores originales ni a CHOA/CHOCOR.

Agente autorizado → nexusctl.py → grupo fijo → fuente original fijada →
resultado JSON con alcance, estado y limitaciones → consumidor humano/AI.
Dirección conserva las aprobaciones; CHOA contrasta evidencias y CHOCOR
coordina dependencias dentro de las rutas existentes.

## 3. Fases, funciones y resultados
| Fase | Función local terminada | Evidencias |
|---|---|---|
| N1 | Inventario de perfiles, validación de planes, relectura de recibos WASM existentes, metadatos HTML/WAV | 26/26, 9 perfiles, 9 ejemplos y 9 planes; 2 recibos sintéticos equivalentes al dispatcher. |
| N2-R0 | Consulta de evidencia histórica E05/E06 | 14/14; 2 registros originales cotejados con logs; 4/9 perfiles históricos, no vivos. |
| N3-R0 | QA estática ZIP/HTML único, Leyenda gestos y recursos | 20/20; plantilla exacta, dos guías entregadas, 268 grupos y 463 fichas; CRC y bytes 2/2. Render pendiente. |
| N4-R0 | Diagnóstico temporal escalar con guardia MA y parser/reloj TRACK STUDIO originales | 19/19; 3/3 paridades, 2 rechazos esperados; sin pistas, audio, MIDI, inferencia ni admisión. |
| N5-R0 | Catálogo de descubrimiento y entrada CLI de cinco grupos | 16/16; 37 nodos, 26 proyectos, 87 relaciones exactas, cero aristas transport_verified en mapa fijado. |

Reejecución integrada en Linux x86_64, Python 3.12.16 y Node 24.24.0:
**95/95 normal y 95/95 -O**, mismas 95 pruebas, no 190 casos distintos.
Logs consolidados en n5/evidence/. No se repiten ensayos de firmware,
hardware, RP03/RP04/V08, el banco de 23 del exportador ni motores de terceros.
Las verificaciones de N1 recogen recibos previos generados por fixtures de QA,
no capturas nuevas. Pendientes gráficos no se convierten en aprobaciones.

## 4. Auditoría de origen y arquitectura
[CLI-Anything @34f5195](https://github.com/HKUDS/CLI-Anything/commit/34f519533bc175d2fe287ab8316b0dd99bb9cc43):
Apache 2.0 raíz, 79 harness y 24 herramientas externas, catálogos no
certificados. Se aprovecha la metodología de adaptación a CLI, JSON,
resultados y prueba del backend. Se descartan instalación automática desde
registro remoto, comandos dinámicos, disponibilidad asumida, persistencia
no acreditada y adopción indiscriminada. Ver AUDIT.md para fuentes y hallazgos.

FM1 UNIVERSE 1.8.0 y PROJECTS de main fijado 4723660deea399a58a010f844fc499abb5aceaad:
mapa descriptivo, no estado vivo, permisos ni destinos. NEXUS no registra
nodo nuevo. Mantiene Manager excluido y Multiboot pausado. Se reconocen
relaciones con PRACTICE, EMULATOR LAB, MUSIC ANALIZER y referencia externa
TRACK STUDIO como candidatas, no integración productiva.

## 5. Uso e instalación piloto
No instalar nada adicional de CLI-Anything. Descomprimir el paquete de
reproducción en un lugar local de confianza. Requiere Python 3.12+ Linux
(lectura de descriptores validada en 3.12.16) y Node 24 para diagnóstico N4.
No contiene firmware, motores ejecutables, audios, modelos, credenciales ni
maestros. Incluye NEXUS y snapshots públicos fijados para reproducir el banco,
no modifica los repositorios fuente. Los ocho archivos de #233 son fuentes
del contrato/validadores y dependencias del ensayo verify-only; no invocar
el dispatcher como motor. NEXUS expone exclusivamente verbos fijos.

- Core: perfiles, ejemplos, validación de solicitudes, relectura WASM,
  metadatos HTML/WAV. No lanzar motores ni validar recibos nativos.
- History: perfiles/solicitudes históricas de E05/E06; no estado vivo.
- Guide: QA de HTML o ZIP; no ejecutar scripts ni reproducir audio.
- Timing: diagnóstico abstracto; no importar música ni modificar eventos.
- Catalog: consultar mapa, nodos, conexiones y las cinco candidatas.

~~~sh
python -B fm1-nexus/nexusctl.py info
python -B fm1-nexus/nexusctl.py core emu profiles
python -B fm1-nexus/nexusctl.py history --workspace fixtures/history profiles hosted-profile-matrix.json
python -B fm1-nexus/nexusctl.py guide --workspace fixtures/guide html template.html
python -B fm1-nexus/nexusctl.py timing --workspace fm1-nexus/n4/evidence --sources fixtures/timing scalar-fixture.json
python -B fm1-nexus/nexusctl.py catalog --workspace fixtures/catalog summary
~~~

El script no instala, actualiza ni usa red. Los pines son integridad
de bytes, no firmas; no se pueden sustituir por versiones recientes sin
revisión. Utilizar solo fuentes y archivos autorizados. No certificado para
usuarios concurrentes hostiles, plataformas Windows/Android, servicio remoto
o seguridad industrial. No crea automatizaciones.

## 6. Matriz de puertas que no pueden cerrarse en este piloto
| Puerta | Estado real y siguiente requisito |
|---|---|
| Admisión N1–N5 | PENDING_REVIEW: Dirección y revisión independiente; propuesta documental de alta si se aprueba. |
| N2-R1 | BLOCKED_E05: interfaz oficial autenticada de consulta sin efectos, vinculación de trabajo/run/attempt/revisión/recibo, frescura y custodia. No reproducir transporte. |
| N3-R1 | BLOCKED_BROWSER: /usr/lib/chromium/chromium ausente, exit 127. Render de plantilla y guías autorizadas en navegador cualificado, varias resoluciones, red y errores vigilados. |
| N4-R1 | BLOCKED_CONDITIONS: revisión de productor y esquema, recibos/custodia y alineación autorizados, admisión diferencial. No falsear pin antiguo del consumidor. RP05 bloqueada, confidence:null y BLOCKED_FOR_SELECTION. |
| Emulación y hardware | NOT_EXECUTED: no nuevos arranques, firmware, transmisión, prueba física, instalación ni firma. |
| Custodia | Código/evidencia pública con SHA y PR; paquetes privados Library. Ruta canónica del propietario no visible en esta cuenta (Library path not found); carpeta NEXUS de Dropbox no localizada en FM1_FILES. Doble respaldo canónico pendiente. |

## 7. Entregas y trazabilidad
- [PR #280](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/280), rama feat/fm1-nexus-pilot-djav, base #233 ec7ea14f3c18e4c8ec4b75cd1da2f06454b3bbee. Borrador, no fusionar.
- N1 0ba6601c2653dd6b3c023f5aa5f1110361210d34; [DIR-SYNC](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/264#issuecomment-8015828394).
- N2 5bece4b553407ee3757475b5f09bc620c8e14c09; [DIR-SYNC](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/264#issuecomment-8016337466).
- N3 03b3609237db059542014b1198582699dec36175; [DIR-SYNC](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/264#issuecomment-8016578360).
- N4 3555d534cde32c93616de9b1cd90ac035199f053; [DIR-SYNC](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/264#issuecomment-8016696073).
- N5 y cierre: banco de pruebas n5/evidence/, este informe, README y CLI.
  El SHA de la entrega final se registra después del commit en #264 y la PR,
  no se intenta autorreferenciar el contenido del propio commit.

Guion N1–N5 terminado en alcance local admisible. Entrega para revisión, no
aprobación ficticia ni certificación global. Los incrementos futuros requieren
decisión específica y respetan las responsabilidades de los módulos.
