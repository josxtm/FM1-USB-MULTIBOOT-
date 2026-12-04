# AgendaPR — Estado y puertas de aceptación

## 04/12/2026 — Inicio
Base de rama: main 6bb3bbc64a978c88a179eba3f5f0157e1745a383. Alcance exclusivo agendapr/. Se inspeccionó la rama fm1-dashboard-status en d8cae0805e0c56fc4be5efe79b3f8a5d163f73e2: 16 nodos de topología declarada según documentación, 23 aristas; datos y documentación, no HTML/JS/CSS del Site. La revisión de fuente Site citada en documentación no existe como commit del repositorio consultado. Búsqueda en archivos y Library no recuperó el exportado. No se pudo leer el navegador conectado desde el contexto Android. No se modificó Agenda, VisorPR ni su tarea programada.

| Fase | Puerta verificable | Estado |
|---|---|---|
| 0 | Recuperar exportación real HTML/JS/CSS/SVG y recursos; registrar revisión, fecha, SHA-256, inventario de archivos y dependencias; conservar acceso privado | BLOCKED |
| 1 | Ejecutar fuente sin modificaciones; contrastar contra Site actual a igual viewport y datos | PENDING |
| 2 | Contenedor Android que ejecuta la misma fuente; comprobar navegación, almacenamiento y acceso a datos sin eludir autenticación | PENDING |
| 3 | Comparación visual e interacción: mismos nodos, paquetes, cables, colores, fichas, arrastre, posiciones; pantalla completa portrait/landscape sin barras innecesarias | PENDING |
| 4 | Comprobar consulta periódica 60s y antigüedad de cada fuente; caché y offline explícitos; no confundir consulta con evento | PENDING |
| 5 | CI, emulador, prueba física con el propietario; candidato APK y firma persistente propia del paquete, solo tras aceptación | PENDING |

No reutilizar el renderer de VisorPR. No crear un HTML de sustitución. No aprobar paridad sin fuente original y prueba comparativa. Mantener el Site operativo sin cambios. No hay build reproducible hasta recuperar el código. Próximo insumo: exportación ZIP/HTML original del Site (incluidos recursos externos necesarios).
