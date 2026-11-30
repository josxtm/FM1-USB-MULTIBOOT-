# MWAVE-FM1 — implementación transversal, informe 003
Fecha: 2026-11-30.

## CHOA
PR #76 fusionada en 208afc3e1cbb0f8c52fad981656b2055df74154a. CI 46528556617 y 46528556759 satisfactorios. Comparación de dos informes reales y línea base automática siguen pendientes; la auditoría completa se mantiene.

## CHOCOR — primer incremento
- cho/task_queue.py genera una cola consultiva reproducible por prioridad de solicitud, propietario e ID.
- Diferencia dependencias pendientes, propietario a revisar, bloqueo, solicitud inactiva, hallazgo no observado, tarea terminal y candidato a revisión.
- Las propuestas sin aceptar permanecen separadas. Un candidato no constituye orden ejecutable. No se asigna ni cierra trabajo automáticamente y se respetan pausas y permisos.
- sync_audit.py publica chocor-task-queue.json y chocor-task-queue.md junto con los informes existentes.
- test_chocor_queue.py incorpora siete pruebas de prioridad, dependencias, propietario, estado, desaparición de hallazgo y reproducibilidad.

Pendiente CI y comprobación con registros reales; validar coherencia con la autorización efectiva de AUTO-RESOLVED, reintentos, concurrencia y cierre con evidencia. No se modifican Agenda, frecuencias, nodos pausados, firmware, bootloader ni hardware.
