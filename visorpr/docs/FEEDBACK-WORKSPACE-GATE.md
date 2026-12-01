# Puerta de integración Feedback autorizado — plan, no implementación

Precondición: CI verde del almacén ScopedFeedbackStore e identidad GitHub. La GUI del editor offline está validada en emulador; conservarla. No activar el editor autorizado antes de verificar los límites descritos.

| Paso | Cambio previsto | Criterio de aceptación |
|---|---|---|
| 1 | Vincular editor autorizado a workspace numérico usuario/repositorio y a una generación de sesión | Al cambiar cuenta, repo, cerrar sesión o caducar, ocultar datos y anular callbacks de la generación anterior |
| 2 | Selección y recuperación de borradores por workspace, sin lastDraft global | Un UUID ajeno no se abre ni se modifica; la muestra conserva su espacio y las notas previas |
| 3 | Escrituras serializadas por UUID y revisión, no canal conflado global al cambiar workspace | La última edición de cada nota llega a disco; confirmación tardía nunca actualiza otro editor. Si falla el guardado, indicar estado y no perder datos silenciosamente |
| 4 | Contexto de PR/nodo/visor desde snapshot autorizado actual | El origen de una nota no se modifica al navegar; Nueva nota captura contexto actual |
| 5 | Vincular captura, clip, preview y dictado a UUID/workspace/generación de inicio | Resultado de SAF, permiso de voz o captura tardía se descarta si cambió el origen; no mostrar miniaturas de otro espacio; cancelar reconocimiento al salir |
| 6 | Revisar almacenamiento de contenido privado y borrado | Room/archivos privados no equivalen a cifrado adicional; evitar respaldos y logs; definir política de borrado y protección antes de habilitar persistencia sensible |
| 7 | Pruebas unitarias/Room, Robolectric y recorrido emulador por hito | Dos cuentas, dos repos, mismo número PR, edición y cambio rápido, resultado tardío, caducidad, rotación, reinicio, recuperación y errores. Fixtures explícitos; prueba real por separado |

Hallazgos de código actual: FeedbackViewModel conserva initialContext único, lastDraft global y Channel.CONFLATED; son válidos solo para el laboratorio de un espacio, no para cambio de cuenta. FeedbackOverlay asocia el resultado de SAF al draftId actual, no al UUID de inicio; el callback de dictado utiliza estado actualizado. Estos puntos deben corregirse o encapsularse antes de ampliar el uso. El preview debe verificar pertenencia; no aceptar un UUID arbitrario. No permitir capturas del visor autorizado con contexto offline. Mantener el modo autorizado deshabilitado mientras se integran estas guardas. El contrato de envío privado sigue aparte, sin escritura remota ni ampliación de permisos. No generar APK por documentación.
