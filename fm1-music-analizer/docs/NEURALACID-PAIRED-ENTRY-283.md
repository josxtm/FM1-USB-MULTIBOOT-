# NEURALACID-PAIRED-ENTRY-283 · Cribado de WAV y piano roll de bajo sintetizado

**Fase 16D · 5 de diciembre de 2026. BLOCKED como referencia temporal de notas.** Control sintético de un timbre, no productores independientes, entrenamiento ni validación sobre grabaciones. `confidence:null` / `BLOCKED_FOR_SELECTION`.

## Hipótesis y protocolo fijado

La [ficha de NeuralAcid](https://huggingface.co/datasets/intrect/neuralacid-basslines) declara secuencias, piano rolls y WAV emparejados, 120 BPM y Vital en preset inicial. La revisión fija es `ddba74ae5efd81a995aa81e42ab0960ec5444a85` (CC BY 4.0 según ficha). Antes de ver los datos elegí el primer, mediano y último WAV de validación por orden lexicográfico (000002, 005132 y 009996). Solo se descargaron tres WAV originales, JSONL de validación, metadatos y piano rolls. No se modificaron entradas, no se replicó entrenamiento y no se asumió que la partición publicada implica independencia entre cadenas.

Se emparejó por ID y `roll_idx`; se comprobó formato f32 estéreo a 44,1 kHz, PCM/archivo y celdas monofónicas. Prueba fija sin estimación de desplazamiento: en cada celda ocupada, ventana Hann de 64 ms centrada en el punto medio nominal de una semicorchea a 120 BPM, mayor pico de 25–1.200 Hz, RMS ≥10⁻⁴ FS y desviación ≤50 cents respecto a altura nominal. Es un testigo de frecuencia por celda, no detección de notas, finales ni exactitud de motor.

## Hallazgo reproducible

| ID | Duración WAV | Fin nominal de última celda ocupada | Celdas ocupadas con ventana fuera del WAV | Celdas con apoyo de frecuencia / ocupadas |
|---|---:|---:|---:|---:|
| 000002 | 5,425 s | 6,000 s | 3 | 5/27 |
| 005132 | 7,425 s | 7,750 s | 2 | 18/43 |
| 009996 | 7,925 s | 8,000 s | 1 | 18/41 |

Las seis celdas sin ventana en el WAV y la falta de procedencia ejecutable impiden asumir que esta rejilla es el reloj acústico. Los desacuerdos de pico pueden incluir armónicos, celdas de borde o desafinación; **no** son por sí solos pruebas de errores de altura del corpus. Los tokens conservan los recuentos de notas (26/18/26), pero las celdas activas y adyacentes de igual altura no identifican ataques repetidos ni fronteras exactas. El endpoint público del repositorio del generador enlazado por el autor devolvió 404 al consultar; no prueba que el código no exista en otras ubicaciones. No se aplicaron desplazamientos a posteriori ni se ejecutaron motores con etiquetas dudosas. El corpus permanece como posible control de señal, no como reserva musical ni con un Note Off presunto.

[Evidencia 283](NEURALACID-PAIRED-ENTRY-EVIDENCE-283.json), SHA-256 `d19136baa074685b91792b66f5f928973cc4b4d0296d524099dff18d8c78067d`. Análisis local con NumPy/SciPy x86-64, sin ponderaciones o entrenamiento nuevo. No se redistribuyen WAV, piano rolls ni secuencias. Rollback: omitir el banco. Próxima puerta: una realización de otra cadena con señales de comando y audio sincronizadas o con marcas por nota verificadas, no empezar a utilizar NeuralAcid como verdad por comodidad.
