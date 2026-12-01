# Incidencias y limitaciones

Auditoría: 2026-12-01. Los antecedentes comunicados por el usuario requieren comprobarse en el maestro actual antes de calificarlos como regresiones vigentes.

| ID | Estado | Síntoma / alcance | Criterio de cierre |
|---|---|---|---|
| PRA-001 | Bloqueo de trazabilidad | RC37 registrada en GitHub frente a RC17 referenciada por producción; maestro vigente no revalidado. | Recuperar archivo exacto, hash y manifiesto, reconciliar historial. |
| PRA-002 | Pendiente de integración | Recepción documental SQ-80 verificada; no incorporación acreditada al maestro. | Integrar una única vez sobre versión e índice fijados y validar. [PR #84](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/84). |
| PRA-003 | Antecedente comunicado | Secuenciador no responde a celdas, notas o volumen. | Probar edición, persistencia, reproducción y volumen en edición vigente. |
| PRA-004 | Antecedente comunicado | ADSR sin respuesta gráfica/sonora esperada; sonido no deseado. | Probar A/D/S/R independientemente y audio didáctico. |
| PRA-005 | Antecedente comunicado | Progresiones no cambian con la nota seleccionada. | Comprobar generación por tonalidad y acordes. |
| PRA-006 | Antecedente comunicado | Atrás/siguiente retorna a portada; solapes y exceso de scroll. | Recorrer rutas y tamaños de pantalla de referencia sin regresiones. |
| PRA-007 | Limitación de entorno | Acceso file:// bloqueado por política de un navegador en ciclo anterior. | Probar navegador objetivo en Android/iPad; distinguir política del entorno de fallo del HTML. |
| PRA-008 | Pendiente QA | No hay prueba independiente del ZIP RC37 ni certificación Android/iPad/FM1 en esta auditoría. | Pruebas sobre archivo identificado y evidencia por dispositivo. |

Referencias históricas: [registro de entregas](docs/releases/README.md) y [README anterior](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/3740c9b86ffd1795bd4677e422f336dd504c94e9/fm1-practice/README.md). Los antecedentes de GUI/laboratorios son objetivos de revalidación procedentes de solicitudes del propietario, no reproducciones nuevas ni issues de causa demostrada. Buscar issues existentes antes de crear otras.
