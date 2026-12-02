# VP-041 / VP-042 — Auditoría de cobertura AUTO-RESOLVED 2026-12-02

Auditoría de solo lectura durante el CI 46842776319 (código 7a5b657). No sustituye el ensayo de emulador ni modifica los productores. Sin acceso a feedback privado.

## Fuentes fijadas
- Rama de estado: [6d110b2251fe0b881819afd72c2a7338be4d18ec](https://github.com/josxtm/FM1-USB-MULTIBOOT-/tree/6d110b2251fe0b881819afd72c2a7338be4d18ec/dashboard/data).
- Contrato vigente: docs/fm1-practice, HEAD observado bfc4ef76031fa719c6f8810004eb7e7c86aa1884; AUTO-RESOLVED.md blob 10519da202e3c0293080d7eacfb43078e52fbed3, guion 1.3. La consulta del fichero fue por rama; no se ha verificado su inclusión en ese commit por árbol.
- El mapa schema=1, status=proposed y protocol=FM1 AUTO-RESOLVE GOD MODE v1.0 conserva 16 nodos, 23 aristas declaradas y cuatro rutas de órdenes. El contrato v1.3 conserva este formato como fuente histórica/declarada; no renombrar ni reescribir el mapa desde VisorPR.

## Cobertura observada
| Archivo | Blob | Eventos de orden/piloto | Paquetes |
|---|---|---:|---:|
| god-mode-events/analyzer.json | 88fe91f9cc1fbf2cc8881a2fcba51779585556ce | 2 | 0 |
| status/analyzer.json | 9d3296cfe9e07d4b26e82c1cdcd94bcc55272136 | 2 | 0 |
| status/practice.json | 1cf4dbf963bd62d4f3ae456156277634466a58ac | 2 | 1 |
| status/knowledge-radar.json | 90d97e69467c9e63089a303435ed4af2e3b46f0e | 6 | 0 |
| status/wifi.json | 24d9ccf759219c4c7b98ceb2408c72b521f8036d | 0 | 0 |
| status/agenda.json | 9707d48ad14093c9f2beb0ce6df74c6a73f40a37 | 0 | 0 |

Total 13 registros, mismos IDs observados en el extracto histórico según inspección de la fuente y el inventario anterior; no se compararon todos los campos byte por byte en este turno. Los cuatro productores configurados existen; Agenda no tiene campos de eventos y queda fuera del lector. No hay status/screen.json, status/choa.json, status/chocor.json ni status de los otros nodos en el directorio consultado. Esto NO acredita que esos nodos estén pausados, inactivos o sin trabajo. SCREEN aparece habilitado en una nota posterior del contrato, pero las referencias a pausa son históricas. No se comprobó su programación efectiva en este turno.

## Próximo lote (después de CI)
1. Exponer alcance de lectura: mapa declarado, revisión, lista de cuatro productores, disponibilidad y distinción entre sin registros y fuente no disponible.
2. Separar el identificador de protocolo del mapa del contrato operativo. Etiquetar explícitamente la procedencia; no asignar v1.3 al mapa antiguo ni consultar un archivo mutable de otra rama como si perteneciera al mismo snapshot.
3. Probar igualdad de IDs y contenido de eventos entre las revisiones fijadas, y mantener rechazo de reescrituras. Un nuevo SHA no equivale a tráfico nuevo.
4. Si aparece un productor nuevo, revisar contrato/ruta/esquema y añadir una prueba de fixture antes de ampliar la lista GET permitida. No introducir lectura masiva o rutas arbitrarias.
5. Presentar coordinación CHOA/CHOCOR como evidencia documental independiente cuando se valide su esquema y revisión. No convertir hallazgos/tareas/estado operativo en eventos de tráfico ni modificar su ejecución.

Criterio A06: cobertura parcial explícita, referencias verificables por evento/arista, ninguna animación inferida, ninguna escritura en rama de estado. Sin cambios de código en este lote documental; CI activo no cancelado deliberadamente.
