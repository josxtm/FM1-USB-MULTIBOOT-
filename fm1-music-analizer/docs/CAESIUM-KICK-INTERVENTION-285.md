# CAESIUM-KICK-INTERVENTION-285 · Testigo causal para la atribución de bombo

**PASS técnico acotado:** tres testigos acústicos del stem de bombo se corresponden con emisiones de Dettato en el reloj correcto de dos sumas controladas. **BLOCKED** para clasificación automática, entrenamiento o puntuación del máster. Fase 16D, 5 de diciembre de 2026 UTC.

## Hipótesis y protocolo

Desplazar solo el bombo en una **realización derivada** permite medir si las emisiones de kit con nota MIDI 36 acompañan esa contribución física o permanecen en la posición del sintetizador. No es un método de separación operativo: el stem es testigo de evaluación y no lo recibe el decisor. La [falta de reloj común acreditado en el máster](CAESIUM-STEM-CLOCK-284.md) no se reinterpreta ni se corrige.

[Caesium, Software-Entwicklungskit](https://github.com/ichbinsoftware/everythingisremixed/tree/7503f389b840497702da323309540852c7639fd9), revisión `7503f389b840497702da323309540852c7639fd9`, CC0 1.0. Decodificar KICK y MINILOGUE_SYNTH a estéreo float32/48 kHz con FFmpeg 7.1.5 y verificar hashes del 284. En los primeros 216 s, elegir **el primer bloque de seis segundos** empezando en múltiplo de seis con ≥4 bins de 50 ms de ambas fuentes y ≥4 solo sintetizador, RMS por pista ≥0,003 FS. Sin usar emisiones para elegir. Resultó el intervalo 168–174 s del reloj de los stems, 18 bins de ambas fuentes y 102 solo sintetizador. Cuatro brazos: `0,5K`, `0,5S`, `0,5K+0,5S`, `0,5K[t−12.000]+0,5S` con relleno cero y corte; 288.000 tramas exactas por brazo, sin ajustes de normalización ni desfase adicional.

Testigos acústicos fijados antes de mirar resultados: primera ventana de 5 ms RMS ≥0,003 FS después de seis ≤0,001, ataques en [0,100;5,650) s, separación mínima 150 ms. El retardo de 250 ms modifica solo el reloj del testigo de bombo. Aceptación técnica si hay al menos tres ataques elegibles y cada mezcla logra ≥1 pareja más en su reloj real que en el contrario; matching uno a uno ±50 ms. No tratar los ataques no adjudicados como falsos positivos sin corroboración. Además, comparar por nota/inicio las emisiones válidas de cada motor frente al mismo motor en el sintetizador aislado; estos pares no acreditan identidades musicales.

## Ejecución y resultado

Basic Pitch 0.4.0/ORT 1.20.1 CPU, audio medio de canales, remuestreo polifásico 147/320, ONNX stock, ventanas de solape de 30 tramas y umbrales 0,5/0,3/duración mínima 11. Dettato 2.0.1/Torch 2.7.1+cpu con observador de solo lectura usado en 278 y cuatro pesos locales intactos. Emisiones selladas antes de cruzarlas con el testigo; versiones, hashes de modelos y dependencias en evidencia. Licencias declaradas: Basic Pitch Apache-2.0 y Dettato Apache-2.0 para código y pesos; no se equiparan términos de los datos de entrenamiento.

| Brazo | Basic Pitch | RAW / REPAIR / GROUPED | KIT / kit nota 36 | Testigos en reloj nativo / +250 ms |
|---|---:|---:|---:|---:|
| Bombo aislado | 0 | 0 / 0 / 6 | 6 / 3 | 3 / 0 |
| Sintetizador aislado | 22 | 65 / 53 / 57 | 6 / 6 | 0 / 1 |
| Mezcla sin retardo | 24 | 65 / 54 / 55 | 3 / 3 | 3 / 0 |
| Mezcla con bombo desplazado | 22 | 71 / 58 / 64 | 7 / 4 | 0 / 3 |

Tres, dos y una emisiones GROUPED de los brazos sintetizador, mezcla y mezcla desplazada están fuera de soporte o son inválidas; se conservan en recuento pero no en las correspondencias. En mezcla desplazada hay **una** nota 36 más que las tres testificadas: no se le asigna fuente. El sintetizador aislado produce **seis** notas 36 de kit sin que exista un stem de bombo en ese brazo; una coincide por casualidad temporal con la posición de un testigo desplazado. Esto separa observación acústica, etiqueta y presencia de la fuente física; no dice que cada emisión sea una nota falsa. La comparación con el sintetizador aislado entrega 20/22 coincidencias Basic Pitch para cada mezcla, y 46/48 y 48/48 GROUPED sin kit, respectivamente; son concordancias de motor, no precisión. No medir F1 global, sensibilidad global, afinación o Note Off porque no hay referencia exhaustiva.

x86-64: Basic Pitch 0,13–0,21 s de inferencia por brazo, máximo acumulado del proceso 234.024 KiB; Dettato 35,40–37,54 s y máximo 1.736.488 KiB. No son resultados físicos de Raspberry Pi 4 ni mediciones de memoria de servicio.

## Transferencia y límites

Transferible como **QA causal de atribución**: un clasificador futuro debe conservar las tres asociaciones positivas y abstenerse ante las emisiones sin fuente corroborada; no eliminar por programa GM, ni confundir una coincidencia de 50 ms con identidad física. Esta dupla es una sola obra y cadena derivada, no un banco independiente exhaustivo ni etiquetas para `FM1-EMITTED-CANDIDATE-DATASET`. Sin cambio del baseline, `confidence:null` y `BLOCKED_FOR_SELECTION`. Rollback: omitir esta prueba; no hay código de producción que revertir.

[Geometría, resultados, sellos y recursos](CAESIUM-KICK-INTERVENTION-EVIDENCE-285.json), SHA-256 `1a8902cdf76146a36a57134536c2afc0d4357537bad9cec0ed8a4da42c88bf35`; [testigo de tres ataques](CAESIUM-KICK-WITNESS-EVIDENCE-285.json), SHA-256 `bfd0a8d4e81fdf51837d38e354c122e624564b0867d5dc50164b2dfcf45d5ec2`; planes congelados `9be4ad7905cde13256d10e38ee38d729d5dedd03cd0ecce9859a2faab8fce846` y `66f0bb3771efcb86533e710f2195e26093bad21d95cc37782f60a1e9db89606c`. Solo agregados, sin clips, notas individuales, referencias o pesos.
