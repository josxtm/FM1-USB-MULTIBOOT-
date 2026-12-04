# DETTATO-DISTINCT-HARMONIC-108: test de recuperación selectiva

04/12/2026, Fase 12 científica. **FAIL como recuperador de notas completas.** El ascenso armónico permite documentar actividad tonal; no distingue por sí solo un ataque nuevo de una copia de un ataque anterior. No modifica la rama de Codex ni el maestro. Mantener `confidence:null` y `BLOCKED_FOR_SELECTION`.

## Hipótesis y aislamiento

Un candidato descartado por puntuación de REPAIR podría conservarse si aporta dos parciales no explicados por eventos vecinos, con ataque y persistencia propios. Se congeló la regla antes de inferir; no se desactiva REPAIR, no se reordena GROUPED, no se baja la longitud mínima de Basic Pitch. El evaluador y las referencias no son entradas de la regla.

- En Dettato v2.0.1, observar únicamente filas RAW con `0 <= keep < 0.4`, por ID original ordenado y ratio de afinación. No tratar `NaN` (ventana no visitada), `-1` (corrección sale de la ventana), una sustitución temporal o un evento eliminado por GROUPED como el mismo tipo de descarte. Enlazar la fila con la terna RAW sin redondear para no introducir tiempos por instrumentación.
- Exigir intervalo físico, duración RAW 70–1500 ms, 48 ms anteriores y 94 ms posteriores de soporte. La persistencia solo se evalúa si la duración es ≥94 ms. Abstenerse con una nota ya exportada de la misma altura a ≤50 ms del ataque o solapamiento >12 ms; también ante conflicto con propuestas anteriores del mismo lote. No dividir automáticamente la señal.
- Remuestrear PCM estéreo a 16 kHz. Medir potencia media de canales con Hann en ventanas de ataque relativas [-48,−8], [+9,+49] y [+54,+94] ms. Parciales h1–h8 entre 220 Hz y 3.6 kHz; excluir coincidencia a menos de máx.(27 Hz, 1,2 %) de un parcial h1–h12 de otra altura final activa. Evaluar cinco frecuencias relativas 0,955/0,985/1/1,015/1,045; el pico central debe duplicar las bandas laterales, superar 5× la potencia preataque y 1e−8 absoluta; persistencia ≥0,22×. Exigir dos parciales, uno entre h1 y h4. No certificar la ausencia real de otras fuentes a partir del inventario de notas.
- La propuesta preserva la terna original, no inventa fin, instrumento ni probabilidad. El soporte armónico no es estimación del fin audible; un resultado con ataque válido pero fin equivocado sigue siendo FP de nota completa. Si la regla no pasa una reserva independiente, nunca se ejecuta en producción.

## Bancos y referencias

Neon Skyline de Vibez: diagnóstico ya conocido, PCM exacto del corte 107, 123 comandos tonales, sin contar como nuevas las pruebas históricas de remuestreo. Se usa solo para localizar qué clase de pérdida podría recuperarse. El banco nuevo para esta hipótesis proviene de [Thomasso, AxeFromThe80s](https://github.com/LMMS/lmms/blob/94363be152f526edba4e884264d891f1361cf54b/data/projects/demos/Thomasso-AxeFromThe80s.mmpz), [licencia Artistic 2.0 del proyecto](https://github.com/LMMS/lmms/blob/94363be152f526edba4e884264d891f1361cf54b/data/projects/demos/LICENSES.TXT#L69-L71). Es composición editada y sintetizada por LMMS 1.2.2, no máster comercial ni hardware físico. Son 48 notas de 12 compases originales de pista Zyn (índice 11), trasladados dejando un compás de entrada. Bombo de pista 8 con la misma ventana; el único cambio entre solista y mezcla es sumar 0,65× del stem de bombo. Se procesan además bombo solo, sin referencia tonal, y controles analíticos. Los PCM solista/bombo coincidieron en dos renders; no se publican sonido ni proyectos derivados.

Tres ejes al puntuar Thomasso: altura nominal de interfaz (tecla +12), altura despachada al Zyn (tecla directa con base 57 y master 0) y familia tonal aproximada de la afinación global (despacho −12). El nombre histórico del campo interno de la segunda lista es engañoso: no designa altura acústica confirmada. Se conservaron las tres listas antes de puntuar. Con cuatro alturas disparadas por separado, un único cambio en el coarse global 15360→0 desplazó la familia comprobada aproximadamente una octava; para la tecla despachada 60, de ~131 a ~262 Hz. La voz tiene parciales dispersos y la potencia dominante puede estar en otro armónico; ni esta prueba ni la métrica identifican capas o preset. Los límites temporales de todos los ejes siguen siendo los comandos, no finales acústicos. No aplicar transposición universal.

TP/FP/FN en todos los cuadros: emparejamiento uno a uno, altura exacta, inicio ±50 ms y fin dentro de máx.(±50 ms, 20 % del gate) en nota completa; conteos contrastados con mir_eval 0.8.2. Las ternas fuera del WAV se conservan en el diagnóstico y se excluyen antes de puntuar. No equiparar estas métricas tonales con exactitud general del archivo o identificación de instrumentos.

## Resultados

**Dettato, inferencia nueva.** Comparación tonal sobre la misma referencia por fila. FORMATO: ataque ; nota completa.

| Banco y eje | RAW | REPAIR | GROUPED | GROUPED + propuesta | Inserciones propuestas |
|---|---|---|---|---|---:|
| Neon, comando tonal | 117/2/6 ; 111/8/12 | 115/0/8 ; 104/11/19 | 115/0/8 ; 104/11/19 | 115/0/8 ; 104/11/19 | 0 |
| Thomasso solo, familia tonal aproximada | 48/53/0 ; 48/53/0 | 48/45/0 ; 48/45/0 | 48/24/0 ; 48/24/0 | 48/24/0 ; 48/24/0 | 0 |
| Thomasso + bombo, mismo eje | 48/10/0 ; 47/11/1 | 48/3/0 ; 45/6/3 | 48/2/0 ; 45/5/3 | 48/2/0 ; 45/5/3 | 0 |
| Bombo solo, sin referencia tonal | 0/0/0 ; 0/0/0 | 0/0/0 ; 0/0/0 | 0/0/0 ; 0/0/0 | 0/0/0 ; 0/0/0 | 0 |

En Neon se repiten exactamente las ternas RAW/REPAIR/GROUPED del corte 107. Ahora se excluyen **dos** RAW más allá de la duración física, ambos antes puntuados como aciertos. En este recuento acotado: cuatro pérdidas de ataque asociadas a filas con keep < 0,4; de las once pérdidas completas, cuatro corresponden a esas bajas y siete a RAW con keep suficiente que ya no emparejan tras REPAIR. Esto último no prueba que cada una se deba únicamente al final. REPAIR también gana cuatro identidades completas frente a RAW físicamente válido. El veto de misma altura impide añadir las seis bajas; nada de lo correcto se borra. Las etapas agrupadas son solo la vía tonal, no incluyen el detector de percusión.

- Thomasso solo, familia tonal aproximada: decisiones de la regla {"insufficient_distinct_harmonic_rise": 6, "physical_support": 1, "same_pitch_overlap": 1}; cambios de identidad propuesta inicio +0/−0, completa +0/−0. REPAIR completa +0/−0; exclusiones físicas en GROUPED 0.
- Thomasso + bombo, mismo eje: decisiones de la regla {"insufficient_distinct_harmonic_rise": 2, "physical_support": 1, "same_pitch_overlap": 4}; cambios de identidad propuesta inicio +0/−0, completa +0/−0. REPAIR completa +0/−2; exclusiones físicas en GROUPED 0.
- Bombo solo, sin referencia tonal: decisiones de la regla {}; cambios de identidad propuesta inicio +0/−0, completa +0/−0. REPAIR completa +0/−0; exclusiones físicas en GROUPED 0.

**Basic Pitch ONNX**, 0.4.0, runtime 1.20.1, polifase 44,1→22,05 kHz. Traza no invasiva en la rama primaria de rechazo por duración; misma salida stock con y sin traza. Se investiga el mismo test acústico solo sobre picos originales ≥0,65 rechazados, 4–11 frames, sin tocar el mínimo global de 11 ni interpretar la activación como probabilidad. No es el recorrido Melodia completo.

| Banco | Rechazos primarios | Picos elegibles | Propuestas | Ataque base → prueba | Completa base → prueba |
|---|---:|---:|---:|---|---|
| Thomasso solo, familia tonal aproximada | 183 | 35 | 1 | 28/38/20 → 29/38/19 | 11/55/37 → 11/56/37 |
| Thomasso + bombo, mismo eje | 131 | 21 | 0 | 20/46/28 → 20/46/28 | 11/55/37 → 11/55/37 |
| Bombo solo, sin referencia tonal | 0 | 0 | 0 | 0/1/0 → 0/1/0 | 0/1/0 → 0/1/0 |

En solo hay un ataque más bajo el eje tonal aproximado, sin recuperar nota completa: final propuesto 71 ms antes del final de comando. Al sumar el bombo desaparece la propuesta. Ni el eje nominal ni el despachado convierten esa propuesta en TP. No se acepta la corrección.

## Controles negativos y alcance

Los vectores sintéticos mantienen señal a 16 kHz, MIDI 72 y parciales h1–h8 con amplitud 0,16/h y fase 0,122·h rad; puerta lineal 8 ms de ataque, 10 ms de salida, duración 173 ms, candidato a 460 ms y canal derecho ×0,71. El nuevo ataque se admite. Se rechazan nota ya conservada, FM continua, bombo, ventana sin visitar, expulsión por borde y umbral igual a 0,4. **Falla el eco cuyo original no se transcribió**: el mismo inicio propuesto puede provenir de sumar una copia a +300 ms con ganancia 0,65 o de una segunda nota renderizada idéntica. La igualdad es exacta por construcción; la etiqueta de evento no es inferible del PCM. Un detector de copia anterior debe abstenerse en ambos casos indistinguibles, no inventar un reataque ni borrar la salida de referencia. Los casos con modulación y retardo filtrado siguen requiriendo prueba externa.


## Inicio de Fase 13: enlace de identidades y ablación de finales

La salida retenida de Neon tiene 115 filas, ninguna inserción. Se enlaza cada ID RAW retenido con la salida REPAIR sin volver a ejecutar el modelo: reconstruir las 201 posiciones de inicio (paso 5 ms, ±0,5 s) dentro de la ventana original de 8 s, y las 161 razones de duración (paso logarítmico 0,05, ±4). Emparejar solo misma altura, límites de ventana, duración mínima de 10 ms y redondeo de 4 decimales (tolerancia conservadora de 53 µs, incluida la representación float32). La matriz produjo **115 aristas para 115 filas**; el emparejamiento fue único. A futuro, preferir una traza directa y declarar ambigüedad si el grafo no determina un vínculo; no tratar el reconstruido como prueba de causalidad del contexto.

- **7 finales alargados entre 205 y 272 ms:** el inicio se movió entre 4,97 y 10,05 ms y siguió dentro de tolerancia. No hubo pérdida atribuible a cambiar el inicio de una fila retenida. 
- **4 bajas por puntuación, sin veto de ventana:** las cuatro ternas RAW coinciden con otro ataque. Todas solapan una nota anterior de la misma altura ya extendida: 216–225 ms de cobertura simultánea, con inicios separados 221–232 ms. Son dos operaciones distintas, extensión y descarte; no se observó una fusión explícita, inserción conflictiva o pérdida extra del agrupador.
- No se puede concluir por esta traza que la causa aprendida sea exactamente una ventana, un grupo de vecinos o el enmascaramiento. La atribución anterior identifica qué operación hizo perder el emparejamiento; no dice por qué el modelo prefirió editar.

Ablación **con selección por referencia solo para medir el margen**, no proponente: conservar inicios de REPAIR, reponer únicamente los siete finales RAW identificados y añadir por separado las cuatro bajas identificadas. No se toca ninguna otra fila. El baseline, solo finales, solo bajas y ambos dan respectivamente **104/11/19**, **111/4/12**, **108/11/15** y **115/4/8** en nota completa. Las pruebas conservan las 104 identidades completas de REPAIR, incluidas sus ganancias legítimas según cada alcance. La combinación oracular llega al 95,04 % en este banco de desarrollo; **no es un algoritmo, resultado en reserva ni certificación**. Muestra qué partes pueden corregirse por separado sin recortar al siguiente inicio. Para proponer en inferencia queda por demostrar evidencia acústica que seleccione esos cambios y rechace los casos vecinos incorrectos.

## Primera alternativa al falso eco: test de ambigüedad por copia anterior

Prototipo desconectado del exportador. No necesita que el motor haya detectado la primera nota. Buscar el fragmento anclado de 68 ms (desde −8 ms del ataque) en 90–650 ms anteriores. Usar ambos canales a 8 kHz con preénfasis (y[n]=u[n]-0,82u[n-1]); correlación normalizada ≥0,965, incremento de energía ≥3× en ambos bordes, ganancias locales en dos mitades [0,15,1,05] y cociente entre ganancias ≥0,82. La copia compatible habilita **abstención**, no borrar notas stock ni etiquetar como eco.

En 20 vectores analíticos nuevos: detecta similitud de **4/4 copias directas** y también **4/4 reataques deliberadamente idénticos**, que deben seguir indeterminados. No veta **4/4 ataques con timbre distinto** ni **4/4 con primera altura distinta**. Falla **4/4 copias filtradas**; tres de ellas también habían superado el proponente armónico y se habrían añadido incorrectamente. No se habilita en inferencia; el próximo control debe comprobar filtros, modulación y mezclas independientemente antes de transferirlo como regla.

## Reproducción y transferencia

[Manifiesto sanitizado](./DETTATO-DISTINCT-HARMONIC-108.json), SHA `807091022e1b38af74b3760f24f04b194bf3019e61d68ef8335ab66e05aaadde`. Python 3.12, NumPy 2.2.6, SciPy 1.17.0, Torch 2.7.1+CPU; modelos Dettato v2.0.1 locales (licencia declarada Apache-2.0; no se redistribuyen). E/S: PCM y procedencia por evento; salidas exclusivamente propuestas con motivo o abstención, no eventos reescritos. Probar primero igualdad de PCM y de mezcla antes de ejecutar Dettato; comparar los tres ejes y sus identidades, nunca elegir el eje según el F1. El manifiesto registra hashes, coste de CPU/RSS pico por proceso y los casos negativos. No autorizar un rollback global a RAW ni una relajación de duración. Transferir a Codex como regresión de QA, no como corrector. El siguiente ensayo debe distinguir una cola de un reataque con evidencia que no dependa de la detección del primer ataque, y utilizar otra reserva sin ajustar esta.
