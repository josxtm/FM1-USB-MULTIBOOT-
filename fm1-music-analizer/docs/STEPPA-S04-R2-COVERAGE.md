# S04-R2 — cobertura científica monotónica y oráculo independiente

Fecha: 2026-12-08. Base exacta ce6f607d0c4b4ec37f1e2bbcfaea4ea7f3b97664 (PR #170). Candidata aislada, no fusionar. No modifica Dettato, inferencia, audio, corpus real, derechos ni umbrales de selección.

## Incidencia reproducida
evaluation.score_corpus solicita cobertura none para complete cuando existe alguna predicción sin Note Off. matching.score_view podía convertir none en partial al encontrar una referencia sin final. Fixture sintético de dos referencias y dos predicciones, una pareja con final conocido y otra sin final: original devuelve coverage=partial, TP=1, FN=0, recall=1.0 y una pareja, cuando el contrato requiere no medir. También afecta al uso por rol con cobertura none y predicciones vacías. Alcance observado: API de scoring; no se ha ejecutado un caso real admitido de extremo a extremo.

## Corrección
Solo degradar exhaustive a partial; conservar none y partial. No modificar match/solve. None mantiene TP/FP/FN/ambiguity/precision/recall/F1 nulos y listas de identidades vacías, conserva abstained. Attack mantiene la verdad de ataques sin final y las predicciones vacías siguen contando FN cuando existe referencia exhaustiva conocida.

## Evidencia reproducible
Archivo original reconstruido desde conector; git hash-object = 2b93115e97179c6e31e89722cefd8c150760d145, idéntico al blob de GitHub. SHA256 original 3a2ae4f9fe67eddfa35f0ef5b1ec3c4f5565837d51677012363fa780abeb472a. Candidata blob fc47dc6d08135ad06e4ff5554f1ffd2c4127e202, SHA256 6290bb0098da32be9e5f82ed1cd02ce8a89a13ffe6820538393dc0c7ed20c76a.

Ejecución local real con NetworkX 3.6.1 (requisito repositorio 3.7, no acreditado en esta ejecución), módulo matching.py exacto, módulo auxiliar references reducido a la constante TONAL literal del código fuente, sin checkout completo. unittest test_coverage_r2: original 4 PASS / 2 FAIL (exit 1, 0.012s), corregido 6 PASS (exit 0, 0.010s). Oráculo test_match_oracle_r2: 1323 escenarios exhaustivos pequeños y 160 adicionales con semilla fija, 1483 escenarios total, cada uno en orden original e inverso, 2966 comparaciones exactas PASS, 1.783s. Contrasta cardinalidad, costes de ataque y final, desempate, ambigüedad, TP/FP/FN. Búsqueda directa de asignaciones, sin NetworkX en el oráculo. Las cifras no son precisión de transcripción.

Pruebas reproducibles desde steppa_s04: PYTHONPATH=. python -m unittest discover -s tests -p 'test_*_r2.py' -v. Ejecutar también la suite previa completa con dependencias fijadas antes de aceptar R2. Sin host Windows, plugins, JAM auténtico, ejecución de motor, red ni hardware. S04 T1 continúa candidato/validación de regresión; T2/T3, S05/S06 siguen bloqueados. No nuevos ZIP privados.
