# MWAVE-FM1 — implementación transversal, informe 001
Fecha: 2026-11-30. Alcance: mejoras de la auditoría general. No sustituye a los registros de coordinación ni concede permisos adicionales.

## Fase 1: AUTO-RESOLVED
Estado: integrado, validación operativa pendiente.
- PR #73 fusionada mediante comprobación del SHA de cabecera 6ddd8fa8f41169769ad10d026d91ff0b4f783342; merge d0c68592ab43bf609f0ff3b920a29497c5c1987a.
- CI previo 46526246251: todos los pasos correctos, incluida verificación de órdenes y paquetes. Catálogo 46526246165 correcto.
- PR #74 ya fusionada en c84cc4efbac2741b1146e4b42babdaf3553b8444; observador 46525955854 correcto.
- Fallo histórico 46462402081: ID repetido de Knowledge Radar. No se reprodujo en CI previo de #73; no se certifica su eliminación permanente.
- Caso operativo seleccionado por #73: tarea choa-d6005e406932fd7cbcb1483b, Knowledge Radar → resultado SQ-80 → PRACTICE. Respetar propiedad del nodo; no crear orden duplicada ni simular acuses.
- Pendiente: CI posterior a fusión, revisión y resultado real, recepción independiente, recuperación tras interrupción y ausencia de efectos duplicados. Cierre solo con referencias verificadas.
- WIFI y SCREEN permanecen pausados. Agenda no se modifica en esta fase.

## Orden de trabajo y criterios de aceptación
1. AUTO-RESOLVED: cierre operativo real y regresión de identificadores, recuperación, concurrencia.
2. CHOA: auditoría incremental con línea base reproducible, gravedad, conflictos y verificación de evidencia; comparar contra auditoría completa y conservar alertas críticas.
3. CHOCOR: cola de tareas idempotente, dependencias, prioridad, propietario, reintentos limitados y cierre acreditado; prueba de asignación ambigua, bloqueo y recuperación.
4. Base central: índices diferenciales por destino, conflictos resueltos mediante fuentes y preservación de histórico; pruebas de aislamiento y reproducibilidad.
5. PRACTICE: manifiesto único de versión, importación incremental, pruebas offline de navegación y laboratorios. ZIP privado de un HTML; nunca publicar material privado.
6. ANALIZER: importación persistente, replay, matriz y contrato versionado para SCREEN; RX por defecto, sin TX ni Flash no autorizados.
7. Knowledge Radar: caché por fuente y revisión, normalización, clasificación técnica musical, consulta única al catálogo por día y acuses idempotentes.
8. Emulator/QA: fixtures y pruebas selectivas por versión y tutorial, separar simulación de hardware.
9. Agenda: estado por nodo, frescura, ETag, telemetría observada y rutas; no inventar porcentajes o actividad. Solo después de validar protocolo, sin desarrollar productos desde Agenda.
10. Manager, Zero W, Multiboot: validar en fases independientes y read-only por defecto; no modificar hardware, bootloader ni firmware sin autorización específica. SCREEN y WIFI: conservar pausa; documentar pendientes, no reactivar.

## Reglas transversales
Consultar AGENTS, PROJECTS, STATUS, CONTRACT, MODULE-RESPONSIBILITIES, lotes e índices y PR activos antes de modificar. Un responsable por ruta; usar ramas aisladas, SHA de lectura y PR, no pisar trabajo de Codex ni otros agentes. Preferir reutilizar PR existentes con revisión y CI favorable. Para cada evento, conservar historial y deduplicar por ID solo si contenido idéntico; una colisión de contenido es error, no ocultarla. No repetir efectos si resultado verificable existe. Publicar por fase informe con cambios, SHA, CI, pruebas, limitaciones, pendientes y KPI medibles; no declarar cierre por mera actividad documental. No cambiar frecuencias ni activar módulos pausados.
