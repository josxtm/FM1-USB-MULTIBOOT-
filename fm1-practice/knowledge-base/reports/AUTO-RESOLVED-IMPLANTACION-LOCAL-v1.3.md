# AUTO-RESOLVED v1.3 — autonomía resolutiva individual
Fecha: 2026-12-01, Europe/Madrid.
Base: 1eedebf790f46fb41bc1f5db6d602d620581de78; PR #85 fusionada tras CI 46534341029/46534341008 (90 pruebas, 0 errores, 2 avisos).

## Cambios realizados en los procedimientos existentes
- Guion maestro v1.3: el ciclo interno funciona con o sin orden, alternativa acotada, preservación de límites, tareas independientes y validación. No añade ejecutor, coordinador, nodo ni automatización.
- CHOA: si el baseline opcional no se puede leer o validar, emite inventario completo con diagnóstico; no oculta errores del informe actual.
- CHOCOR: next_review_by_project recomienda el primer candidato de revisión independiente por propietario según prioridad, sin conceder autorización ni cerrar tareas bloqueadas.
- Base central: publicación atómica por archivo de informes, índices y HTML, no reescribir bytes idénticos; ZIP completo comprobado antes de reemplazar. No implica transacción de todos los archivos ni arbitraje entre escritores.
- Knowledge Radar: publicación local atómica de latest.json; mantiene los fallbacks independientes de fuentes y el límite de un intento diario.
- Emulator/QA: reintento único HTTP 502/504 antes de enviar controles; errores conocidos del navegador quedan aislados por firmware, no reintentar acciones de efecto incierto. Mantiene historial de intentos.
- PRACTICE y ANALIZER: utilizar integradores y pruebas existentes; el guion define fallback propio y preservación de privacidad/RX. PR #80 de ANALIZER sigue pendiente de CI. No se toca maestro privado ni APK.
- Agenda: procedimiento de supervisión local definido; sin cambios de código del visor ni permiso para ejecutar trabajos de producto.
- WIFI/SCREEN pausados; Manager/Zero W/Multiboot aplazados.

## Pruebas nuevas
Ocho pruebas de fallback CHOA, candidato independiente CHOCOR, publicación idempotente y fallo inyectado de reemplazo de archivos/ZIP. Cuatro pruebas asíncronas QA: reintento recuperado, exclusión 403/404/429, error de punto incierto y límite de intentos. Pruebas sintéticas; pendiente CI de esta revisión y ciclos ordinarios reales.
No es una garantía de resolución de cualquier error. El protocolo exige continuar trabajo ejecutable y detener efectos inseguros. No se cambian permisos, firmware, bootloader o hardware, ni se promete ejecución exactamente una vez.
