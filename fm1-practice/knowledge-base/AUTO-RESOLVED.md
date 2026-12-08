# PROTOCOLO AUTO-RESOLVED

**Guion maestro · versión 1.3 · 1 de diciembre de 2026.** Este hilo mantiene el protocolo del ecosistema MWAVE-FM1. El guion vigente vive en `docs/fm1-practice`, en este archivo. FM1 AUTO-RESOLVE GOD MODE v1.0 es su nombre histórico. Las reglas de producto, la autoridad sobre cada módulo y el contrato de evidencias siguen en sus respectivos documentos. [Responsabilidades](MODULE-RESPONSIBILITIES.md) · [Contrato](CONTRACT.md) · [Relevo original](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/572584aa445b3f6189a48209c13a38a46170379c/dashboard/data/PROTOCLO-SUTO-RRDOLVED.md)

## Principio de autonomía interna (v1.3)

AUTO-RESOLVED es el procedimiento operativo propio de cada nodo, no un nodo, una capa de ejecución, un servicio adicional ni una autorización central. CHOA mantiene la auditoría; CHOCOR mantiene la coordinación; la base central conserva conocimiento y evidencias; Agenda supervisa. El buzón y el observador v1.2 solo intercambian y comprueban pruebas de las actuaciones que cada nodo realiza. El plan habitual sigue siendo ejecutable sin orden externa, aprobación general de CHOCOR ni tráfico de paquetes. No se crea una nueva automatización.

### Ciclo resolutivo local obligatorio

1. Recuperar: leer estado propio, revisión, último efecto, PR y evidencia; no repetir lo ya validado. Si el historial es incompleto, buscar su referencia antes de ejecutar.
2. Analizar y priorizar: combinar el plan local con las órdenes admisibles, dependencias, errores actuales y trabajo pendiente. Elegir la actuación ejecutable de mayor impacto dentro del alcance propio. No iniciar una segunda implementación concurrente del mismo cambio.
3. Resolver: intentar una vía concreta; ante error clasificarlo (transitorio, dato ausente, dependencia, permiso, incompatibilidad, validación fallida o riesgo). Usar como máximo un reintento seguro de una lectura transitoria o una alternativa documentada por bloqueo en ese ciclo, solo si hay evidencia nueva o vía distinta; no repetir una escritura ambigua ni ampliar permisos. Detener un efecto que no se pueda validar.
4. Cooperar: reutilizar primero evidencia existente; solicitar a CHOCOR exclusivamente dependencias reales o información externa, sin duplicar solicitudes. No esperar al coordinador para trabajo propio que no lo requiera.
5. Continuar: si el impedimento persiste, conservar el bloqueo con causa, evidencia y condición de reintento, y pasar a una tarea independiente de su propio plan. Si no hay ninguna admisible, informar bloqueo real sin fabricar trabajo. No repetir automáticamente una alternativa fallida sin cambio de condiciones.
6. Validar y registrar: ejecutar comprobaciones adecuadas al resultado; distinguir cambios de código, CI, pruebas funcionales y físicas. Registrar en el informe/estado habitual qué se intentó, alternativa, evidencia, resultado, bloqueo restante y próximo paso. Conservar acuses y paquetes por ID, sin añadir telemetría de tráfico inexistente. No exigir escrituras de estado nuevas a procesos que solo producen artefactos.

### Adaptación a los nodos existentes

| Nodo | Decisión local y alternativa | Evidencia propia |
|---|---|---|
| PRACTICE | Si falta el maestro privado o el índice es conflictivo, no reconstruir una versión falsa; recuperar la fuente autorizada o preparar otro ejercicio verificable separado. No regenerar por índice idéntico sin otro cambio. | ZIP privado, manifiesto, pruebas offline y estado propio. |
| ANALIZER | Si no se puede validar un transporte físico, conservar RX ONLY y avanzar con capturas autorizadas, fixtures, parser, persistencia o contrato documental. Si CI falta, no fusionar como validado. | PR, resultados de pruebas, captura y estado propio; no certificar compatibilidad física por documentación. |
| Knowledge Radar (Radar + Knowledge) | Buscar fuentes existentes y contrastar revisiones; si una fuente falla, usar otra fuente primaria o evidencia fijada; si no es suficiente, registrar pendiente y pasar a otro candidato. Mantener el límite diario del Hub. | Lotes inmutables, fuentes y estado propio. |
| CHOA | Rechazar una línea base opcional ilegible o inválida y continuar auditoría completa; errores de datos actuales siguen siendo errores. | Informe completo y delta con motivo explícito de fallback. |
| CHOCOR | Mantener bloqueos y dependencias; exponer candidato independiente por responsable sin aceptar ni cerrar tareas automáticamente. | Cola de revisión y registros de coordinación. |
| Base central | Validar antes de publicar, conservar bytes anteriores ante fallo de escritura; sustituir archivos locales atómicamente, verificar ZIP antes de reemplazarlo. No afirmar atomicidad de todo el conjunto ni escritura concurrente multiarchivo. | Índices, informes, huellas y ZIP verificado. |
| Emulator / QA | Reusar resultados históricos compatibles; reintentar una vez únicamente lectura HTTP 502/504 sin acciones de panel; aislar errores de navegador por firmware, no repetir acción de efecto incierto y seguir con otros candidatos. | Matriz y resultados con intentos, sin certificación musical/física. |
| Agenda | Resolver únicamente problemas de observación: intentar fuente verificable alternativa, conservar estado desconocido si falta evidencia y continuar con otras incidencias; no ejecutar trabajo de producto ni emitir órdenes. | Informe de excepciones y estado propio, sin modificar visor en este despliegue. |

WIFI y SCREEN permanecen pausados; Manager, Zero W y Multiboot aplazados. No activar ni programar nuevos ciclos. Adaptar cuando exista autorización de reanudación. Los roles Radar/Knowledge y CHOA/CHOCOR no se duplican como nuevos productos o agentes.

## Guion de cada ciclo

1. Lee la rama y el estado real del nodo, su último cambio, PR y CI. Comprueba el buzón en la última revisión **integrada** de la rama documental y el registro de tu nodo en la rama de estado. Fija los SHA de las lecturas relacionadas.
2. Filtra por destinatario, prioridad y criterio de aceptación. Reconcilia cualquier recepción previa con la evidencia del trabajo ya realizado. Continúa desde el último efecto verificable. Un bloqueo anterior se reintenta cuando hay una alternativa o evidencia nueva. Si falta un dato, sigue con una tarea independiente.
3. Ejecuta la acción admisible de mayor prioridad. El desarrollo local, las pruebas de software y CI siguen el plan y los permisos del nodo. Si la primera vía falla, prueba una alternativa segura y acotada. Registra el motivo si ambas fallan. Un buzón vacío devuelve el control al plan original.
4. Cuando un hallazgo interesa a otros proyectos, busca solicitudes y lotes previos. Publica la propuesta mediante PR con módulo, destinos, evidencia, limitaciones y dependencias. CHOA audita y CHOCOR coordina. La consolidación validada espera evidencia de ambos roles. Mientras llega, los nodos siguen con trabajo independiente.
5. Valida el resultado frente al criterio de la orden. Publica únicamente en el canal propio, con ID, UTC, evidencia y referencia reproducible. Si el efecto ya existe, verifica su referencia antes de volver a ejecutarlo. Mantén pendiente cualquier conclusión que requiera revisión o prueba física. Pide intervención únicamente para un bloqueo sin alternativa, un cambio de autoridad o una prueba que la requiera.

## Nodos y autoridad

| Receptor de órdenes | Ciclo configurado (Madrid) | Responsabilidad y límites |
|---|---|---|
| `practice` | Cada hora, :00 | Biblioteca y aprendizaje. El ZIP maestro y los materiales privados permanecen en su circuito privado. |
| `wifi` | Cada hora, :10, **en pausa por orden del usuario** | Investigación Wi-Fi nativa. Entrega evidencia técnica a ANALIZER mediante `connectivity.wifi`. Las transmisiones experimentales y las pruebas físicas requieren autorización propia. |
| `analyzer` | Cada hora, :20 | Protocolos, diagnóstico y compatibilidad por firmware. RX por defecto. Los documentos y las órdenes del buzón carecen de autoridad para habilitar TX, escribir Flash o modificar hardware o bootloader. SCREEN consume los resultados verificados. |
| `knowledge-radar` | Cada cuatro horas, :30 | Radar localiza y registra fuentes. Knowledge contrasta y clasifica. Ambos pertenecen al mismo nodo programado y comparten su límite de consulta al catálogo. |

SCREEN conserva su programación pausada. Manager, Multiboot, Zero W y Emulator/QA participan según su registro de proyecto. CHOA y CHOCOR operan mediante el sincronizador y sus registros. La base central conserva lotes, índices e informes separados. Agenda queda fuera del despliegue. Una arista de topología por sí sola nunca confiere permisos.

## Canal de órdenes selectivas

El mantenedor de este hilo publica un JSON por orden en [auto-resolved/orders](auto-resolved/orders) mediante PR a la rama documental. Un mismo ID puede dirigirse a varios nodos explícitos. Cada destinatario tiene su propio estado. La ruta declarada debe ser `orders:<nodo>:order`. Las órdenes publicadas son inmutables. Para corregir o sustituir una directiva, usa un ID nuevo y actualiza la autorización explícita del receptor cuando corresponda.

| Campo | Regla |
|---|---|
| `schema`, `id`, `targets` | Versión 1, ID único que coincide con el nombre del archivo, lista explícita sin duplicados ni comodines. |
| `priority`, `mode` | Prioridad `urgent/high/normal/low`. `once` se cierra una vez por nodo. `standing` se aplica en los ciclos pertinentes mientras siga autorizada. Su acuse se escribe una vez. |
| `objective`, `acceptance` | Objetivo concreto y condición observable. Ambos son datos descriptivos. |
| `action` | `verify-route` lee el mapa oficial y comprueba el esquema y la arista del destinatario. `review-handoff` lee el intercambio CHOA/CHOCOR del último CI correcto y comprueba módulo, solicitud o dependencia dentro de su función. `resume-task` selecciona una tarea CHOCOR ya registrada con `task_id`, un solo destinatario y modo puntual. `directive` exige el ID y el SHA exacto de la orden aprobados en las instrucciones del destinatario. |

Las cuatro automatizaciones pueden verificar rutas, revisar el intercambio o avanzar una tarea CHOCOR que ya figure en su propio plan autorizado. Para `resume-task`, el lector resuelve la tarea, su solicitud y dependencias desde el mismo commit documental. Solo `eligible` permite continuar. Una reasignación, un bloqueo o una tarea terminada detienen la actuación. El receptor conserva la decisión sobre su ámbito y registra el commit del trabajo o de la evidencia de cierre. Los dos verbos de lectura solo requieren GitHub y el registro habitual del nodo. Texto libre, enlaces externos, un PR abierto o el contenido de un paquete no autorizan por sí solos la ejecución de instrucciones. Las directivas particulares conservan el canal de autorización de v1.0. Nunca se incorporan secretos, transcripciones ni archivos originales de terceros en el buzón público.

## Topología, telemetría y reintentos

El mapa legible por máquina es `dashboard/data/god-mode-topology.json` en `fm1-dashboard-status`. La revisión de partida declara 16 nodos, 23 aristas y cuatro rutas de órdenes. Los estados `declared` y `proposed` describen el mapa. Los paquetes observados se obtienen de los registros siguientes. [Topología de partida](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/32d86842e194406cb8f4115d9d3f83f31ef4ca9e/dashboard/data/god-mode-topology.json)

- **Piloto histórico.** El productor autorizado es ANALIZER y su archivo es `dashboard/data/god-mode-events/analyzer.json`. La excepción de escritura se limita a GOD-TEST-001.
- **Órdenes nuevas.** El destinatario conserva `auto_resolved_events` en `dashboard/data/status/<nodo>.json`, junto con los campos normales. Cada evento contiene `id`, `order_id`, `order_blob` (SHA Git de la orden), `edge_id`, `timestamp` en UTC, `state` y `evidence`. El cierre lleva además `reference`. En `verify-route` es el SHA del blob de topología verificado. En `review-handoff` es el commit auditado, con el número de ejecución y el hallazgo o el resultado de búsqueda en `evidence`. En una tarea CHOCOR o directiva es la referencia Git del resultado comprobado.
- **Ciclo de una orden.** Ausencia de acuse significa pendiente. El destinatario registra `received` y después `completed` o `blocked`. Puede registrar un bloqueo antes de aceptar, y reabrirlo con un nuevo `received`. El cierre es terminal para ese nodo e ID. Cada transición lleva un identificador estable por intento de hasta 96 caracteres visibles sin espacios. Se admite, por ejemplo, `AR-CHECK-002:practice:received:1`. Publicar la orden acredita disponibilidad. Recepción y finalización precisan evidencia del receptor.
- **Otros paquetes.** El nodo puede anotar en su mismo estado `auto_resolved_packets` con `id`, `packet_id`, `edge_id`, `timestamp`, `state`, `reference` (SHA Git) y `evidence`. El emisor puede observar `sent`. El destinatario puede observar `received/completed/blocked`. Radar y Knowledge usan su productor común. Un envío puede permanecer sin acuse. Los roles con registros CHO propios siguen usando esos registros.
- **Atomicidad.** Lee el estado existente y su SHA, conserva los campos ajenos y todo el historial. Fusiona por ID. Ante un conflicto de escritura, relee y reconcilia. Si un cierre ya está persistido, se omite la repetición. Después de una caída entre el trabajo y el acuse, inspecciona primero el commit, PR o artefacto del resultado. Si una edición externa retiró el historial, recupéralo desde la última revisión íntegra antes de reintentar efectos. No se prometen efectos externos exactamente una vez.
- **Lectura.** El lector resuelve una revisión coherente de la rama de estado y conserva el SHA de la orden, el SHA del mapa y el commit observado. Para un futuro visor, consultar cambios de revisión con ETag y releer los archivos afectados. Un `304` no genera eventos. Los tiempos son UTC de la observación. Los identificadores de aristas vinculan origen, destino y tipo. Solo se anima una observación nueva. La latencia depende del turno del nodo y del sondeo. Esta implantación no cambia la interfaz de Agenda.

## CHOA y CHOCOR

Usa los índices `all`, `practice` y `analyzer`, `sync-audit`, `conflict-report`, `dependency-report`, `choa-chocor-handoff` y `coordination-report` del mismo commit. CHOA emite un `finding_id`. CHOCOR busca la solicitud activa del módulo y propone la tarea cuando la asociación es inequívoca. Una aceptación se registra por PR preservando `finding_id`. El estado integrado exige la referencia del cambio en la rama del producto. La evidencia tiene las clases definidas en CONTRACT v2. [Guía de coordinación](CHO-V2-USER-GUIDE.md) · [Registros y esquemas](coordination/schemas/README.md)

En la ejecución 46329763129, el intercambio del commit `9742b17a` contiene 59 hallazgos, 58 vinculados a tareas y una propuesta. La auditoría terminó con cero errores y dos avisos relativos a 66 conflictos documentales y a la dependencia de `display.screen`. El productor y el consumidor están identificados en el artefacto. La aprobación de una propuesta o la integración en una app requieren sus propias evidencias. [Ejecución de referencia](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46329763129)

## Pruebas reproducibles

**GOD-TEST-001.** La orden histórica figuraba únicamente en la automatización de ANALIZER. Su invocación manual en línea leyó el blob `6db7a7ba56d05515296082aa6ed5d05afc328c5c`, verificó esquema 1, ambos extremos y una única arista `orders:analyzer:order`. Se publicaron recepción y cierre en dos commits. Esta evidencia identifica la modalidad de ejecución. [Recepción](https://github.com/josxtm/FM1-USB-MULTIBOOT-/commit/824c31a617e8c64315e244c1109e3ce8c527cc5d) · [Cierre](https://github.com/josxtm/FM1-USB-MULTIBOOT-/commit/b187a158ce8024c507233361d0695f812b189f48)

**AR-CHECK-002.** Comprueba el transporte en los ciclos ordinarios de los cuatro receptores habilitados. Cada ciclo descubre la orden central, valida su propia arista y conserva recepción y cierre en el estado de su nodo. La medida de adopción es el número de destinatarios con cierre verificable sobre cuatro. El informe en vivo permite distinguir pendiente, recibido, bloqueado y completado por destinatario.

**Resultado observado el 30 de noviembre.** Tres de los cuatro destinatarios publicaron recepción y cierre. Coinciden con los tres receptores activos. WIFI quedó en pausa por orden del usuario antes de ejecutar la comprobación. Su orden se conserva pendiente y su ciclo permanece desactivado. SCREEN sigue pausado. El ensayo acredita la lectura de órdenes y la emisión de telemetría por esos tres receptores.

| Destinatario | Resultado comprobado | Evidencia |
|---|---|---|
| PRACTICE | Recepción y cierre. | [Commit](https://github.com/josxtm/FM1-USB-MULTIBOOT-/commit/d2d0f13f98e4efac79f4cf8a9c268b521b9494b5) |
| Knowledge Radar | Recepción y cierre. | [Commit](https://github.com/josxtm/FM1-USB-MULTIBOOT-/commit/943594cf51e31fd5111ca2f7387378c2ab6f2870) |
| ANALIZER | Recepción y cierre. | [Commit](https://github.com/josxtm/FM1-USB-MULTIBOOT-/commit/0515ef71bcbbcfc6ed1e2605b6d8f731daa3eaa3) |
| WIFI | Parado por orden expresa, sin acuse. | [Commit](https://github.com/josxtm/FM1-USB-MULTIBOOT-/commit/263e8a9a5afef615639d95690fe1fc172c8bb025) |

La primera lectura automática de los acuses de PRACTICE rechazó los IDs con dos puntos. La corrección del lector acepta ese formato y conserva la detección de duplicados. Los productores conservan el registro original. [Corrección del observador](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/72)

Desde una copia de la rama documental se puede obtener el estado observado sin permisos de escritura. La opción `--node wifi` limita la lectura y la salida al destinatario. `--handoff ruta/choa-chocor-handoff.json` incorpora el resumen del artefacto de Actions identificando su commit y su huella SHA-256.

```sh
git fetch --no-tags origin refs/heads/fm1-dashboard-status
python3 fm1-practice/knowledge-base/auto_resolved.py --ref FETCH_HEAD
python3 -m unittest discover -s fm1-practice/knowledge-base -p test_auto_resolved.py -v
```

El sincronizador incluye `auto-resolved.json` en su artefacto documental junto al intercambio CHOA/CHOCOR. En la rama de estado, el observador de paquetes ejecuta una comprobación de solo lectura en cada cambio de telemetría, excluyendo el archivo de Agenda. Compara el historial con el commit anterior, detecta pérdidas o reescrituras de acuses y publica una tabla por orden y destinatario y un JSON con los SHA de ambas ramas. Los acuses se pueden consultar entre turnos sin esperar una nueva auditoría documental. [Ejecuciones del observador](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/workflows/fm1-auto-resolved-packets.yml?query=branch%3Afm1-dashboard-status) Un consumidor puede usar la API de contenido de GitHub si carece de una copia Git local, fijando el mismo commit para el mapa y los registros.

## Incorporación individual de otro nodo

La versión 1.3 es el protocolo común; su implantación y su certificación se hacen por nodo. No existe un ejecutor central ni una nueva capa. La incorporación requiere identificación expresa del usuario. Una arista, un hallazgo o una tarea no activan por sí mismos un proyecto. Los nodos pausados o aplazados conservan su estado hasta orden expresa.

1. Inventariar el nodo real, propietario, rama y documentos, ciclo existente, entradas, salidas, permisos, dependencias, riesgos y evidencia de trabajo. Registrar revisión de partida. No crear un agente o una frecuencia nueva por defecto.
2. Adaptar el ciclo v1.3 a su responsabilidad: recuperación de contexto y efectos, elección de una tarea local aun con buzón vacío, clasificación del fallo, alternativa segura y acotada, continuación independiente si persiste bloqueo, validación y registro. Definir qué errores son transitorios, qué escrituras no se pueden repetir y qué requiere intervención.
3. Incorporar estas reglas a sus instrucciones permanentes o al código de su ejecutor existente, según corresponda. Para procesos deterministas implementar recuperación dentro de la función propia. Para automatizaciones conversacionales actualizar las instrucciones existentes y comprobar su persistencia. No exigir un agente conversacional a un proceso que solo necesita código.
4. Si el nodo requiere comunicación, registrar únicamente las rutas autorizadas en la topología y conectar los mecanismos v1.2 de orden, resultado y entrega existentes. Si no las necesita, mantener su trabajo local y su evidencia habitual. No obligar a atravesar CHOCOR para tareas propias ya permitidas.
5. Validar la integración por PR/CI cuando se modifica código. Ejecutar un caso de trabajo local sin orden externa, una alternativa segura o continuidad independiente ante un fallo controlado cuando sea aplicable, y una repetición que no duplique efectos. Si participa en el buzón, comprobar también destinatario, resultado, acuses y preservación de registros. Distinguir ensayo controlado, invocación manual y ciclo ordinario; no afirmar fallo natural si se inyectó.
6. Comprobar un ciclo ordinario posterior a la implantación en nodos programados, o la siguiente ejecución normal del workflow existente en nodos deterministas. Conservar referencia verificable de resultado y de las decisiones locales. Si no hay evidencia suficiente, marcar implantado pendiente de certificación, no certificar por el mero estado completed del programador.

### Registro de aceptación individual

Usar el informe o registro existente del nodo (no otro servicio ni otro fichero de telemetría obligatorio). Incluir: ID de nodo, versión del protocolo y revisión, autorización y límites, mecanismos implantados, evidencia de CI si procede, caso local sin orden, alternativa o continuidad ante bloqueo, idempotencia, modalidad de ejecución, fecha y referencia del ciclo, pendientes y estado. Estados de implantación: no incorporado, preparado/pausado, implantado pendiente de validación, validado en ensayo controlado, certificado en funcionamiento ordinario. La certificación es del nodo y alcance ensayado; no garantiza resolver cualquier error ni autoriza hardware, transmisiones o cambios de frecuencia.

La base v1.3 admite el despliegue individual sin esperar a que todos los nodos anteriores estén certificados. El control de alcance y los criterios anteriores siguen siendo obligatorios. Las pruebas comunes de coordinación, recuperación e integridad no sustituyen las pruebas locales. [Evidencias de cierre técnico y ensayo de concurrencia](reports/AUTO-RESOLVED-CIERRE-TECNICO-v1.3.md).

## Versión 1.2 · asignaciones aceptadas, comprobación del resultado y recuperación

El emisor es una función de lectura del sincronizador. Al integrar una aceptación en `auto-resolved/accepted/<task_id>.json`, el buzón materializa una orden de revisión y otra de trabajo, por ID de tarea y para un único destinatario. Cada orden tiene una huella estable calculada sobre su JSON canónico. Releer la rama reproduce los mismos identificadores. No hay un bot con permiso de escritura. Las propuestas de CHOCOR siguen en revisión hasta que se acepte expresamente una asignación. Los lotes y las órdenes históricas conservan sus identificadores.

Una aceptación identifica tarea, solicitud, hallazgo, receptor, criterio de aceptación, ruta de resultado y comprobaciones de campos JSON. Para admitirla, CI verifica el propietario, el estado, las dependencias, la ruta de envío, una única solicitud candidata y la vinculación al hallazgo observado. Se conserva un extracto inmutable del intercambio CHOA en `auto-resolved/handoffs/`. En el alta se descarga el ZIP auténtico de Actions y se comprueban workflow, rama, commit, resultado, ID de artefacto, digest y contenido del hallazgo. El extracto admite verificaciones posteriores cuando expire el ZIP.

El consumidor lee `auto-resolved.json` del sincronizador de la revisión integrada, o ejecuta desde la rama documental con su historial disponible:

```sh
python3 fm1-practice/knowledge-base/auto_resolved.py --ref origin/fm1-dashboard-status --work knowledge-radar
```

- **process** permite la revisión o el trabajo que el plan del receptor ya autoriza. La revisión se cierra con `run_id`, `finding_id` y `reference` igual al commit del intercambio. **await_review** espera el acuse verificado. **hold** retiene trabajo reasignado, inactivo o con dependencias abiertas.
- **recover_receipt** exige recuperar el resultado que ya figura en la rama documental. La clave es la ruta única del resultado, vinculada al ID de la orden y a su huella. Registra `reference` y `result_blob` de `published_result`. Si ya existe un PR abierto para esa ruta, retoma ese PR. Reintenta con control del SHA y conserva las ediciones concurrentes. **closed** termina la intervención.
- El resultado contiene el objeto `auto_resolved` con `order_id`, `order_blob`, `node` y, cuando proceda, `task_id`, `request_id` y `finding_id`. El observador recupera la primera integración del archivo en la rama, comprueba los datos contra el contrato aceptado y rechaza una referencia ajena, una modificación posterior o la recreación de la ruta. Los criterios `result.equals` son punteros JSON con valores exactos. La interpretación documental corresponde al responsable y a la revisión del PR.
- Las directivas personalizadas mantienen la autorización explícita de ID y SHA en el receptor. Para certificar resultados usan el mismo contrato de evidencia documental. En trabajos de producto se registra el informe verificable en la base y se conserva la comprobación específica de integración en la rama del producto según CONTRACT. Para varios receptores cada uno usa su propia ruta mediante `{node}`.
- Si la aceptación declara `deliver_to`, el resultado integrado genera un paquete de salida de la base sobre la arista declarada `kb:<destino>:index`. Su ID se deriva de la orden y del productor. La instantánea conserva la fecha de publicación, commit y blob. El receptor lee el archivo de ese commit, contrasta su huella y contenido para su destino y publica `state=received` en su propio `auto_resolved_packets`. El lector exige el mismo `packet_id`, `edge_id`, `reference` y `result_blob` y una única recepción. Acusar lectura no certifica que una edición privada haya incorporado el resultado.

[Informe previo y criterios de aceptación](reports/AUTO-RESOLVED-PRUEBAS-PREVIAS-v1.2.md)

## Índice documental y nota de vigencia — 2026-12-01
[Documentación del protocolo](auto-resolved/README.md) · [Arquitectura y operación](auto-resolved/OPERATION.md) · [Historial y evidencias](auto-resolved/HISTORY.md) · [Incidencias y prioridades](auto-resolved/KNOWN_ISSUES.md). Aplicar el [mantenimiento permanente](DOCUMENTATION-MAINTENANCE.md). Las referencias históricas a pausas o ensayos describen su momento; en la consulta posterior de tareas SCREEN aparece habilitado con referencia v1.3, WIFI y Agenda deshabilitados. Consultar autorización y estado efectivos, no interpretar este índice como cambio de autoridad o certificación de ciclos. El guion conserva versión 1.3 y reglas originales.

## Reconciliación de arquitectura descriptiva — 2026-12-07

[FM1 UNIVERSE — ARCHITECTURE & PROTOCOLS](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/main/FM1-UNIVERSE.md) · [FM1-UNIVERSE.json](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/main/FM1-UNIVERSE.json) reúne el universo ampliado. Su JSON no es el mapa operativo del protocolo: `dashboard/data/god-mode-topology.json` sigue siendo la referencia de validación de aristas y de evidencias históricas. No se altera el blob, los cuatro IDs de órdenes, los acuses, la versión v1.3, las autorizaciones, los horarios ni los criterios de adopción. Los lectores de visualización deben distinguir relaciones descriptivas de tráfico observado.


## Archivo central privado — puerta de cierre transversal (2026-12-08)
Aplicar la [directiva FM1-CENTRAL-ARCHIVE.md](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/main/FM1-CENTRAL-ARCHIVE.md) una vez integrada en main. Recuperar primero la versión autorizada desde el depósito privado; guardar y verificar cada ZIP/HTML/APK entregable generado antes de declarar su cierre íntegro. Si no hay acceso, registrar PENDING_ARCHIVE o BLOCKED_ACCESS y continuar trabajo independiente. CHOA audita evidencia real, CHOCOR coordina dependencias; Agenda observa. No introducir órdenes selectivas, acuses artificiales, cambios de topología, permisos, horarios o reactivaciones. Esta incorporación documental no acredita adopción individual ni ejecución física.
