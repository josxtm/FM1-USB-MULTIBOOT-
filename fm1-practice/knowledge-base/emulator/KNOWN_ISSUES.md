# Incidencias, límites y prioridades

Auditoría 2026-12-01. Se separan limitaciones de diseño y antecedentes; no se han reproducido errores nuevos.

| ID | Estado | Criterio de seguimiento |
|---|---|---|
| QA-001 | Cobertura de navegador vigente NO ACREDITADA en esta revisión; PR #82/#86 omitieron browser. | Recuperar artefactos de push y revisión exacta antes de certificar resultados. |
| QA-002 | Solo tres adaptadores permiten arranque y controles virtuales; otras páginas se observan sin interacción. | Auditar cada adaptador y expectativas por revisión; no pulsar controles desconocidos. |
| QA-003 | Ejercicios musicales y pruebas físicas no ejecutados por el motor. | Mantener NOT_EXECUTED; cualquier ensayo adicional requiere alcance y evidencia propios. |
| QA-004 | Reanudación CLI requiere huellas idénticas y procedencia; workflow no suministra --resume. | No prometer reanudación automática. Conservar observación original y ejecutar nuevo plan si no coincide. |
| QA-005 | Fallos HTTP, selector o frame pueden impedir confirmación; reintento local solo 502/504 previo a acción. | Registrar estado y mensaje sanitizado; no repetir efecto incierto ni convertir fallo de acceso en incompatibilidad. |
| QA-006 | Versión del catálogo y SHA de adaptador no acreditan versión de ejecución remota. | Verificar procedencia exacta y conservar límites. |
| QA-007 | Restricciones de red y APIs son medidas de reducción de riesgo, no aislamiento universal demostrado. | Mantener contexto autorizado sin hardware, no ampliar acciones ni afirmar certificación de seguridad. |

## Hoja de ruta
1. Recuperar la última evidencia JSON/CSV, matriz y huellas del lote antes de programar otro.
2. Continuar selecciones pendientes con plan compatible; evitar repetir lotes ya observados sin regresión, cambio o justificación.
3. Ampliar adaptadores solo en desarrollo propio autorizado, con versiones y expectativas observables; documentar resultados y límites.
4. Mantener separación entre navegación, respuesta de controles, audio/ejercicios y física.
5. Conservar historial, errores y alternativas en cada ciclo; no reparar código o workflows como condición documental.

[Operación](OPERATION.md) · [Pruebas](TESTING.md) · [Historial](HISTORY.md).
