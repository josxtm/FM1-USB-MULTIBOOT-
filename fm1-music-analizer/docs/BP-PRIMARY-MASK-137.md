# Basic Pitch: continuidad, cambio atómico y máscara primaria (135–137)

**135 y 136: FAIL como reglas de recuperación. 137: PASS como diagnóstico causal acotado y FAIL como edición indiscriminada.** Sin cambios en producción. `confidence:null` / `BLOCKED_FOR_SELECTION`.

## Entradas, separación y reproducibilidad

Desarrollo exclusivamente con las pistas derivadas y congeladas [Paolo y decaf coffee bean, 132–133](PAOLO-SYNCARP-SHAKER-132.md): T (tonal), P (shaker solo, control de rol), W (T+P). Las fichas originales declaran CC BY sin variante; no se redistribuyen grabaciones, proyectos, pesos ni MIDI. Conservar PCM, revisión, ejes y referencias allí publicados. El caso no es una mezcla publicada por el artista, ni una reserva independiente. No se usaron etiquetas en las propuestas ni para seleccionar intervenciones. Altura = período corroborado; tiempos de las métricas = comando, no final audible. Emparejamiento uno a uno por altura e inicio ±50 ms y tolerancia de final máx(50 ms, 20% de duración).

Basic Pitch 0.4.0, [decodificador Python de Spotify](https://github.com/spotify/basic-pitch/blob/v0.4.0/basic_pitch/note_creation.py), Apache-2.0 para el código de ese repositorio; ORT 1.20.1 CPU, vía polifásica 44,1→22,05 kHz y mezcla mono. Mínimo 11 tramas según API stock (`<=11` se descarta), umbral de inicio .5, de tramas .3; no se cambian. ONNX SHA-256 `2c3c1d144bfa61ad236e92e169c13535c880469a12a047d4e73451f2c059a0ec`; función original `85c55fb1f09b39179d388fba65c7becb9bf9f86276495405e067a566ca3dc248`. v2.77 stock melódico privado, sin exportación; se usa el mismo WAV, con BPM 140 conocido y remuestreo propio a 16 kHz. Guardar tasas, hashes de PCM fuente y de entrada de modelo por separado. Sin nuevas declaraciones de licencia para pesos o maestro.

## 135 — BP-REJECT-CONTINUATION

Hipótesis: un rechazo corto puede ser la porción inicial de una nota más larga. Propuesta solo de inicio en un canal de diagnóstico, nunca crear un intervalo de nota:

1. Exigir rechazo primario de 4–10 tramas, MIDI 45–76, sin colisión en stock del mismo pitch (±95 ms en ataque o >10 ms de solape). Exigir único evento v2.77 de la misma altura a ±40 ms y ≥115 ms, con final al menos 30 ms más tarde que el límite del rechazo.
2. En mono, Butterworth orden 3 de fase cero, banda [0,66f, 3,35f]. Medir en ventanas de 30 ms el cociente de productos internos normalizados a 1, 2 y 0,5 períodos. Pedir lag1≥.76, lag2−lag1≤.12, lag1−lag½≥.24. Medir a máx(inicios)+36 ms y límite del rechazo+15 ms, siempre dentro del soporte. Pedir RMS ≥2e−5 y al menos 1,9× el máximo de dos ventanas −53/−31 ms frente al inicio del testigo. Abstenerse con repetidos candidatos en ±50 ms al mismo pitch.
3. En T/W/P: **0 propuestas** entre 45/102/73 rechazos. Los 12 candidatos W del 133 sí tienen colisión stock del mismo pitch **más tarde**, entre 58–93 ms respecto al rechazo. No eran doce huecos sin emisión. Ni Basic Pitch ni v2.77 emiten notas en P; no es una estimación de precisión si no hay emitidos. v2.77 P: 8,87 s, 396 MiB. La regla añade ~11–13 ms en estos WAV sin tareas espectrales elegibles; no es coste máximo.

En 24 casos sintéticos por clase con trazas upstream inyectadas, 24/24 continuaciones y **24/24** modulaciones AM con preámbulo tenue activaron la propuesta. También 3/24 controles de percusión; 0/24 en octava sola y 0/24 en el eco filtrado cercano ensayado (las ventanas anteriores contienen el evento original). No declarar inmunidad a otros retardos ni probabilidades. Los controles aíslan falsa coincidencia, no la tasa end-to-end de los motores.

## 136 — BP-REJECT-MELODIA-HANDOFF

Conservar la fila stock, altura y final. Solo considerar un ataque Melodia que empieza exactamente al terminar un rechazo primario de la misma altura y 4–10 tramas (45–76; intervalo total 150–300 ms). Requerir único testigo v2.77 (inicio ±30 ms y final ±45 ms, duración ≥115 ms), sin otra nota stock de igual altura solapada >10 ms. Pedir RMS en dos ventanas de 22 ms (rechazo+22, stock+5 ms) ≥2e−5 y ≥1,9× preámbulo rechazo−49 ms. Correlación a un período justo antes/después del ataque stock ≥.87 y cociente RMS posterior/anterior [.63, 1.59], misma banda de 135. Abstenerse sin soporte, testigo único o procedencia.

Instrumentar sin cambiar decodificación: registrar cada aceptación primaria o Melodia, enlazar por (pitch, trama inicio, trama fin), exigir biyección e igualdad exacta del resultado stock instrumentado/no instrumentado y de los rechazos ya congelados. **T y W: 63 filas primarias + 1 Melodia cada uno; P: cero.** En W hay 34 parejas temporales (30 filas posteriores distintas), las 34 enlazan con **primaria, ninguna Melodia**. En las doce oportunidades originales, el comienzo posterior stock está 50,819–93,013 ms después del comando; las doce filas son primarias. El cambio no propone nada en este banco. Coste adicional ~11–13 ms de este caso limitado (sin filtro elegible).

Inyección de trazas para prueba unitaria de la lógica: 24/24 continuaciones admitidas, pero también **24/24** modulaciones, **24/24** octavas y **2/24** controles percusivos; 0/24 para salto de fase brusco y eco cercano ensayados. Mismo PCM y misma traza admiten 24/24 con una continuación y con dos comandos en un sintetizador que no reexcita al segundo gate. No se certifica el ataque de un comando acústicamente inaudible, ni se borra un reataque legítimo por coincidencia de fase.

## 137 — BP-PRIMARY-MASK-COUNTERFACTUAL

Hipótesis causal: no es Melodia; el orden inverso de picos primarios permite que el pico tardío acepte y ponga a cero la banda antes de recorrer el pico anterior. Una frontera igual por sí sola no prueba esa causalidad.

1. Enumerar, sin referencias, cada fila primaria stock `j` con al menos un rechazo primario de 4–10 tramas del mismo pitch cuyo final sea exactamente la trama de inicio de `j`. Congelar matriz de tramas/inicios/contorno, entrada y traza stock.
2. Por cada fila, clonar el decodificador y saltar **solo** el paso del pico primario exacto (trama, índice MIDI) en el bucle, sin tocar otros picos, máscaras, parámetros ni matrices originales. Reejecutar desde copia limpia. Un avance causal requiere que reaparezca una emisión en el inicio exacto de un rechazo enlazado, no cualquier aumento de sensibilidad. Revertir el desvío tras cada ejecución. Confirmar stock idéntico al terminar.
3. Hallazgo: 0 oportunidades T/P; en W **29 de 30** supresiones de un pico tardío recuperan exactamente el inicio rechazado, con una sola sustitución por ejecución. Los 29 reemplazos conservan el final stock original. En la intervención restante hay un alta y una baja geométrica, pero el alta no coincide con el arranque rechazado. Tras abrir las etiquetas, los doce ataques antes omitidos pertenecen a los recuperables; eso no autoriza a seleccionarlos por etiqueta.

Regresión que prohíbe promocionar: combinar a posteriori los 29 reemplazos de ejecuciones locales (no equivale a una sola ejecución modificada conjunta) lleva el banco W de **52/12/12 → 61/3/3** en inicio (F1 81,25% → 95,31%) y **51/13/13 → 60/4/4** en nota completa (F1 79,69% → 93,75%). Ambas métricas recuperan 12 pero **pierden 3 identidades antes correctas**. La mejora agregada, de un único desarrollo, **no es una mejora validada**. No adoptar la sustitución global ni bajar el mínimo. Mantener el output en caso ambiguo. En la siguiente hipótesis una evidencia de ataque temprano debe discriminar también qué pico tardío ya era correcto y rechazar unísono, modulación, percusión y ecos en reserva nueva.

## Integridad y transferencia

Véase [manifiesto](BP-PRIMARY-MASK-EVIDENCE-135-137.json) para planes, código privado de QA, matrices agregadas y hashes de salida. Los resultados son reproducibles por receta y pseudocódigo; la traza detallada y el motor quedan privados. Completar la prueba sobre productor/cadena no utilizada antes de aprobar cualquier corrección. PR #119 se mantiene en borrador, head verificado `63d46b96340cac6da9db14f4bf016b712531224d` y CI [47420372258](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47420372258) SUCCESS; no hay una entrega nueva de Codex que justifique repetir su auditoría. Sin cambios en esa rama ni en el maestro.
