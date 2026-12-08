# FM1 — Directiva transversal de almacén central privado v1.4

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

## Índice maestro privado y recuperación por consumidor (v1.1)

El FM1 MASTER FILE INDEX es el catálogo privado del almacén, no otro repositorio de entregables ni una autorización de acceso. Consultar la página privada desde las instrucciones autorizadas del nodo; si no está accesible, consultar la Biblioteca canónica. No almacenar la URL privada o sus identificadores en este repositorio público.

- Buscar por módulo y nombre/version exactos. El índice mantiene ruta, referencia privada auténtica, tamaño, SHA-256 cuando verificado, estado de archivo, fecha y estado de aprobación separado. Un nombre coincidente o una versión más reciente no autorizan sustituir el maestro.
- La tarea central existente concilia el depósito y actualiza el índice cada hora. Paginación completa, identificadores únicos, conservar las variantes y el inventario anterior si la consulta falla; verificar lectura posterior y no afirmar actualización si falta acceso.
- Recuperar los bytes mediante una herramienta de archivos autorizada, comprobar tamaño, SHA-256 conocido e integridad del formato. La lectura del índice o de metadatos de una página no acredita descarga binaria; la lectura de Pages no admite ZIP/APK ordinarios.
- Si falta acceso, registrar `BLOCKED_ACCESS` con entorno, etapa, error concreto y archivo solicitado; intentar únicamente una vía privada alternativa autorizada y verificable. Si ninguna existe, conservar el bloqueo y continuar trabajo independiente. No utilizar el repositorio público, enlaces de sesión ni mecanismos que eludan restricciones.
- CHOA distingue `INDEX_FOUND`, `ARCHIVED_VERIFIED`, `HASH_VERIFIED` y `BLOCKED_ACCESS`; el acceso se certifica por consumidor y ejecución, no por el éxito del almacén central ni por otro nodo. CHOCOR coordina bloqueos reales sin crear canales nuevos. En el siguiente ciclo autorizado de cada nodo, incorporar evidencia de recuperación real cuando proceda, con fecha, resultado y referencia sanitizada. No activar tareas pausadas ni forzar una prueba ajena al alcance.
- Primera evidencia independiente: STEPPA recuperó y verificó dos archivos ZIP de PRACTICE el 08/12/2026. Consultar el [registro técnico sanitizado](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/60c90754e6ed2f7e18a177a66674adb0ba85ad91/fm1-practice/knowledge-base/reports/STEPPA-S01-S04-CONTROL.md). Esta evidencia elimina el bloqueo de acceso de esa ejecución, no certifica el resto de los módulos.

## Recuperación redundante privada (v1.2)

El propietario ha autorizado Dropbox como réplica secundaria de entregables elegibles. La Biblioteca sigue siendo el origen canónico y el MASTER FILE INDEX el catálogo. Las rutas y referencias privadas se consultan exclusivamente en las instrucciones privadas autorizadas o el índice; no se publican en GitHub.

- Antes de pedir otro adjunto al propietario, cada consumidor intenta localizar la versión exacta mediante el índice, recuperar desde la Biblioteca y, si no es posible, consultar la réplica Dropbox mediante una conexión autorizada. Comprobar existencia, tamaño, SHA-256 e integridad antes de utilizar el archivo. No confundir existencia de un conector, referencia o enlace con acceso binario real.
- La tarea central existente concilia ambas ubicaciones. Solo replica artefactos autorizados para la audiencia del destino; no copia reservas ciegas, credenciales, kits de firma ni material restringido. No sobrescribe ni elimina originales; registra ruta e identificador del proveedor, estado y evidencia en el índice privado. No conserva enlaces temporales ni crea enlaces públicos.
- Distinguir `PENDING_REPLICA`, `REPLICA_FOUND`, `REPLICA_CONTENT_VERIFIED` (huella del proveedor contrastada) y `HASH_VERIFIED` (bytes recuperados y SHA-256 comprobado). Si faltan herramientas o permisos, registrar `BLOCKED_ACCESS` y continuar el trabajo independiente sin inventar entregables.
- Existe un piloto de réplica con subida y metadatos comprobados. Esto no certifica una descarga independiente ni la cobertura completa. La aceptación sigue siendo por consumidor y por archivo. Los colaboradores externos requieren autorización y conexión propias; no asumir permisos por pertenencia a FM1.
- CHOA audita el acceso y CHOCOR coordina bloqueos conforme a sus funciones. Mantener tareas pausadas, frecuencias, permisos, arquitectura y exclusión de mantenimiento de Manager. No crear ejecutores adicionales.

## Prioridad operativa y explotación (v1.3)

Aprobado por el propietario el 08/12/2026. La finalidad del respaldo es disponibilidad de entregables necesarios, no duplicación exhaustiva del histórico. Este criterio sustituye cualquier objetivo de cobertura porcentual histórica.

- Conservar íntegramente los originales y versiones existentes. Replicar en Dropbox, cuando esté autorizado, la versión vigente de desarrollo, la estable/aprobada, las versiones de rollback necesarias y nuevos entregables elegibles. Clasificar según evidencia de dependencias y aprobación, no exclusivamente por fecha o nombre. Si falta evidencia, mantener el archivo histórico disponible bajo demanda en el depósito canónico; no eliminar ni declarar obsoleto automáticamente.
- Organizar cada entregable independiente por módulo, sin ZIP global. Mantener un índice JSON privado versionado de réplicas efectivas y verificar su lectura. No publicar rutas, referencias privadas ni inventarios aquí. No contabilizar un histórico no requerido como incidencia o criterio de cierre. No pedir resubidas masivas.
- La recuperación se prueba durante la actividad habitual autorizada. Escalar solo bloqueos de archivos necesarios tras consultar las vías autorizadas; no activar pausados ni forzar pruebas artificiales. Mantener diferenciadas la existencia, la integridad de la réplica y la descarga de bytes verificada por consumidor. La implantación operativa no equivale a certificación universal de acceso.
- Los permisos y las pruebas de colaboradores externos quedan pendientes hasta autorización expresa del propietario y comprobación real por entorno. Se conservan las exclusiones de materiales restringidos, las funciones de CHOA/CHOCOR y la cadencia y pausas existentes.

## Puerta de cierre obligatoria con doble respaldo (v1.4)

Orden del propietario del 08/12/2026, aplicable desde esa fecha a todos los hilos, agentes y módulos productores FM1, presentes y futuros. Esta sección prevalece sobre cualquier criterio anterior incompatible, sin ampliar permisos ni levantar restricciones de privacidad.

- Alcance: todo archivo nuevo generado como entregable o versión persistente (ZIP, HTML, APK, PDF, informes, código fuente, datos, documentación y demás formatos). Los temporales internos de compilación o ejecución no son entregables. No obliga a duplicar históricos innecesarios.
- Antes de validar la acción generadora o declarar cerrada la entrega, el productor guarda la copia exacta tanto en el almacén central privado como en Dropbox, en sus rutas autorizadas por módulo. No diferir la primera copia a la conciliación periódica. Usar ambos destinos si son accesibles y autorizados; no exigir intervención del propietario si existe una alternativa autorizada.
- Verificar por destino existencia posterior, nombre/version y tamaño, y SHA-256 cuando se disponga de los bytes recuperados. Registrar fecha UTC, módulo, revisión, tamaño, SHA-256 del original cuando disponible, referencias privadas, estado individual de cada destino y evidencia real. Mantener el índice maestro privado y el índice de réplicas mediante los procedimientos existentes. No confundir hash del original con hash verificado de la copia.
- Dos copias verificadas: VALIDATED_DUAL. Una copia verificada y el otro destino inaccesible, bloqueado o no autorizado: VALIDATED_SINGLE, con motivo y segunda copia PENDING_REPLICA cuando proceda. Ninguna copia verificada: NOT_VALIDATED; no cerrar la entrega. Una segunda copia accesible pero aún no realizada no satisface la regla de doble respaldo. La validación de almacenamiento no sustituye pruebas funcionales ni aprobación del producto.
- Los bloqueos de la segunda copia se registran para conciliación por el mecanismo central existente en su siguiente ejecución autorizada, sin crear automatizaciones. Si el material no puede replicarse por privacidad, respetar la restricción y utilizar únicamente el destino permitido. Nunca publicar originales privados en GitHub como sustitución.
- En el informe de cada entrega mostrar ambos estados y el resultado de la puerta de cierre. CHOA comprueba evidencias, CHOCOR coordina bloqueos; Agenda refleja únicamente hechos verificados. Los nodos deben consultar esta directiva vigente en su siguiente ejecución autorizada. No simular acuses ni reactivar nodos.

## Privacidad
GitHub solo conserva esta regla y evidencia sanitizada autorizada. No publicar archivos maestros, contenidos, nombres sensibles, enlaces privados ni identificadores. No cambia la arquitectura, los permisos, la autoridad de AUTO-RESOLVED ni el contrato de conocimiento.
