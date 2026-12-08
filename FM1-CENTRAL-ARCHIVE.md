# FM1 — Directiva transversal de almacén central privado v1.0

Aprobación del propietario: 2026-12-08. Aplicable a todo productor de entregables FM1, en sus ejecuciones autorizadas. No es un nodo, canal de órdenes, permiso nuevo ni almacenamiento público.

## Fuente y recuperación
El depósito canónico privado es la carpeta `/ALMACEN CENTRAL/FM1/` de la Biblioteca ChatGPT del propietario. Consultar el almacén antes de solicitar otra subida o reconstruir un original. Seleccionar versión y estado de aprobación expresamente; la más reciente no equivale a aprobada. No publicar URL privadas, identificadores de biblioteca, bytes, credenciales ni inventarios privados en GitHub.

## Puerta de cierre de entregables
1. Para cada ZIP, HTML o APK entregable generado, conservar nombre versionado, módulo, fecha UTC, tamaño, SHA-256 cuando se disponga de bytes, fuente/revisión, estado de pruebas y aprobación.
2. Guardar copia exacta en la subcarpeta privada del módulo; si la clasificación es incierta, usar `/ALMACEN CENTRAL/PENDIENTES DE CLASIFICAR`. No mover ni eliminar originales ni sobrescribir versiones; comparar huellas antes de deduplicar. No extraer el contenido de un ZIP como requisito de archivado.
3. Verificar existencia, tamaño y, cuando sea posible, SHA-256 por lectura posterior. Distinguir `ARCHIVED_VERIFIED` (verificación de existencia y tamaño), `HASH_VERIFIED` (además hash de copia recuperada), `PENDING_ARCHIVE`, `BLOCKED_ACCESS` y `NOT_APPLICABLE`. Si faltan permisos o bytes, preservar referencia autorizada y registrar bloqueo, no recrear ni cerrar la entrega como archivada. El desarrollo independiente puede continuar. CI no tiene por defecto acceso a la Biblioteca.
4. Informar al propietario ubicación privada y versión; no confundir enlace temporal, CI verde o publicación documental con archivo archivado. No declarar cierre íntegro de una entrega de estos tipos sin verificación de archivo o aceptación explícita de excepción por el propietario.
5. Cada consumidor autorizado recupera el archivo por nombre/versión y verifica integridad antes de modificarlo; genera una versión nueva. Respetar material protegido, reserva ciega y restricciones propias.

## Coordinación
- Cada productor guarda sus propios artefactos en su ejecución normal. La reconciliación privada existente revisa archivos no archivados sin duplicar ejecutores.
- CHOA audita referencias, tamaño/huella si accesible, estado, versión, privacidad y evidencia; el CI público solo valida documentación sanitizada, no certifica el depósito privado.
- CHOCOR coordina bloqueos y dependencias reales a través de registros existentes; no recibe acceso implícito ni crea agentes. Agenda/Dashboard únicamente observan estado verificable, sin modificar GUI ni inventar telemetría.
- Base central, Knowledge Radar (Radar/Knowledge), Emulator/QA y Synchronizer aplican el criterio cuando producen los formatos incluidos; orders/proposals son registros, no productores independientes.
- Alcance: todos los productores actuales y futuros del inventario FM1-UNIVERSE.json: PRACTICE, ANALIZER, SCREEN, WIFI, Manager, Multiboot, Zero W, LINK, MUSIC ANALIZER, Agenda/Dashboard, AgendaPR, VisorPR, STEPPA, CONNECTION LAB, TD-3 PRACTICE, YouTube Radar y demás funciones según corresponda. Para Manager se conserva la exclusión de mantenimiento y desarrollo; archivar únicamente entregables ya generados o futura actividad expresamente autorizada. Mantener pausas, frecuencias, ramas, permisos y límites físicos.

## Aceptación por nodo
En el informe ordinario, registrar referencia a esta directiva, prueba de acceso real (lectura), prueba de guardado y lectura posterior de un entregable auténtico cuando se genere, integridad comprobada, resultado y bloqueos. Sin entregable nuevo, verificar lectura autorizada si procede y marcar prueba de escritura pendiente; no crear archivos ficticios. Nodos pausados: política aplicable en futura ejecución autorizada, sin reactivación. Publicación de la regla no prueba adopción individual; los acuses provienen del nodo real. Usar estados política publicada, adoptada documentalmente, lectura verificada, escritura verificada y bloqueado/pendiente; no simular acuses.

## Privacidad
GitHub solo conserva esta regla y evidencia sanitizada autorizada. No publicar archivos maestros, contenidos, nombres sensibles, enlaces privados ni identificadores. No cambia la arquitectura, los permisos, la autoridad de AUTO-RESOLVED ni el contrato de conocimiento.
