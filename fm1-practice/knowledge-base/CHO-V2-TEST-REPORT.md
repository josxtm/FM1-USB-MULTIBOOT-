# Informe de pruebas de CHO v2

Referencia `7dfa109ad9446af8f14e6da3583350f9d9947615`. Python 3.12. La ejecución base pasó 9 pruebas. La ejecución de CHO v2 pasó las 9 pruebas y las 24 pruebas de aceptación.

| Pruebas | Cobertura ejecutada |
|---|---|
| AT-01–AT-06 | Lotes históricos, shared, destinos dinámicos y desconocidos, ciclos, dependencias inexistentes y opcionales |
| AT-07–AT-14 | Evidencia, confirmación, clasificación física, duplicados, fuentes compartidas, conflictos, propagación y rutas huérfanas |
| AT-15–AT-20 | Coordinación persistente, transiciones, eventos duplicados, reproducibilidad, integrador UNICO y proyección Wi-Fi |
| AT-21–AT-24 | Inventario fijado, ramas observadas, integridad ZIP, alcance del diff y errores controlados |

Los índices históricos conservan todos los campos ajenos a conflictos, comparados mediante SHA-256 de JSON normalizado. El integrador UNICO procesó los 45 tutoriales con el HTML sintético de su propia prueba. El ensayo con el lote intacto de la PR #40 produjo 10 registros para ANALYZER. La publicación ordinaria expone ese lote externo en la auditoría mientras permanezca fuera de la rama base.

La auditoría local resultó `REVIEW_REQUIRED` con cero errores y tres avisos. Quedaron 66 conflictos históricos, falta evidencia operativa del módulo de transporte USB en los lotes de CHO y la referencia reproducible de main aún mantiene la rama Wi-Fi sin asignar. Los avisos preservan los datos para revisión. Las pruebas cubren el integrador local, los formatos y las proyecciones de datos. El HTML maestro privado y los dispositivos físicos quedan fuera de la ejecución.

Se ejecutó el importador real de ANALYZER del commit `ea45b8131301d37c89310a0f86f3de2675c705f2`. Aceptó los 10 registros Wi-Fi como entradas documentales con transmisión desactivada. El importador exige el vocabulario histórico de destinos y rechaza conflictos sin revisar. Cada índice de producto incluye los conflictos que afectan a ese destino; el índice global y el informe conservan todos.
