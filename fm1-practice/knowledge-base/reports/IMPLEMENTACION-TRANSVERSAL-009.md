# MWAVE-FM1 — implementación transversal, informe 009
Fecha: 2026-11-30.

## Actualización de alcance por orden del usuario
Manager, Zero W y Multiboot quedan aplazados. Esta instrucción prevalece sobre la fase 10 del informe 001 hasta nueva orden. WIFI y SCREEN siguen pausados. Agenda no se modifica hasta acreditar el funcionamiento operativo de AUTO-RESOLVED. Prioridad: AUTO-RESOLVED, CHOA, CHOCOR, base central, PRACTICE, ANALIZER, Knowledge Radar y Emulator/QA; después Agenda. No cambiar frecuencias ni restricciones de seguridad.

## Validaciones
PR #82 fusionada en db34515bc6957490f6af8e8017196fbc86; CI 46531298441, 46531298480 y 46531298318 correctos. Pendiente ensayo de reutilización con artefacto real. PR #80 ANALIZER abierta, sin ejecuciones devueltas ni para cabecera ni para merge de prueba; no fusionar sin evidencia. Caso SQ-80: ruta de resultado todavía ausente en rama documental y no se observan acuses nuevos en los estados de Radar/PRACTICE consultados. No certificar prueba operativa.

## CHOA — línea base automática
- Nuevo choa_baseline.py consulta exclusivamente una ejecución push satisfactoria del workflow oficial, rama docs/fm1-practice y SHA exacto de la base del evento.
- Comprueba identidad, expiración, límites de tamaño y SHA-256 del ZIP, y origen/commit del handoff. No extrae archivos del ZIP al sistema; solo lee el miembro exacto.
- Workflow pasa --previous-handoff cuando la línea base verificada está disponible; si no existe, registra ausencia y conserva inventario inicial. Fallos de API o discrepancias de integridad hacen fallar el CI.
- Seis pruebas unitarias nuevas. Artefacto choa-baseline-status.json identifica procedencia o ausencia. No se suprime auditoría completa ni se considera resuelto un hallazgo ausente.
- Pendiente CI, comparación real con una línea base existente, medición de ahorro de revisión y posible tratamiento explícito de ejecuciones sin artefacto vigente. La búsqueda exacta puede no encontrar baseline; no se sustituye por un commit ajeno.

La automatización transversal mantiene su frecuencia y se actualizó para excluir los tres proyectos aplazados. No se reactiva ningún módulo.
