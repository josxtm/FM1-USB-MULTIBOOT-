# ZEN-DRY-TEMPLATE-DURATION-92: inferencia acotada con voz y ruta conocidas

**04/12/2026 · PASS como prueba de viabilidad en una voz y dos frases secas reservadas; FAIL como método general o selector automático.** Ningún cambio en el maestro o la rama de Codex.

## Reproducción y alcance

Impulslogik, *Zen*, Artistic 2.0 según el [inventario de demos de LMMS](https://raw.githubusercontent.com/LMMS/lmms/94363be152f526edba4e884264d891f1361cf54b/data/projects/demos/LICENSES.TXT). Proyecto original SHA `c4bb45ad37792b38cc57d91997f7bbecd9eae7e8db2e87b69cacb9c45be4ed34`; LMMS 1.2.2 x86_64 de la [receta de reproducción](LMMS-RENDER-REPRODUCTION.md). Track 2, TripleOscillator, envío directo sin FX de mezcla, tempos de la fuente 140 BPM y 48 PPQ. No se distribuye proyecto ni audio. Los patrones en ticks 6144 (desarrollo), 7296 y 8064 (14 y 9 comandos reservados) se renderizan trasladando sus inicios a `192 + posición_local_al_patron`, sin editar altura, longitud, velocidad, panorámica ni el timbre. Se comprueba cada PCM con otro render. Las dos reservas son frases distintas del mismo autor y cadena, no productores independientes.

La calibración no lee las frases. Renderizar, para cada clave XML 24/36/48/60, un comando aislado a tick 48, velocidad 146, panorámica 0, con cada duración 6…36 ticks en pasos de 3 (44 plantillas, dos renders por plantilla). Audio estéreo float32 a 44.100 Hz. Usar media de canales. Para cada plantilla cortar 32.768 muestras desde `round(48·60·44100/(140·48))−512`. Con una FFT Hann en aislado se comprobó que las claves seleccionadas coinciden con la altura dominante redondeada (los controles de 18 ticks dieron MIDI acústico 24,051 / 35,978 / 48,014 / 59,813). Los resultados de tiempo se comparan con los comandos originales, no con su final audible. Esta comparación usa la altura acústica congelada para que las transposiciones del sintetizador no se confundan con errores de tiempo; no reescribir los MIDI originales.

## Método experimental y condiciones de abstención

Entradas: PCM de la voz calibrada sin efectos y procedencia verificada fuera del algoritmo, banco de 44 plantillas, frecuencia y límites fijados. No recibe inicios ni duraciones de las frases como entradas. Sus ventanas se desplazan muestra a muestra, no se ajustan ataques a una rejilla. La resolución del banco de duración es de 26,79 ms, no MIDI Note Off exacto para cualquier longitud.

1. Sobre el residuo, hallar por FFT la máxima correlación con plantilla normalizada por su norma. Rechazar coeficientes proyectados fuera de [0,3; 2,5], candidatos a ≤2.100 muestras de una detección anterior y puntuaciones menores que 0,02 × norma de la entrada. Restar cada contribución aceptada. Máximo 40 componentes.
2. Ajustar coeficientes conjuntamente con mínimos cuadrados no negativos (`nnls`); repetir dos ciclos con búsqueda local ±90 muestras y todas las duraciones de la misma altura. Volver a ajustar coeficientes al final.
3. Admitir evento solo con error global relativo ≤0,05, error local relativo ≤0,13 y margen ≥0,025 del residuo frente a la mejor duración de esa altura que difiera ≥50 ms (buscar alineamiento alternativo ±20 muestras). Si falla el error global, abstenerse del clip; el ajuste no estima probabilidades.
4. Si falta atestación real de voz, ruta seca, canales, tempo de calibración o estado del sintetizador, abstenerse antes del ajuste. **El banco de pruebas simula ese dato como bandera; no valida una atestación de producción.** Los costes y las capacidades de recuperación no autorizan un bypass de esta condición.

Medición con emparejamiento uno a uno, misma altura acústica y error ≤50 ms para inicio y fin de comando, cardinalidades contrastadas con mir_eval. El modelo no toca eventos de motores existentes; se compara su salida por separado. Sin etiquetar efectos, preset original, final perceptivo ni fidelidad de música comercial. Python 3.12.16/NumPy 2.3.5/SciPy 1.17.0 para el ajuste; comparación con Basic Pitch 0.4.0 ONNX, Dettato 2.0.1 CPU y v2.77 de referencia con BPM 140. Inferencia de referencia sin sockets de red.

## Controles de dominio

- Las dos frases reservadas se reconstruyen con residuo global ~0,045 % y ~0,053 %; 23/23 duraciones quedan dentro del margen, sin falsos eventos **en este dominio**. Un control de ganancia uniforme ×0,35 recupera 14/14 identidades de la primera frase, sin normalización previa. No equivale a robustez universal a nivel/mezcla.
- Filtro alterado (cutoff 89→3560) y eco sobre la frase (180 ms, ganancia 0,33): el residuo global sube a 49,80 % y 25,88 % respectivamente, el modelo se abstiene. La misma entrada sin atestación se abstiene antes de ajustar.
- **Límite decisivo:** un solo ataque calibrado más una copia retardada 39.000 muestras al 65 % puede ser representado por *dos* comandos, con residuo de 2,56×10⁻⁸. Si se declara falsamente seco se obtiene un falso reataque. Por tanto no inferir procedencia a partir del residuo ni usar esta propuesta sobre audio desconocido, aunque el ajuste sea casi perfecto. Caso sintético `26f93a62bcc2c920ef65f111e51ac4cb0b64fd3b644c1d58758885750d3635fb`, resultado `fb54cdbf8e09d0ec1c054c4952926e42a66561784ae861e717e7ddf3fe36963f`.

Plan `a9be973b048e9e7e300ae73482940748c399cb73d3ef9f6f5bfbb497bb54cc2a`; parámetros `d6fd76e0e4dcce37b4330c1f6c4d32857c6864d4387ad507fb82a4371498895f`; ajuste experimental `7abb729babcd8e6b07d485cd87d60807a17bd6bc0069cf987fea7b9161b210ac`. Estado de calibración general intacto: `confidence:null` y `BLOCKED_FOR_SELECTION`.

## Comparación sobre los mismos 23 comandos reservados

TP/FP/FN. No ajustar tras abrir estas frases. Los 23 aciertos conservan todas las identidades ya correctas de cada comparador; no se modificó ninguna de sus salidas.

| Salida | Altura/inicio | Nota completa | Identidades completas adicionales del método acotado |
|---|---:|---:|---:|
| Dettato | 22/4/1 | 7/19/16 | +16, −0 |
| Basic Pitch | 17/3/6 | 5/15/18 | +18, −0 |
| v2.77 | 2/49/21 | 2/49/21 | +21, −0 |
| Propuesta con voz calibrada | 23/0/0 | 23/0/0 | — |

Ajuste en CPU, dos hilos, ~3,61–4,54 s por frase; no incluye render ni construcción del banco. Dettato ~55,6–55,9 s/1531–1533 MiB; Basic Pitch 0,31–0,33 s/210–219 MiB; v2.77 7,94–8,13 s/397 MiB. Medición independiente de índices de referencia y control de casos: `080b710cba1692ee5b4f2b51bb06135c972e4340ccc4c330798528cb6a5dd45a`. PCM reservado `d4d6127b2eaefb49cfcaed1be7a47b5e8f8be694fadde9da3498bbdc2bef3222` y `83d714d261c2ac43600fcb256a29a0ed565a2e9acaedcd36fe772d0883df2e3f`. Reejecución del ajuste produjo iguales eventos, parámetros, residuos e identidades, excluido el tiempo de proceso; prueba `b8cf21542acf735a1d28b2fe6b4eb5878851875f50b1a9131aa6a653b02f39ab`. El alcance certificado es este experimento: no demuestra 100 % en una canción ni valida producción, hardware, selección o consenso.
