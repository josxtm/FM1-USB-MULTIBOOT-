# Fase 16I · DETTATO-STAGE-ALTERNATIVES-303

**Encargo cerrado en un solo corte. PASS para atribución y conservación diagnóstica de alternativas; bloqueado como estrategia de selección.** No se encontró un criterio nuevo suficientemente respaldado por la evidencia disponible durante inferencia. No se ejecutó ningún corrector ni se abrió otra fase. `confidence:null` / `BLOCKED_FOR_SELECTION`.

## Comparación única

Referencia de partida: [16H / corte 302](PHASE16H-FINAL-301-302.md), commit `380a2ff`. Se cotejó el observador de [110](CODEX-STAGE-PARITY-110.md) con su archivo en el commit fijado `9de9b2101c30757aa8a1c43b6eb522ba2f7f53e0`. La traza Neon se reutilizó, validada previamente frente a las 123 emisiones completas stock, incluidas 8 etiquetas de kit. Tectonic se ejecutó de nuevo en CPU sobre el WAV congelado de [230](TECTONIC-COMMON-230.md); las 160 ternas GROUPED que entran en puntuación son exactamente iguales a las archivadas. La captura de Tectonic, carga incluida, tomó 71,26 s y 1.596.396 KiB RSS (x86-64, dos hilos internos/uno externo; no Raspberry). Se conserva una emisión de kit de Tectonic fuera de la métrica tonal.

| Banco | Etapa | Ataques: TP/FP/FN · F1 | Completas: TP/FP/FN · F1 |
|---|---|---|---|
| Neon Skyline | RAW | 117/2/6 · 96,69 % | 111/8/12 · 91,74 % |
| Neon Skyline | REPAIR | 115/0/8 · 96,64 % | 104/11/19 · 87,39 % |
| Neon Skyline | GROUPED | 115/0/8 · 96,64 % | 104/11/19 · 87,39 % |
| Tectonic | RAW | 157/50/17 · 82,41 % | 148/59/26 · 77,69 % |
| Tectonic | REPAIR | 144/16/30 · 86,23 % | 144/16/30 · 86,23 % |
| Tectonic | GROUPED | 144/16/30 · 86,23 % | 144/16/30 · 86,23 % |

Referencias: 123 y 174 comandos tonales, respectivamente; guardas históricas de soporte físico y ámbito de 302/230. Tectonic tiene cobertura parcial por pistas y tramo. Misma altura, ±50 ms de ataque; para completas además final dentro de máx(50 ms, 20 % del gate). No se mide final audible. Se puntúa por cardinalidad máxima; solo se llama pérdida o ganancia de identidad a una referencia obligatoria en un lado y sin posibilidad de emparejarse en el otro. La atribución exige acuerdo causal de las aristas compatibles y linaje del observador, no igualdad aproximada de alturas y tiempos entre etapas.

## Qué operación cambia cada resultado

- **Neon, RAW→REPAIR:** seis descartes por puntuación, cuatro con ataque y nota completa correctos, dos sin arista de ataque en el ámbito anotado. Se pierden 11 identidades completas: cuatro por esos descartes y siete por prolongación del final. Se ganan cuatro completas frente a RAW **físicamente válido**: dos por corregir finales ya elegibles y dos porque la edición mete los finales de dos filas RAW dentro del WAV. Estas últimas dos también cuentan como ganancias de ataque bajo la guarda física; sus ataques RAW ya coincidían por altura/tiempo y **no** son dos ataques nuevos. No son las dos ganancias de final publicadas en [108](DETTATO-DISTINCT-HARMONIC-108.md) otra vez: se explicita la distinción de soporte. No hay inserciones aceptadas.
- **Tectonic, RAW→REPAIR:** 47 descartes por puntuación. Trece son pérdidas de identidad de ataque; los otros 34 no tienen arista de ataque con la referencia anotada. Nueve pérdidas de nota completa y cinco ganancias de completa por corrección del final. No hubo inserciones aceptadas ni ganancias de ataque.
- **REPAIR→GROUPED:** no cambia ninguna identidad puntuada. En Tectonic hay 173 → 170 filas tonales globales: las tres ausentes después de agrupar ya tenían inicio negativo, no aparecen entre los miembros de ningún grupo y no fueron descartadas por la deduplicación de pista. Dos filas de GROUPED siguen fuera del soporte por el final; la salida stock no se confunde con la puntuable. Neon conserva 115 → 115 filas tonales.

En el código fijado de Dettato 2.0.1, `EvidenceRepairer.edits/apply` decide conservación por puntuación stock 0,4 con veto separado para inicio propuesto fuera de la ventana de 8 s. También cuantiza correcciones de inicio y escala duración. Las inserciones potenciales tienen puerta 0,6 y su propia deduplicación; no son las filas RAW rescatadas. El agrupador aplica asignación de pistas y `_tracks` puede deduplicar dentro de una pista. Esto no explica las pérdidas del ámbito anotado de estos dos bancos.

## Alternativas, abstención y bloqueo

El [registro diagnóstico](phase16i/audit.py) recibe solo la traza observada. Conserva para cada propuesta el ID RAW o ID de inserción, el índice REPAIR, las representaciones enlazadas, el motivo y `ABSTAIN`. Si falta o contradice el linaje verificado, rechaza la traza; si la salida tonal no coincide exactamente con la devuelta por stock, también. No publica notas ni fusiona representaciones. No se trata un duplicado, un final corregido o una fila fuera del WAV como propuesta automáticamente utilizable. Las referencias se abren para la comparación, no para construir o decidir el registro.

El motivo de descarte identifica **dónde** se tomó la decisión, no **si** fue musicalmente correcta: la misma operación pierde ataques correctos y elimina emisiones sin correspondencia en ambos bancos. Conservar finales RAW indiscriminadamente también desharía correcciones correctas. RAW, REPAIR y GROUPED comparten evidencia: el registro no añade un testigo independiente de reataque frente a nota sostenida o eco, ni de fin de comando. Por eso se conserva la alternativa para revisión o QA, sin asignar probabilidad ni habilitar una selección. No se reutiliza ninguna regla rechazada. Ediciones aplicadas: **cero**. Reversión: omitir el registro; la salida stock no depende de él.

## Reproducción

- Con los WAV y referencias congelados y autorizados, usar [captura pasiva](phase16i/capture.py) para Tectonic: `python capture.py TECTONIC.wav TECTONIC.trace.json`. En el PYTHONPATH: observador y dependencias del commit fijado, Dettato 2.0.1 con pesos stock locales. Para Neon puede usarse la traza histórica de 110 con el SHA indicado. `python audit.py tectonic TECTONIC.trace.json TECTONIC.refs.json`, o `neon` con sus dos entradas. El script comprueba la identidad de referencia y el SHA de WAV consignado por la captura. Las trazas son privadas; no empaquetarlas.
- `python -m unittest -v` desde `phase16i/`: nueve controles sintéticos superados (paridad, soporte físico, descarte, linaje inválido, inserción ilegítima, ambigüedad, ID duplicado y salida intacta). El registro usa solo la biblioteca estándar de Python; la captura usa las dependencias e identificadores de [evidencia agregada](DETTATO-STAGE-ALTERNATIVES-EVIDENCE-303.json), SHA-256 `05f9e57ffd919efc1004aab1347f00400b81ce56b0f53077a925aaa5b891bc9b`. Licencias de Dettato y fuentes musicales según 110 y 230; no se redistribuyen grabaciones, listados por nota ni pesos.
- Para Codex: aprovechar únicamente la traza y los recuentos como QA. No sustituir RAW, REPAIR o GROUPED ni convertir el registro en un exportador de notas. No se modificaron Codex, PR #119, maestro privado ni PRACTICE.
