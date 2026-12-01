# F1 — lote de persistencia y modelos

Fecha: 2026-12-01. Cambios del producto aislados en feat/visorpr-android.
- Room 2.7.2 con kapt Kotlin 2.1.21: posiciones con cuenta/repositorio/vista/orientación/nodo como clave; borradores UUID con contexto inmutable y revisión monotónica. La base está en almacenamiento privado, backup deshabilitado. No se conectan tokens, red, adjuntos ni envío.
- Modelo de grafo con topología declarada separada de eventos observados. Rechaza referencias inválidas, pérdida/alteración de historial, IDs repetidos y cambios sin nueva revisión. No reproduce eventos históricos al abrir o cambiar de proyecto.
- Coordenadas normalizadas y cálculo de anclaje en borde; no zoom.
- 20 pruebas unitarias nuevas escritas (11 grafo, 5 geometría, 4 feedback). CI pendiente; no se afirma ejecución de pruebas de Room en dispositivo.
- La documentación de Agenda confirma que la interfaz reside en el Site privado; la rama fm1-dashboard-status no contiene HTML. Fuente: dashboard/DOCUMENTATION.md. El bloqueo visual continúa. No sustituir la GUI ni modificar Agenda.
- Pendiente: verificar CI, pruebas instrumentadas de persistencia, conectar los modelos al UI, recuperar dist/index.html original y habilitar feedback local. No APK en este lote.
