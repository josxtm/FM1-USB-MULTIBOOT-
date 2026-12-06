# Fase 17F · Protocolo previo · Auditoría 052

Base `e3f4450` (311-DOTJAV). Una sola prueba congelada: **innovación de fase
armónica con confirmación de ganancia** sobre PCM, solo como diagnóstico de
ataque dentro de la prolongación stock de una misma altura. El objetivo es
detectar fronteras acústicas, no confundirlas con comandos del secuenciador.

Leídas [External Intelligence](../external-intelligence-v1.0.md) y
[311](../phase17e-dotjav/RESULT-311-DOTJAV.md). [Duxbury et al., DAFx
2003](https://www.dafx.de/paper-archive/details/0tcHajFEIBBM9iMBk2kNnA)
justifica comparar lo observado con la fase esperable, no reciclar picos
neuronales. [Cheng, Dixon y Mauch, EUSIPCO 2015](https://www.eecs.qmul.ac.uk/~simond/pub/2015/ChengDixonMauch-EUSIPCO2015-NoteTracking-postprint.pdf)
modelan estados físicos para separar repeticiones de piano; no transferimos
sus plantillas al sintetizador. La estimación EG+LFO de [DAFx
2009](https://dafx.de/paper-archive/2009/papers/paper_89.pdf) fundamenta
testar modulación, no usar envolvente bruta como prueba de nota.

## Congelación y criterio

1. Mono a 11025 Hz por resampling polifásico; hop de 22 muestras. Para las
   cuatro primeras armónicas de cada altura presente en GROUPED, estimar
   fasores con Hann de ~26 ms. Extrapolar ambos flancos a la frontera con
   su deriva local (muestras de análisis ~18/30 ms a cada lado). Señal
   candidata si dos armónicas apoyadas muestran al menos 0,75 rad de
   innovación, deriva local y desacuerdo ≤0,80 rad y ganancia conjunta ≥1,18.
   Supresión local ~28 ms. Evaluar solo dentro de notas stock y lejos
   >50 ms de ataques stock en esa altura. No hay reloj ni patrón.
2. Antes de abrir anotaciones, producir y hashear hipótesis para los
   bancos y controles. Nada de MIDI, stems de la mezcla de Acid, patrones,
   mapas RAW/REPAIR, umbrales neuronales, ajuste contra referencias,
   restauración de tokens, entrenamiento ni nuevas búsquedas.
3. Controles fijados: 24 por familia, reataque con reinicio de fase y
   reataque de fase continua (gates 65–115 ms); sustain, modulación exacta de ganancia,
   trémolo/vibrato y eco retardado. Una pareja contrafactual (fase
   continua y modulación) comparte PCM *bit a bit*. Se exige ≥80 %
   de los reinicios de fase y ≤5 % de clips alarmados en cada familia
   negativa, quedando la fase continua como limitación explícita. No se
   repetirá con otro umbral. La ambigüedad exacta impide venderlo como
   detector general; no impide cuantificar la hipótesis restringida.
4. Una sola evaluación post-sello en Acid 309 exacto, mezcla y dos
   insertos de First Light 306. Igual altura, emparejamiento uno a uno,
   ataque ±50 ms y fin ±max(50 ms, 20 % del gate). Identidad cierta solo
   si todo emparejamiento máximo la incluye; distinguir ausente y ambigua.
   Contar los 56 reataques del 311 (mismo tono, ≤120 ms entre ataques,
   separación al fin anterior ≤10 ms). Puntuar las hipótesis *solo*
   en el canal ataque; el canal de notas completas es GROUPED sin
   cambios, no se inventan finales. Para considerar un estudio ulterior,
   requerir además mejoras en Acid sin falsos añadidos ni pérdida de
   identidades y sin falsos añadidos en First Light, y reserva exacta
   Tectonic. No hay aprobación ni integración en esta fase.
5. Tectonic 223/304: si no aparece PCM histórico autenticado, no puntuar
   su patrón ni sustituirlo. Se admite control separado en la captura
   nativa histórica de 310, sin usar el patrón como etiqueta ni declarar
   regresión de notas. Medir segundos y pico RSS CPU; no inferir
   rendimiento del MSI/GTX 1060 ni compatibilidad CUDA probada.
   
Sin repetir DUAL-BOUNDARY, BRACKET, RAW-HELDOUT-REATTACK ni bajar umbrales
del transcriptor. La salida permanece `confidence:null` y
`BLOCKED_FOR_SELECTION`. No publicar referencias ni eventos.
