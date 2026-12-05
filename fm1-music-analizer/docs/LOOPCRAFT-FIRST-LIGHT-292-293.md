# LOOPCRAFT-FIRST-LIGHT-292 / LOOPCRAFT-BP-BASS-COMMAND-293

**Fase 16D · 5 de diciembre de 2026 UTC.** Nuevo proyecto electrónico abierto, con reloj de composición y mezcla reproducibles. **PASS** para el banco de comandos en esta cadena. **BLOCKED** para entrenamiento, selección, exactitud acústica de finales y generalización. No se propone ningún cambio del motor.

## Fuente, compilación y congelación

[First Light, demo original de LoopCraft fijada en `fee5a3c`](https://github.com/storytold/loopcraft/tree/fee5a3c42c7bf7a46cdf9516befbe07ae5b1ac20), incluida por sus autores como obra original bajo la licencia del proyecto, MIT o Apache-2.0 según el manifiesto y el código de la demo. Síntesis interna, sin muestras; electrónica a 126 BPM. Un autor/proyecto y una cadena de síntesis, no grabación comercial ni reserva suficiente por sí misma. No se redistribuye código, audio, proyecto o referencias MIDI.

- Tar de la revisión: SHA-256 `a909781033b45bdb92598216d9439bed5ac87905278fd83fb4e5d634dcdf1fb1`. `Cargo.lock`: `58fa9661acaec1285ae75ee7e0c75864cb36fb9bb39c133426ab5bf403282581`. Rust 1.95.0 oficial x86-64, verificados con el manifiesto de distribución los binarios cargo/rustc y std. Dependencias fijadas por el lockfile, adquiridas con red; no se afirma una instalación offline desde cero.
- `cargo build --locked -p loopcraft-cli` en la revisión sin cambios, `CARGO_HOME` local escribible. Primer intento con caché de sistema de solo lectura falló; segundo terminó en 1m43s. Binario realmente probado SHA-256 `ee9ede697f360b86b505aa1cb035bc66015c8d96f7511c87b6fe7a7ebb0bfd79` (perfil dev optimizado con símbolos; no se exige reproducir SHA del binario desde otra ruta).
- Dos arranques independientes, sin normalización: `loopcraft-cli render --demo first-light --mode song --rate 44100 --bits 16 --tail cut -o song.wav`. Repetir con `--stems carpeta` en lugar de `-o`; exportar MIDI con `loopcraft-cli run --demo first-light -c 'file.exportMidi {"path":"song.mid","what":"song","expand":false}'`. Guardar versión, WAV, bloque PCM y MIDI; el JSON de inspección no es canónico, varió exclusivamente `monitor.memory_mb`.

## 292 · Realización y testigo de altura

Ambas ejecuciones: **1.344.000 tramas**, 44,1 kHz, estéreo, PCM16 (30,476 s), WAV y PCM exactos. Los siete archivos de inserto son idénticos entre ejecuciones y tienen la misma geometría; se renderizan en solo por inserto y conservan sus efectos. No son pistas secas ni se supone que sumen la mezcla. MIDI exacto: 635 comandos, nueve pistas musicales (+ pista de tempo), 96 PPQ, tempo 476.190 µs/negra, sin aperturas, solapamientos misma tecla/canal/pista ni cierres huérfanos en la lectura. 72 comandos de bajo y 48 de acordes en todo el proyecto. El archivo MIDI representa lo escrito, no los ecos que se oyen.

En los 12 primeros comandos de bajo del intervalo fijado (compases 4–8 desde cero), se verificó un testigo en el inserto solo: ventana Hann de 80 ms en el centro del comando si este dura al menos 80 ms, RMS ≥0,001 FS, FFT 65.536, máximo de 25 a 400 Hz. 12/12 sondas dentro de ±50 cents de la altura nominal; control de tecla +5 semitonos 0/12. No identifica instrumento en mezcla, ni fija ataque, final audible o Note Off. No se puntuaron acordes acústicamente: una ventana de máximo único no certifica alturas simultáneas. Auditoría local del par, incluyendo este test: 0,218 s y 63.140 KiB RSS, x86-64, Python 3.12.16; no cuenta render/compilación. [Manifiesto agregado](LOOPCRAFT-FIRST-LIGHT-EVIDENCE-292.json), SHA-256 `5897578551ab9abfbfb4f49e815aa763266f57648f96e634b56935e8881ed810`.

## 293 · Comparación de Basic Pitch por reloj de comando

Mismo intervalo nativo prerregistrado de 336.000 a 672.000 tramas, con mezcla de stock e inserto de bajo por separado, sin nivelación. No se mezclan brazos ni se usan stems como entradas ocultas de un selector. Basic Pitch 0.4.0, ONNX Runtime 1.20.1 CPU, modelo SHA-256 registrado; estéreo a mono, remuestreo polifásico 1:2 a 22.050 Hz, padding de media superposición y 30 frames de superposición stock, umbrales 0,5/0,3, mínima 11 tramas sin pitch bend. Emisiones selladas antes de cruzarlas con las 24 referencias MIDI de bajo. Emparejamiento uno a uno por cardinalidad máxima; altura igual y ataque ≤50 ms, nota completa exige además final dentro de máx(50 ms, 20 % de la duración de comando).

| Entrada | Emisiones totales | Altura e inicio de comando | Nota completa de comando |
|---|---:|---:|---:|
| Bajo del inserto | 26 | 15/24 | 4/24 |
| Mezcla nativa | 59 | 13/24 | 3/24 |

No se calcula precisión ni F1: otras emisiones en la mezcla carecen de etiquetas admitidas para este ensayo. Tampoco se confunde diferencia de recuentos con identidad de fuente ni error de final acústico. Inferencia x86-64: inserto 0,174 s con máximo de proceso acumulado 252.244 KiB, mezcla 0,309 s y 218.452 KiB (ejecutada primero); ambos incluyen huella de proceso, no picos exclusivos de cada archivo. No mide Pi 4. [Evidencia agregada](LOOPCRAFT-BP-BASS-EVIDENCE-293.json), SHA-256 `325ae6777dc20d35d8b380095e7dd15de9151f85a0dcda6f200b9dd43a54ae63`.

## Transferencia y siguiente decisión

Admitir **solo como banco de comandos reproducible** y como testigo parcial de altura del bajo; conserva el WAV de stock y las variantes por separado. El siguiente paso útil es una intervención causal por identidad y reloj en esta cadena, con referencias acústicas cualificadas, y repetir el protocolo en composiciones/cadenas no relacionadas antes de entrenar. No reducir mínimos o tolerancias con estos resultados, no imputar etiquetas a las emisiones fuera de alcance. `confidence:null` / `BLOCKED_FOR_SELECTION`. Rollback no aplica; no se cambiaron motores ni pesos.
