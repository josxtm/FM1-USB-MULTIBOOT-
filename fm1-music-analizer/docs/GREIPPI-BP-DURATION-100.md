# GREIPPI-BP-DURATION-100 | Causa de las notas cortas omitidas

**Estado: PASS para el diagnóstico de etapa; FAIL para bajar globalmente el mínimo.** No es un corrector. Sin cambios en los pesos, en el decodificador por defecto, en SHORT-SPLIT-82 ni en el maestro. `confidence:null` y `BLOCKED_FOR_SELECTION`.

## Hipótesis y protocolo

En el [banco Greippi congelado](GREIPPI-ARP-KICK-99.md) había ocho comandos de seis ticks (~56,82 ms) omitidos por Basic Pitch tanto en el arpegio seco (A) como con bombo (AK). Se comprobó si faltaba el pico, si la máscara vecina recortaba su extensión o si actuaba el mínimo de duración. K es exactamente el mismo bombo sin voz ni referencias tonales. A y AK comparten las mismas 28 referencias de comando; no se ajustaron ni se usaron para inferir. No hay reataques del mismo tono a puerta continua en este fragmento.

Se pasa un único conjunto de matrices ONNX por condición al [decodificador Python de Basic Pitch 0.4.0](https://github.com/spotify/basic-pitch/blob/v0.4.0/basic_pitch/note_creation.py). Mono = media de canales, resample_poly 1:2 a 22.050 Hz, 30 cuadros de solapamiento, umbrales de ataque 0,5 y cuadro 0,3, tolerancia de energía 11 cuadros. Picos inferidos y Melodia activos. Observar los recorridos de ataque y Melodia justo antes de sus comparaciones de longitud, registrar longitud y decisión y devolver sin cambios el resultado de fábrica. Comparar el fin del recorrido de ataque con el mismo escaneo sobre la matriz previa a las máscaras. En la ablación cambiar **solo** `min_note_len` de 11 a 8, 4 y 0; la comparación original descarta si longitud ≤ mínimo. El mínimo no es la tolerancia de energía. Este ensayo no exige que los efectos ulteriores de las máscaras o de Melodia se mantengan iguales al variar el mínimo.

Puntuación: altura exacta, inicio ±50 ms, fin de comando ±máx(50 ms, 20 % de duración), emparejamiento uno a uno y cardinalidad contrastada con mir_eval. El fin medido aquí no es final audible ni MIDI Note Off inferido de audio desconocido.

## Resultado

Los ocho ataques ya tenían picos originales ≥0,5 en A y AK (máximo local por ataque: 0,687–0,962, redondeado). Pasaron al recorrido de ataque y cada intervalo de 6–8 cuadros fue descartado. El fin leído tras máscaras fue igual al fin sin máscaras en los 16 casos. Melodia volvió a encontrar siete candidatos locales por condición, de 6–10 cuadros, y no emitió ninguno. Con el mínimo 8, tres recuperaciones proceden de Melodia, no de aprobar directamente las longitudes de 8. Son las mismas tres identidades en A y AK.

| Mínimo | A ataque / completa (TP/FP/FN) | AK ataque / completa (TP/FP/FN) | K: FP tonales |
|---:|---|---|---:|
| 11, stock | 20/0/8 · 13/7/15 | 20/0/8 · 15/5/13 | 4 |
| 8 | 23/0/5 · 16/7/12 | 23/0/5 · 18/5/10 | 8 |
| 4 | 28/0/0 · 21/7/7 | 28/0/0 · 23/5/5 | 32 |
| 0 | 28/22/0 · 21/29/7 | 28/26/0 · 23/31/5 | 46 |

Con mínimo 4 se ganaron las ocho identidades cortas completas en ambos casos y no se perdió ninguna identidad exacta previa. Pero el control K añadió **28 FP**: la reducción general **falla** pese a mejorar esta mezcla. Con mínimo 0 aparecen falsos positivos también en ambas mezclas. A y AK comparten voz y autor, y K es un control causal, no un banco independiente. El estudio anterior ya mostró que en este banco Dettato detectaba los ocho ataques y notas cortas sin cambiar de etapa; no se volvió a ejecutar Dettato ni v2.77.

## Transferencia: sólo instrumentación y caso de regresión

Para QA, conservar como salidas separadas `stage`, `start_frame`, `end_frame`, `effective_min_frames`, `accepted` y `end_without_mask` (este último sólo para el recorrido de ataque). El test exige la misma secuencia de notas y los mismos tiempos con y sin observación; ante fuente/hash distinto, no instrumentar por números de línea. La salida de estos diagnósticos no autoriza emitir notas. Para una propuesta futura se requiere evidencia acústica independiente que discrimine percusión y voz además de activaciones, controles con ecos/modulación y una reserva genuina de otras cadenas/productores. No usar la coincidencia entre ramas del mismo decodificador como voto independiente.

Reproducibilidad: usar la receta de [Greippi 99](GREIPPI-ARP-KICK-99.md), con PCM congelado, luego barrer los cuatro valores sobre las mismas matrices. Comparar cada salida stock con la del corte 99; verificar ataque y Melodia frente a sus respectivas comparaciones de longitud. Dos ejecuciones dieron JSON privado idéntico. Dependencias: Basic Pitch 0.4.0 (Apache-2.0), ONNX Runtime 1.20.1 CPU, NumPy 2.2.6, SciPy (resample_poly), mir_eval 0.8.2; receta LMMS 1.2.2, proyecto CC BY según el fichero de licencias distribuido con LMMS, versión de CC no especificada. El nombre de licencia del código no presupone licencia de redistribución de pesos. No se distribuye material musical, matrices, pesos ni código del maestro.

SHA-256 del plan de Greippi: `dd7023dbad07c6bc16bcf5e48e2fb16340177e0fd74bcbd69c20d20ac8ea53e4`. ONNX: `2c3c1d144bfa61ad236e92e169c13535c880469a12a047d4e73451f2c059a0ec`; función Python observada: `85c55fb1f09b39179d388fba65c7becb9bf9f86276495405e067a566ca3dc248`; informe privado de repetición: `ae6da264032e4f22c329e9fc666d3c087eb797505c95fbc25f1fdf03b689be67`. Las tres trazas toman en torno a un segundo en conjunto tras carga; los dos procesos de prueba alcanzaron 267 y 301 MiB RSS, respectivamente. No es un benchmark de latencia de producto.
