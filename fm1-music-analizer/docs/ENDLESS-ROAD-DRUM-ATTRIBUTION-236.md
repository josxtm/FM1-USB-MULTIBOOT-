# ENDLESS-ROAD-DRUM-ATTRIBUTION-236 · bajo sintetizado confundido con bombo

**PASS causal de diagnóstico; FAIL del veto por coincidencia tonal.** En el bajo seco exacto y aislado de [234](ENDLESS-ROAD-RESERVE-234.md) no hay pista ni comandos de percusión. Dettato produjo **23 emisiones de percusión GM36**, una por cada ataque de comando de bajo. No significan 23 golpes reales. El defecto comprobado pertenece a la rama **drum-kit**, no al transcriptor tonal ni a cambiar de ruta del modelo.

## Comparación controlada

Mismos cuatro PCM de 234. Instrumentar la llamada stock de la rama de batería: SoundFile, media mono F32 a 44,1 kHz, `features()`, `probabilities()`, `decode()` sin alterar señal, activaciones o umbrales. Comparar onsets a ±50 ms con emparejamiento uno a uno (comandos de bajo para coincidencia tonal; rejilla del bombo procedural en K/D para hits temporales, no pitch de batería). Las cuatro salidas coinciden exactamente, por inicio/pitch y orden, con la percusión de Dettato completo. Prueba post hoc para explicar un hallazgo; no es una política de clasificación entrenada.

| Entrada conocida | Emisiones tonales Dettato / percusión | Percusión compatible con la rejilla del bombo | Percusión coincidente con comando de bajo |
| --- | ---: | ---: | ---: |
| Bajo seco, sin bombo | 23 / 23 | No hay bombo | 23 |
| Mismo bajo + solo eco | 58 / 32 | No hay bombo | 23 |
| Mismo bajo + bombo | 23 / 32 | 13/16 | 23 |
| Bombo solo | 0 / 16 | 16/16 | No hay bajo |

Las columnas de proximidad **no son disjuntas** en K. De los 13 emparejamientos de percusión en la rejilla K, no se puede atribuir cada emisión con certeza (parte de los ataques del bajo son simultáneos). En D sí se conocen las 16 excitaciones de la fuente y el modelo coloca 16 aciertos temporales uno a uno. En E las 32 emisiones de percusión son espurias respecto a una pista de percusión ausente; no se niega que las repeticiones del bajo sean audibles.

- **No explica el router**: valores 0,011–0,037, todos por debajo de 0,5 y mismo selector drum-kit. En bajo seco, los 23 máximos emitidos de GM36 tienen mediana **0,956**, mínimo 0,761 (umbral oficial 0,5); no son predicciones débiles ni se convierten en confianza. En bombo solo, mediana 0,984, dentro de un contraste en el que incluso el máximo del bajo seco alcanza 0,989. No se sugiere un umbral nuevo.
- **No filtrar por concurrencia con una nota:** una supresión hipotética de hits a ±50 ms de un ataque tonal stock quitaría los 23 hits del bajo seco, pero reduce de **13 a 2** los eventos que aún se podrían emparejar con la rejilla conocida de bombo en la mezcla. Tampoco resuelve una atribución instrumental donde se solapan fuentes. No se ejecutó como corrector. Sin identificación acústica independiente, preservar eventos y marcar la atribución como ambigua.
- **Contabilidad:** Basic Pitch emite dos notas tonales en el bombo solo; es el error simétrico en este control, no una confirmación mutua. GM36 es una etiqueta predicha de percusión, no atribución física ni nombre del instrumento, familia de síntesis o rol verificado.

[Agregado y paridad stock](ENDLESS-ROAD-DRUM-ATTRIBUTION-EVIDENCE-236.json), SHA `511b19b17af81ce4c7fbc3d59bddc289678c10f68ccde77a858e3aa2da513561`; recuento cruzado post hoc `a9ee582cdd9c665e82cd39b101ed84a05c933f6ce9a95094b0ac0f792f67b41d`. Dettato 2.0.1, PyTorch 2.7.1 CPU, pesos fijados de percusión `fbdf6243f721dc2e445270671a9361104028d331b6b9d4641ce24102cdef9613`, ficha Apache-2.0 según [matriz 15B](RPI4-SCIENCE-MATRIX-15B.md). Solo rama de batería, x86-64: carga 0,17 s, 2,47–3,49 s por brazo de 14,4 s, pico 419 MiB aproximado, no una prueba de Pi 4. No publicar muestras, valores por evento ni pesos. Rollback: preservar las emisiones stock y descartar el veto. `confidence:null/BLOCKED_FOR_SELECTION`.
