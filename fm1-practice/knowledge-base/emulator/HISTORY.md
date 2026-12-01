# Historial de FM1 Emulator / QA

Revisión documental: 2026-12-01. Hitos recuperados, no inventario exhaustivo de ejecuciones.

| Referencia | Evidencia y cambio | Límite |
|---|---|---|
| README histórico (29-11) | 254 enlaces anunciados de 499 entradas, tres adaptadores iniciales. | Cifra histórica de enlaces, no total probado ni cobertura vigente. |
| [PR #82](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/82) | Reanudación verificable por huellas, identidad y procedencia; fusionada en db34515bc6957490f6af8e8017196fbc099fbc86. [CI 46531298318](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46531298318): validate PASS. | Browser SKIPPED. No nueva observación remota acreditada. |
| [PR #86](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/86) | Reintento local acotado 502/504 antes de acción; rechazo de repetición de efecto incierto. [CI 46536562245](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46536562245), [job 142263923145](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46536562245/job/142263923145): 12 tests OK y sintaxis PASS. | Browser SKIPPED (job 142264094457); los tests de recuperación son mocks, no resultados del navegador ni física. |
| [PR #104](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/104) | Procedimiento permanente de mantenimiento integrado en la base central. | No acredita nuevo lote QA. |

El conector de consulta de workflows por commit expone ejecuciones de PR, no inventario completo de push. No se ha recuperado aquí el último JSON/CSV de navegación ni su digest; no afirmar que no existan o que las páginas se hayan probado nuevamente.

## Unreleased — normalización documental
README ampliado, operación, criterios de validación, historial y límites; sin cambios del motor, adaptadores, solicitud, workflow o resultados históricos.

## Ficha de cada ejecución relevante

~~~markdown
Fecha UTC / revisión de código / PR / run / job:
Catálogo (fecha y SHA), índice (SHA), motor (SHA), timeout:
Selección offset/limit y concurrencia:
Validación de motor: PASS/FAIL/SKIPPED/NO ACREDITADO:
Navegación: estado y conteos; observaciones nuevas vs históricas:
Intentos y errores, alternativa o motivo de no repetir:
Adaptador y evidencia de frame/control:
Ejercicio / física: NOT_EXECUTED salvo evidencia explícita autorizada:
Artefacto JSON/CSV, digest verificado y limitaciones:
Siguiente lote o criterio de reintento:
~~~

Conservar la fecha de cada observación, referencias e intentos fallidos. No crear registros ficticios por no-op ni confundir una nueva versión de artefacto con versión del firmware. [Mantenimiento permanente](../DOCUMENTATION-MAINTENANCE.md).
