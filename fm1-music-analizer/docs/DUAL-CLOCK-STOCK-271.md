# DUAL-CLOCK-STOCK-271 · Duración y atribución con PCM seco congelado

**Fase 16C / Auditoría 031 · 5 diciembre 2026 UTC.** PASS como diagnóstico reproducible, no como corrección. La hipótesis es que puntuar final de señal y fin de comando indistintamente oculta dos errores diferentes: emitir un final temporal incorrecto y elegir el reloj equivocado. Se evalúan los motores intactos para localizar obstáculos y no se obtiene del banco ninguna regla de recorte. `confidence:null/BLOCKED_FOR_SELECTION`.

## Entradas, método y controles

- Usar únicamente los dos PCM de [268](DRY-GATE-RESERVE-PREFLIGHT-268.md), proyectos CC BY de Stanley y Xcalibur según sus fichas de autor, geometría y hashes bloqueados. No stem contrafactual ni supresión durante inferencia. Supresión individual solo fija los relojes de referencia. Misma realización seca para cada motor; no afirmar mezcla natural. No se puntuó el final audible perceptual.
- Dettato 2.0.1, PyTorch 2.7.1 CPU, SoXR 0.5.0.post1 y observador de [267](OCTAVE-COMPETING-FIT-267.md), dos hilos de inferencia. Basic Pitch 0.4.0/ORT 1.20.1 CPU, mono aritmético 22,05 kHz polifásico, ONNX SHA `2c3c1d144bfa61ad236e92e169c13535c880469a12a047d4e73451f2c059a0ec`, ventanas/desfase/decodificador stock. Condiciones de licencia documentadas en 267, sin redistribución de pesos. Cachés locales; bloqueadas conexiones Python, no aislamiento de sistema operativo.
- Asignación uno a uno: altura exacta y ataque ≤50 ms en Stanley (MIDI28/31 corroborados dentro de 25 cents al comparar el oscilador activo y el pico del testigo). Xcalibur contiene varias alturas de oscilador por comando: solo parejas de **tiempo**, no nota correcta ni instrumento. Final admisible según tono y tiempo cuando corresponde: error absoluto ≤máx(50 ms, 20 % de duración de referencia), separadamente por reloj. Diferencias firmadas publicadas para el mismo conjunto de parejas por ataque. No se omitieron detecciones tonales a posteriori; se publicó también la ruta de percusión donde existe.
- El subgrave de Stanley es un sintetizador seco de un oscilador activo. No hay fuente de percusión real. El control aislado de Xcalibur tampoco tiene pista de percusión. Las emisiones de esa rama no se confirman como fuente, no se borran ni se usan para cambiar probabilidades.

| Banco, ruta | Tonales | Ataques emparejados | Fin operativo: completas o pares temporales | Fin de comando: completas o pares temporales |
|---|---:|---:|---:|---:|
| Stanley · Basic Pitch | 7 | 6/20 | 0/7/20 TP/FP/FN | 5/2/15 TP/FP/FN |
| Stanley · Dettato RAW | 36 | 16/20 | 0/36/20 | 15/21/5 TP/FP/FN |
| Stanley · Dettato GROUPED | 5 | 0/20 | 0/5/20 | 0/5/20 |
| Xcalibur · Basic Pitch | 1 | 0/6 temporales | 0/6 | 0/6 |
| Xcalibur · Dettato GROUPED | 6 | 6/6 temporales | 0/6 | 0/6 |

Stanley: BP acierta 5 finales de comando y ninguno del soporte operativo; sus errores medianos de final son +23,33 ms contra comando y −96,45 ms contra soporte sobre las mismas 6 parejas. Dettato tiene 16 ataques correctos en RAW (15 en pitch31 y uno en pitch28), pero no llega ninguno a GROUPED con la altura y el ataque correctos; ninguno con final operativo válido en RAW. Para Xcalibur el emparejamiento temporal de Dettato no implica acierto de nota: sus finales se retrasan medianamente +496,59 ms sobre soporte y +373,34 ms sobre comando. Por tanto, elegir el reloj más cercano **no** arregla la duración. Ninguno de los productos tonales de GROUPED o BP se sale del WAV en este corte; FP en la tabla no son validación en música comercial. Dettato emite **20 eventos de percusión en Stanley y 6 en Xcalibur** sin una fuente de percusión real; esto es error de ruta/atribución en el alcance seco, no identifica el algoritmo causal ni justifica un veto GM universal.

**Recursos:** BP 0,40/0,15 s para Stanley/Xcalibur después de cargar ORT; Dettato 56,80/46,02 s después de cargar, medición x86-64 por proceso. [Evidencia completa 271](DUAL-CLOCK-STOCK-EVIDENCE-271.json), SHA-256 `1b8460a1bf13f8065af30a4d3f2cf3bdeab252a68fd3e0f73cdb7afb414e3c75`. Las dos fases sellan runner y resultados antes de referenciar tiempos del proyecto. Ningún ajuste aplicado. Rollback: solo retirar el comparador documental, sin cambios a notas o pesos stock.
