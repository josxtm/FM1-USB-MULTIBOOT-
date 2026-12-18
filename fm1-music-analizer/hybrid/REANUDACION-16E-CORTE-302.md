# Reanudación 16E y lectura científica al corte 302

Fecha UTC: 2026-12-06. Referencia anterior de Codex: 9417048. Esta nota registra resultados recuperados y documentos consultados; no fusiona la rama documental ni modifica correctores.

## Resonance completo, Dettato stock

El proceso iniciado antes de la interrupción terminó con código 0. Se conservaban el WAV, el ZIP, el registro y el informe de recursos en el entorno temporal. Se ejecutó `summarize_fulltrack.py`, que validó la vinculación WAV/modelo y la integridad JSON/CSV/MIDI con reimportación. WAV SHA-256 `94067c79c4f15e0e6457cdaed10e875b901e5867407077b2a24d33280e5775ad`; manifiesto de modelo SHA-256 `0aaffa4a736ec77bd4085903f7fa08aad3db5b5109b84266623bcee888fd9e52`; ZIP SHA-256 `64fefb52b1ea3a2d786fcb94620a4988543fe545ce259a13a991d1631aab1bd7`.

PASS técnico acotado: 3.488 eventos JSON/CSV, cero cuarentenas, 2.725 notas MIDI y 763 abstenciones MIDI. Las emisiones originales se conservan en JSON/CSV. Tiempo 1.063,603 s; RSS máximo del árbol muestreado 4.217.761.792 B y PSS 4.217.190.400 B cada 0,5 s: no equivale al pico exacto de cgroup ni a una medición en Raspberry Pi. El comparador encontró 151 parejas, 687 emisiones exclusivas Basic Pitch, 3.337 exclusivas Dettato, 837 solapamientos y 106 candidatos de octava. No son TP/FP ni miden precisión: no se dispone de referencia exhaustiva. Las etapas RAW/REPAIR/GROUPED no se registraron separadamente. Audio y transcripciones no se publican.

## Lectura selectiva de Dot

Se consultó el commit documental fijo [380a2ff](https://github.com/josxtm/FM1-USB-MULTIBOOT-/tree/380a2ff2f6f15b3a810f8577452e880e695cf03e/fm1-music-analizer/docs), incluidos PHASE16D-CLOSURE, PHASE16F-FINAL-296-298, PHASE16G-FINAL-299-300, PHASE16H-FINAL-301-302 y DOT-TO-CODEX-HANDOFF. El cierre 16D es parcial con bloqueos, no una certificación. Los mecanismos 16F A/B y RAW-HELDOUT-REATTACK 300 no se incorporan como correctores; el aprendiz permanece aplazado por insuficiencia de referencias. Transkun 2.0.1 no recuperó omisiones comunes en estos bancos y no se incorpora al backend.

En Neon Skyline, Dot documenta para Dettato RAW 117/2/6 TP/FP/FN de ataque y 111/8/12 de nota completa, en su ámbito tonal y condiciones de evaluación; son resultados de Dot, no nuevas ejecuciones nuestras. GROUPED presenta ventajas distintas en otros bancos. No se sustituye automáticamente. Se mantienen `confidence:null` y `BLOCKED_FOR_SELECTION`.

## Bloqueo y punto de reanudación

El entorno de ejecución se desconectó al intentar guardar el resultado local; no es posible verificar si quedaron cambios locales o ejecutar las regresiones ahora. Antes de continuar, inspeccionar `git status`, commits y el contenido de QA-REPORT.md, HYBRID-ENGINE-STATUS.md y FULL-TRACK-BENCHMARK-RESULTS.json: el guardado local podría haber quedado parcial. Esta nota se ha publicado por GitHub para preservar el resultado sin sobrescribir ese posible trabajo. Verificar el CI de este commit, integrar esta evidencia en los informes sin duplicarla y ejecutar la suite cuando vuelva el entorno. Los datos temporales pueden desaparecer y deben verificarse antes de usarlos. Quedan pendientes referencias exhaustivas, evaluación RAW/REPAIR/GROUPED por canción completa, memoria por fases, paridad de música real entre arquitecturas e integración privada.

RC2 sigue congelada; la PR permanece en borrador. No se modifican Dot, PRACTICE ni el maestro privado.
