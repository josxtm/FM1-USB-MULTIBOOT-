# ZYN-COARSE-OCTAVE-105: registro de despacho frente a altura sintetizada

**PASS para la separación de referencias y el diagnóstico causal. BLOCKED como corrector para audio sin procedencia.** Fase 12 científica, 04/12/2026. No implica certificación de fidelidad global ni modifica el maestro, el hardware o la PR #119.

## Hipótesis y protocolo

Una octava detectada por debajo de un comando podría ser una emisión real del sintetizador antes del reparador, en vez de un error del transcriptor. **Namitryus, K-Project**, demo de [LMMS 1.2.2](https://github.com/LMMS/lmms/releases/tag/v1.2.2), licencia CC BY-NC según LICENSES.TXT incluido (versión no especificada). Pista XML 14, distinto preset y ventana a los reataques del corte103, mismo productor; no es una reserva independiente. Patrón en posición 17472, 16 pares de octavas simultáneas, 12 ticks por comando, 138 BPM (48 ticks por negra). Se conserva el formato y nivel del preset, se aíslan la pista y el patrón, se añade preroll de 48 ticks y se desactiva FX/arp/acordes externos. Sin tocar la pista original. El comando original y el evento despachado se congelan; el esquema no deduce instrumentos desde una etiqueta GM.

- **L/U:** partes grave/aguda del mismo patrón, render separadamente y dos repeticiones PCM idénticas por cada parte. **D:** disparo nativo de ambos comandos en una instancia; dos renders difieren (0.756 de RMS relativo). Congelado uno. **S:** suma exacta L+U; **W:** misma fase y audio base, solo escala L ×0,125 (−18,06 dB). S **no** es idéntico al render nativo D (RMS relativo 1.539); no se concluye no linealidad de síntesis a partir de esa diferencia con D no determinista.
- **C:** extensión causal separada, mismo U y sus referencias de comando; solo cambia el parámetro global de afinación gruesa del preset. Las dos realizaciones de C coincidieron bit a bit. No se toca el resto del manifiesto congelado.
- Un control con gate largo de 96 ticks por cada altura se renderizó con parámetro original y con el único cambio (15360 → 0). Es un control de altura, no referencia temporal de las otras señales. En ventana 0,56–1,09 s (Hann a 44,1 kHz, FFT de 131.072), los picos locales son: grave **30,954 → 61,572 Hz**; agudo **61,572 → 123,143 Hz** (armónico dominante ≈984,81 Hz en el segundo parche modificado, no su fundamental objetivo). La segunda ventana 0,60–1,00 s corrobora el resultado. Dos configuraciones que comparten pico de aproximadamente 61,6 Hz aquí no son PCM idénticas (RMS residual 0.0419); eso no demuestra que podamos reconstruir su comando en audio arbitrario.

### Ruta y contrato de datos

[LMMS, despacho de pista](https://github.com/LMMS/lmms/blob/94363be152f526edba4e884264d891f1361cf54b/src/core/InstrumentTrack.cpp#L384-L408) aplica base y pitch maestro; en esta pista, base57 y maestro cero dejan el número de la tecla XML al despachar. [LocalZynAddSubFx](https://github.com/LMMS/lmms/blob/94363be152f526edba4e884264d891f1361cf54b/plugins/zynaddsubfx/LocalZynAddSubFx.cpp#L223-L235) pasa la tecla sin una conversión C0 universal. [ADnote](https://github.com/LMMS/lmms/blob/94363be152f526edba4e884264d891f1361cf54b/plugins/zynaddsubfx/zynaddsubfx/src/Synth/ADnote.cpp#L60-L66) usa la afinación global; [getdetune](https://github.com/LMMS/lmms/blob/94363be152f526edba4e884264d891f1361cf54b/plugins/zynaddsubfx/zynaddsubfx/src/Misc/Util.cpp#L66-L81) decodifica un índice de octava firmado. Para la configuración atestada del banco, 15360//1024=15 → −1 octava; resto 0 y fine 8192 → 0. El control 0 da desplazamiento 0. Los detunes de voces individuales pueden cambiar o ensanchar picos: el análisis no afirma una sinusoide pura.

Conservar cuatro campos distintos: tecla nominal LMMS, tecla despachada, proxy acústico de **altura** con procedencia y altura predicha. Pseudocódigo de QA, no de inferencia: con cadena/preset comprobados, anotar por separado `altura_objetivo = tecla_despachada + 12 * octava_global` solo en los dos estados calibrados, con verificación física. En una mezcla desconocida o si cambia voz, base, afinación o ruta, **abstenerse**. Un pico en la altura de otro comando no demuestra que ese otro comando exista.

## Evaluación

TP/FP/FN por asignación uno a uno (altura exacta, inicio ≤50 ms, fin ≤máx. de 50 ms o 20 % del gate). Conteos de ambos ejes cotejados con mir_eval 0.8.2. El eje físico usa la altura corroborada por el control con gate largo y **conserva los tiempos de comando**; no certifica finales audibles, ataques medidos por oído ni reconstrucción de MIDI original. Este contraste secundario se computa aparte con la fuente física fijada, no reemplaza ni mejora retrospectivamente el resultado frente al comando.

| Señal | Etapa o motor | Comando inicio | Comando completa | Proxy inicio | Proxy completa | Fuera de WAV |
|---|---|---|---|---|---|---:|
| L | Dettato RAW | 0/16/16 | 0/16/16 | 16/0/0 | 16/0/0 | 0 |
| L | Dettato REPAIR | 0/16/16 | 0/16/16 | 16/0/0 | 16/0/0 | 0 |
| L | Dettato GROUPED | 0/16/16 | 0/16/16 | 16/0/0 | 16/0/0 | 0 |
| L | Basic Pitch | 0/1/16 | 0/1/16 | 0/1/16 | 0/1/16 | 0 |
| L | v2.77 | 0/2/16 | 0/2/16 | 0/2/16 | 0/2/16 | 0 |
| U | Dettato RAW | 0/46/16 | 0/46/16 | 16/30/0 | 16/30/0 | 0 |
| U | Dettato REPAIR | 0/32/16 | 0/32/16 | 16/16/0 | 16/16/0 | 0 |
| U | Dettato GROUPED | 0/21/16 | 0/21/16 | 16/5/0 | 16/5/0 | 0 |
| U | Basic Pitch | 0/10/16 | 0/10/16 | 8/2/8 | 1/9/15 | 0 |
| U | v2.77 | 0/7/16 | 0/7/16 | 0/7/16 | 0/7/16 | 0 |
| S | Dettato RAW | 16/19/16 | 16/19/16 | 32/3/0 | 32/3/0 | 0 |
| S | Dettato REPAIR | 16/19/16 | 16/19/16 | 32/3/0 | 32/3/0 | 0 |
| S | Dettato GROUPED | 16/16/16 | 16/16/16 | 32/0/0 | 32/0/0 | 0 |
| S | Basic Pitch | 3/1/29 | 0/4/32 | 3/1/29 | 0/4/32 | 0 |
| S | v2.77 | 1/3/31 | 1/3/31 | 0/4/32 | 0/4/32 | 1 |
| W | Dettato RAW | 16/34/16 | 16/34/16 | 16/34/16 | 16/34/16 | 0 |
| W | Dettato REPAIR | 16/20/16 | 16/20/16 | 16/20/16 | 16/20/16 | 0 |
| W | Dettato GROUPED | 16/4/16 | 16/4/16 | 16/4/16 | 16/4/16 | 0 |
| W | Basic Pitch | 9/1/23 | 2/8/30 | 9/1/23 | 2/8/30 | 0 |
| W | v2.77 | 0/6/32 | 0/6/32 | 0/6/32 | 0/6/32 | 0 |
| D | Dettato RAW | 16/18/16 | 16/18/16 | 32/2/0 | 32/2/0 | 0 |
| D | Dettato REPAIR | 16/18/16 | 16/18/16 | 32/2/0 | 32/2/0 | 0 |
| D | Dettato GROUPED | 16/16/16 | 16/16/16 | 32/0/0 | 32/0/0 | 0 |
| D | Basic Pitch | 2/2/30 | 1/3/31 | 2/2/30 | 1/3/31 | 0 |
| D | v2.77 | 1/3/31 | 1/3/31 | 0/4/32 | 0/4/32 | 0 |
| C | Dettato RAW | 16/0/0 | 16/0/0 | 16/0/0 | 16/0/0 | 0 |
| C | Dettato REPAIR | 16/0/0 | 16/0/0 | 16/0/0 | 16/0/0 | 0 |
| C | Dettato GROUPED | 16/0/0 | 16/0/0 | 16/0/0 | 16/0/0 | 0 |
| C | Basic Pitch | 9/6/7 | 3/12/13 | 9/6/7 | 3/12/13 | 0 |
| C | v2.77 | 2/7/14 | 2/7/14 | 2/7/14 | 2/7/14 | 0 |

**Preservación de identidades completas en el eje físico:**
- L: REPAIR 16/0/0→16/0/0 (+0/−0 identidades); GROUPED 16/0/0→16/0/0 (+0/−0).
- U: REPAIR 16/30/0→16/16/0 (+0/−0 identidades); GROUPED 16/16/0→16/5/0 (+0/−0).
- S: REPAIR 32/3/0→32/3/0 (+0/−0 identidades); GROUPED 32/3/0→32/0/0 (+0/−0).
- W: REPAIR 16/34/16→16/20/16 (+0/−0 identidades); GROUPED 16/20/16→16/4/16 (+0/−0).
- D: REPAIR 32/2/0→32/2/0 (+0/−0 identidades); GROUPED 32/2/0→32/0/0 (+0/−0).
- C: REPAIR 16/0/0→16/0/0 (+0/−0 identidades); GROUPED 16/0/0→16/0/0 (+0/−0).

En aislamiento L, Dettato detecta 16/0/0 antes del reparador frente a la altura acústica objetivo, mientras el eje de comando produce 0/16/16. La octava de salida no nace en REPAIR. En U, una nota a la altura del **comando** de L es compatible con el preset U sonando por separado; no confirma la capa L. Basic Pitch aislado U: 0/10/16 comando frente a 8/2/8 proxy. El 100 % aislado de un eje/etapa no describe el banco completo ni es una mejora de producto.

S→W cambia solo el nivel de L, no comandos: **Dettato pasa de 32/0/0 a 16/4/16** de nota completa en el eje proxy. En S, GROUPED elimina tres eventos redundantes de la misma altura a 1,0–27,0 ms del vecino conservado sin perder identidades. Las 16 omisiones de capa grave ya existen en RAW tras atenuar L; REPAIR elimina 14 FP y GROUPED otros 16 en W y conserva las 16 identidades presentes. El eje de comando cuenta las 16 del agudo físico como si correspondiesen a L, de modo que no detecta esa pérdida. Los balances por identidad de cada capa se conservan en el manifiesto. En Basic Pitch hay +7 y −1 ataques de capa aguda en el eje proxy mientras no se recupera ningún ataque de capa grave (no confundir +6 netos con cero regresiones). Al cambiar únicamente el parámetro del preset U → C, las 16 detecciones completas correctas de Dettato bajo el proxy pasan de p35 a p47 ya en RAW; la corrección por etapa no crea el salto. En U, REPAIR reduce 30 FP a 16 y GROUPED a 5, conservando esas 16 identidades. En C concuerdan los ejes, y Dettato conserva 16/16 en las tres etapas.

## Reproducción

AppImage de LMMS v1.2.2 SHA-256 `6cdc45a0699b8cd85295c49bcac03fcce6f3d8ffd7da23d646d0cb4258869b76`; fuente MMPZ SHA-256 en el [manifiesto](ZYN-COARSE-OCTAVE-105.json). Extraer qCompress zlib después de 4 bytes, aislar pista y patrón, generar L/U eliminando solo un miembro por par, preservar velocidad y duración; desplazar el patrón a 48 ticks. Renderizar con `QT_QPA_PLATFORM=offscreen SDL_AUDIODRIVER=dummy AppRun render input.mmp -a -s 44100 -x 1 -o output.wav`. Usar PCM f32 estéreo (153.344 muestras); no comparar solo hash de RIFF ni forzar igualdad de D al rerenderizar. Para L/U/S/W/C se puede contrastar el hash de PCM y regresar si hay diferencias. Para D se requiere conservar la realización exacta, no rediseñar referencias.

Dettato 2.0.1/Torch2.7.1 CPU (modelos stock fijados en los cortes anteriores), BP0.4.0/ONNXRuntime1.20.1 (SHA `2c3c1d144bfa61ad236e92e169c13535c880469a12a047d4e73451f2c059a0ec`), v2.77 intacto. Python3.12, NumPy2.2.6. Sin conexiones durante la inferencia vía auditoría Python. Dettato mono/16 kHz, BP mono/22.050 Hz con umbrales .50/.30 y mínimo 11 frames, v2.77 estéreo/16 kHz BPM conocido. Dettato: mediana 34.78 s, RSS pico 1609 MiB; Basic Pitch: mediana 0.08 s, RSS pico 231 MiB; v2.77: mediana 4.46 s, RSS pico 386 MiB. RSS en el proceso, no memoria incremental. El informe no distribuye audio, partituras, presets, pesos ni código privado. No se propone editar alturas ni aplicar una calibración universal. `confidence:null` y `BLOCKED_FOR_SELECTION`.

SHA-256 del manifiesto sanitizado: `5dda6e64e56955c7dae9d0f8625340b5f544752d57225b75c705a02efe44051d`.
