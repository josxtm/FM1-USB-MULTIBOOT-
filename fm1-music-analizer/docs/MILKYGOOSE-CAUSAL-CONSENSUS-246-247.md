# MilkyGoose: referencia causal y prueba congelada 246–247

**246: PASS técnico parcial, 24/27 contribuciones reproducibles. 247: SKIPPED como reserva positiva de DUAL-BOUNDARY-232, sin descartes por puntuación. BLOCKED_FOR_SELECTION.** No activar ni cambiar tolerancias. Nueva composición de otro productor, pero mismo linaje LMMS y sin evidencia sobre solapamiento con entrenamiento. La entrada es el [derivado tonal 245](MILKYGOOSE-ADDITIVE-RENDER-245.md), no la mezcla original ni un banco comercial.

## Reproducción de la evidencia

1. Descargar el [proyecto 23895](https://lmms.io/lsp/23895) (CC BY según la ficha, versión sin indicar), verificar su SHA en 245 y recrear los tres stems y su mezcla exacta. Cada evaluación de motor toma solamente ese WAV; los stems y los contrafactuales son medios de evaluación, no entradas del proponente.
2. En cada proyecto de stem, para cada nodo de nota con comienzo absoluto dentro de los seis compases, eliminar solo ese nodo en una copia y renderizar desde cero con el mismo LMMS 1.2.2, 44.100 Hz, estéreo F32, misma configuración y recorte `[0,496125)`. Restar copia a original en float64. Pico mínimo 0,0001 FS; abstenerse si el soporte comienza más de 20 ms antes del comando o se prolonga más de un segundo después de un final no recortado. Umbral operativo delta: −60 dB respecto al pico de la propia contribución por bloques de 220 muestras. No equiparar con percepción ni MIDI Note Off.
3. Para tamaño de recorte temporal: BPM 128, PPQN 48. Contrastar frecuencia en la parte central 20–80 % del comando con Hann por canal, FFT de 262.144 y máximos en ±25 cents de cada portadora esperada. En LMMS, [despacho de frecuencia](https://github.com/LMMS/lmms/blob/94363be152f526edba4e884264d891f1361cf54b/src/core/NotePlayHandle.cpp#L503-L515): MIDI-equivalente antes de los osciladores = `key + 69 - basenote` con afinación maestra y local cero. El creador de acordes del bajo está activo pero su ajuste [octave con rango uno](https://github.com/LMMS/lmms/blob/94363be152f526edba4e884264d891f1361cf54b/src/core/InstrumentFunctions.cpp#L36-L45) genera una sola subnota al unísono con el comando. Pads y melodía tienen capas de octava en sus osciladores, no comandos independientes. Las portadoras previstas se corroboraron, pero no se infirió una única etiqueta de altura acústica para esas voces multicapa.
4. Congelar referencias antes de inferencia. Solo el subconjunto de **nueve ataques del bajo monofónico** tiene aquí referencia puntuada de altura y límites. No adjudicar FP al resto. Usar ±50 ms e igual semitono, final dentro de max(50 ms, 20 % del gate). Contabilizar por separado límites de comando y límites acústicos operativos. Las repeticiones posteriores de las 27 omisiones confirmaron que los 24 deltas admitidos son reproducibles y que los tres rechazos de bajo cambian en otra réplica (644, 644 y 1.154 muestras-canal distintas). La entrada 245 permaneció exacta. Esto no demuestra una causa interna del renderizador.
5. Con el mismo PCM original 245, inferir Basic Pitch 0.4.0 (CPU ONNX Runtime 1.20.1, 2/1 hilos, mono media y polifásico 44,1→22,05 kHz, siete ventanas, 0,5/0,3/11) y Dettato 2.0.1 (Torch 2.7.1+cpu, 2/1 hilos, mono media a 44,1 kHz entregado a su preprocesador stock y pesos locales). Observar RAW, REPAIR y GROUPED sin modificar resultados. Ejecutar pseudocódigo [232](DETTATO-DUAL-BOUNDARY-232.md) antes de usar las referencias: 25/50 ms de coincidencia, reciprocidad, soporte exacto, 50/20 ms de guarda con GROUPED, rechazo simétrico de colisiones. Ningún ajuste.

## Resultados

| Pista | Comandos | Delta admitido y replicado | Final censurado entre admitidos |
|---|---:|---:|---:|
| Bajo | 12 | 9 | 0 |
| Pads | 3 | 3 | 1 |
| Melodía | 12 | 12 | 1 |

El bajo admitido mostró inicio operativo a 1,11–4,99 ms después del comando y final operativo 1,29–5,17 ms después del final del comando. Los otros dos buses tienen portadoras adicionales de octava; el mando no se infiere automáticamente desde sus espectros.

| Salida sobre mezcla original 245 | Emisiones totales | Ataques de bajo verificados | Completas por comando | Completas acústicas operativas |
|---|---:|---:|---:|---:|
| Basic Pitch | 53 | 9/9 | 5/9 | 6/9 |
| Dettato RAW | 30 | 0/9 | 0/9 | 0/9 |
| Dettato REPAIR | 30 | 0/9 | 0/9 | 0/9 |
| Dettato GROUPED | 28 tonales, 0 percusión | 0/9 | 0/9 | 0/9 |
| GROUPED + propuestas 232 | 28 | 0/9 | 0/9 | 0/9 |

Hubo **0 descartes por puntuación, 0 vetos de ventana y 0 propuestas**. La pérdida de estos nueve ataques de bajo en Dettato precede a REPAIR y no puede rescatarla 232: es un caso de complementariedad fuera del mecanismo, no una recuperación independiente. Denominador de cobertura de 232: cero, sin porcentaje. El recuento de completas cambia al usar un límite operativo frente al comando; la coincidencia no implica que se haya inferido un Note Off exacto. No hay matriz exhaustiva FP ni F1 de mezcla; el subconjunto de bajo no permite calcular precisión de todas las emisiones. No hubo ediciones, ni cambios de identidades o nuevas emisiones por 232.

Tiempo/RSS de proceso en x86-64: Basic Pitch 0,47 s/244,5 MiB; Dettato 66,90 s/1.588,7 MiB. No son mediciones de Raspberry Pi. Guardar [evidencia agregada](MILKYGOOSE-CAUSAL-CONSENSUS-EVIDENCE-246-247.json) SHA-256 `a767f96cb147ed9481456a0f55aa8c0efe72c5d0d6b80e9debd03db8eed22283`. Plan, referencias privadas, controladores e identidad de modelo de entrada identificados por hashes en el JSON. No se distribuyen comandos, audio, pesos ni proyectos. Dependencias/licencias: LMMS GPL, Basic Pitch Apache-2.0 y peso ONNX fijado en 230, Dettato y pesos locales según fichas fijadas en 230. Rollback: no hay cambios a revertir; devolver GROUPED stock. `confidence:null/BLOCKED_FOR_SELECTION`.
