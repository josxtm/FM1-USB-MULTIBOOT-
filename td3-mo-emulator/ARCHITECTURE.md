# Arquitectura y contrato TD3MO v0.1
Separación: motor analógico (DSP) | núcleo digital (patrones, transporte, memoria) | adaptadores MIDI/SysEx, USB lógico, CV/Gate/Sync | orquestador CLI | QA/evidencia. Backends intercambiables y aislados por proceso cuando proceda; aislamiento no sustituye auditoría de licencia.
## Contrato inicial
Comando capabilities emite JSON con schema td3mo.capabilities.v1, device td-3-mo, mode offline, estado infrastructure_only, lista de capacidades con estados unavailable/planned/verified. Ninguna capacidad se marca verified por una prueba de esquema.
Futuro request v1: request_id, backend y revision, sample_rate_hz, duration_samples, seed, eventos con sample_index y tipo, controles en unidades documentadas. Tiempo monotónico en muestras, no reloj de pared. No admitir rutas arbitrarias ni eventos de hardware por defecto. Respuesta futura: request_id, estado, versión, perfil, WAV/trace JSON, hashes SHA-256, errores y limitaciones. Tipos propuestos: note_on/off, accent, slide, clock, start/stop, control, sysex, cv, gate. Los formatos concretos de SysEx y rangos CV requieren evidencia.
## Política de prueba
Niveles: documental, fixture sintético, software ejecutado, comparación física externa, física propia. Guardar revisión, entorno, parámetros, fecha UTC, comando, resultado, hash de entradas/salidas. No devolver audio simulado como audio real ni PASS para capacidades omitidas. Error explícito para funciones no disponibles. No hay integración automática con FM1 EMULATOR LAB; se estudiará contrato universal vigente antes de F08.

## Extensión de estado 2026-12-14
capabilities v1 ahora declara prototype_offline; diagnostic_capabilities separado de objetivos hardware (software_tested_subset vs planned). CLI explícita python -m td3mo.reference REQUEST WAV REPORT. Informe td3mo.diagnostic.v1, backend reference_approximation. VirtualBank solo 0x77/0x78, rechaza otros comandos; sin transporte físico. Codec MIT upstream normaliza datos compactados, pendiente de ejecutar. Gate lógico y MIDI trazados por muestras, no voltaje CV. Futuros backends nativos no se seleccionan automáticamente.

## Sesión nativa TD3-CJ-001

El códec MIT ya se ejecutó sobre tramas sintéticas. Para ambos formatos de entrada, `td3mo.virtual.schedule` convierte los pasos en segmentos contiguos. El puente [td3mo.native](td3mo/native.py) serializa `TD3MO1`, frecuencia (44100, 48000 o 96000 Hz), número de segmentos, 20 controles en el orden de `CONTROL_DEFAULTS` y filas de longitud, nota MIDI, gate, accent, slide y trigger. Límites de 4096 segmentos y 120 segundos. Se excluyen del proceso hijo los ajustes experimentales de entorno `TB_*`.

[El adaptador C++](tools/native_voice.cpp) crea una voz por petición, aplica los controles y pasa las líneas y el contador de disparos a `tb303::Voice::setLines`. Cada segmento conserva el estado de la voz. Se utilizan los valores predeterminados de `Calibration`. La respuesta es mono F32LE, sin cabecera. La sesión verifica duración, finitud y estabilidad del hash del ejecutable. Registra pico y huella de las muestras originales antes de limitar a ±1 y redondear a PCM16 simétrico (±32767). `clipped_samples` cuenta solo valores con módulo mayor que 1. Los hashes de la [ejecución](evidence/TD3-CJ-001/report.json) permiten comparar audio y trazas con ejecuciones posteriores.

## Exportación y recibos de RC1

Productor y verificador comparten un decodificador JSON estricto. La solicitud tiene un máximo de 65 536 bytes. Se rechazan claves repetidas, valores no finitos y tipos incompatibles con la traza MIDI o Sync. El hash se calcula sobre los bytes recibidos.

La opción nativa `--prevent-clipping` conserva la señal F32 y solo si el pico excede 1 añade `pcm_export` al informe. Su campo `over_full_scale` cuenta los excesos originales y `gain` registra la atenuación lineal. `clipped_samples` cuenta recortes tras aplicar la ganancia. Interop valida esa relación, la geometría y los picos del WAV. En exportación normal comprueba también que el número de recortes declarado no supere la cantidad de muestras PCM de módulo 32767. El redondeo impide inferir el conteo exacto de excesos desde el WAV.

## Interfaces vigentes RC1 — 2026-12-15
- Descubrimiento: python -m td3mo capabilities (prototype_offline; los estados planned se refieren a objetivos amplios, no invalidan los diagnósticos software probados). Catálogo de alcance: [RC1-ACCEPTANCE.md](RC1-ACCEPTANCE.md).
- Sesión: td3mo.run con JSON de pasos o SysEx, backend explícito y ejecutable local de confianza. WAV, td3mo.trace.v1 y td3mo.session.v1. Verificación separada td3mo.interop con pines externos; no autentica por sí sola el binario.
- Banco/panel: td3mo.bank_panel.BankPanel encapsula VirtualDevice, edición por códec y relectura transaccional, 64 posiciones, snapshot persistente. Track, modo y transporte son estados de sesión. td3mo.track produce segmentos por muestras con reloj 24 PPQ interno/DIN/USB lógico; td3mo.track_audio renderiza WAV y recibo experimental propio. Sin fallback, sin persistencia de pistas originales.
- Interoperabilidad: td3mo.universal verifica un escenario de referencia y usa las fuentes exactas fijadas de LINK y contrato FM1 v1. Solo planificación de dos FM1 y fan-out lógico; no perfil admitido ni ejecución conjunta. Los cuatro vínculos del universo son descriptivos, no rutas.
- El contrato central FM1 v1 no cambia. No existe servicio MCP, endpoint remoto, transporte USB de SO ni medición eléctrica. La atenuación de exportación --prevent-clipping solo aplica a td3mo.run, no a track_audio. Consultar [guía reproducible](docs/LINUX-RC1.md) y [limitaciones](KNOWN_ISSUES.md).
