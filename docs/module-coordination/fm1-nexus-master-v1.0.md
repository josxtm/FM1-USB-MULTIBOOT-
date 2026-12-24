# FM1 NEXUS v1.0 — GUION MAESTRO DE INTEGRACIÓN TRANSVERSAL MWAVE-FM1

**ID:** NEXUS-MASTER-001 · **Versión del guion:** 1.0 · **Fecha UTC:** 2026-12-24  
**Clasificación:** capa de interoperabilidad y validación del universo MWAVE-FM1.  
**Mandato:** Javier solicita el guion maestro. **Estado:** propuesta para revisión y aprobación por Dirección; no es autorización para ejecutar las fases.  
**Implementación actual:** 0.5.0-dev, candidata local; v1.0 es objetivo, no una release ya publicada.

## 1. Finalidad y resultado esperado

Construir una infraestructura común de consulta, validación y diagnóstico para todos los componentes **aplicables, activos y autorizados**. Cada componente mantiene su autoridad, contrato, motor, programación y datos. NEXUS adapta capacidades ya existentes para que los agentes y consumidores puedan utilizarlas de manera coherente, con versiones, evidencia y límites explícitos. No sustituye a CHOA, CHOCOR, Agenda, STORAGE, EMULATOR LAB, MUSIC ANALIZER o sus implementaciones.

La integración total significa cubrir el alcance aprobado: conectores donde aporten valor, enlaces/referencias donde no exista interfaz propia, observadores de solo lectura y exclusiones explícitas. No significa crear 37 conectores, activar los proyectos pausados o dar acceso universal. El inventario estructurado sigue siendo fuente de autoridad descriptiva; no confundirlo con rutas de ejecución.

Resultados de v1.0 propuestos:
- Núcleo CLI versionado y estable, catálogo de capacidades verificadas, un contrato de salida común, adaptadores por versión y revisión, documentación reproducible.
- Compatibilidad demostrada por cada interfaz admitida; evidencia de errores y limitaciones, no una cifra global artificial.
- Consumidores de QA y coordinación consultan evidencias existentes sin reimplantar sus funciones.
- Reversión sencilla al adaptador anterior, desactivación por capacidad, trazabilidad hasta el código y preservación de datos originales.
- Ningún comando genérico de shell, instalación de herramientas remotas, selección de backend por coincidencias, emisión MIDI, lanzamiento de firmware, escritura de flash, administración de permisos o publicación autónoma. Este plan no habilita acciones nuevas.

## 2. Baseline verificable y trabajo recuperado

- Clasificación en [main #281](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/281), merge `17da98a781b9f57246976edb2a40577aa56ce31e`; [ficha oficial](fm1-nexus.md), CI Project Registry [51488153930](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/51488153930) SUCCESS. [Registro Dirección](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/264#issuecomment-8017079177).
- [PR #280](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/280) rama feat/fm1-nexus-pilot-djav, SHA aa64dab45684cce551faae6b3b7c0994bccbfd7e, base #233 ec7ea14f3c18e4c8ec4b75cd1da2f06454b3bbee. [Informe final](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/aa64dab45684cce551faae6b3b7c0994bccbfd7e/fm1-nexus/INFORME-FINAL.md). 47/47 archivos cotejados, 95/95 pruebas normal y 95/95 -O (misma batería). GO_PILOTO_LOCAL / NO-GO_PRODUCCIÓN.
- N1–N5-R0 son trabajo **previo conservado**: planificación de perfiles/recibos WASM, historial, QA de guías, diagnóstico temporal, catálogo. No repetir estas baterías salvo regresión de una candidata nueva según fase. Los 95 tests no son 95 integraciones de producto.
- [Custodia](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/264#issuecomment-8016930554), ZIP/PDF Dropbox con relectura y SHA-256; Biblioteca privada fuera de ruta canónica. Conciliación canónica pendiente.
- Inventario [UNIVERSE 1.8.0](../../FM1-UNIVERSE.json) y [PROJECTS](../../PROJECTS.json), blobs d72c3a46886098a4e37eabdfd6abc38ab0f491a0 y 05f987cd9db21faf59e1b28f3a8cde727f0c1789. 37 nodos, 26 proyectos y 87 aristas descriptivas, cero transport_verified en ese mapa. Esto no invalida otros ensayos acreditados ni autoriza nuevas rutas.
- No se ha recibido en los registros consultados aceptación independiente de #280 ni una interfaz E05 viva admitida. No se modifica la rama de otro agente.

## 3. Arquitectura funcional y responsabilidades

~~~text
DIRECCIÓN: acepta alcance/revisión                CHOA: auditoría de evidencia
         |                                        CHOCOR: dependencias y coordinación
         +------------ contratos y registros existentes --------------------+
                              |
                agentes / consumidores autorizados
                              |
              NEXUS: interfaz local + esquema común
                 | catálogo | control QA | diagnóstico |
                 + adaptadores fijos y revisados por capacidad +
                    |                       |                   |
            contratos de producto      STORAGE autorizado   E05 consulta oficial
                    |                       |                   |
                 fuente original / versión / evidencia / límites
                              |
                  Agenda / Dashboard observan estados
~~~

El diagrama es conceptual; **no** constituye rutas operativas, nuevos agentes ni permisos. Las consultas futuras de servicios reales deben usar exclusivamente interfaces del responsable, con identidad autenticada y alcance autorizado. No se crea un bus alternativo ni se toma la identidad de otro agente.

| Función | Responsable | Límite |
|---|---|---|
| Dirección/propietarios | Aceptar/rechazar cada revisión y alcance, resolver conflictos | No se presume aceptación por CI ni publicación. |
| DOTJAV | Guion, diseño/adaptadores propios, pruebas y evidencia NEXUS | No se audita a sí mismo como independiente, no modifica módulos ajenos. |
| CODEXJAV / CODEXJOS / responsables de producto | Adaptador en su ámbito, cuando el encargo y la rama se confirmen | No reasignar desarrollo ni inferir disponibilidad. |
| CHOA | Contrastar evidencias, consistencia, conflictos y límites; auditoría independiente | No ejecutar código ni aceptar fases en nombre de Dirección. |
| CHOCOR | Solicitudes/dependencias existentes, que cada responsable registre ACK/entrega reales | No crear destinos CHO o asignar si hay ambigüedad. |
| Agenda / Dashboard / visores | Observación de resultados fechados y procedencia | Desconocido si falta evidencia; no controlar ni programar NEXUS. |
| STORAGE / Base central | Custodia y recuperación conforme a contrato | No exponer rutas privadas, no duplicar almacenamientos. |

Los nombres identifican las funciones existentes, no nuevas asignaciones activas. La confirmación de responsable, ventana de trabajo y rama es una puerta por fase.

## 4. Contrato común propuesto (se congela en V1-01)

Mantener compatibilidad con los esquemas actuales de NEXUS y los contratos nativos: no cambiar ni recanonicalizar bytes firmados o sensibles al lexema. Un envoltorio normalizado versionado se añade sin sustituir el resultado original, y el adaptador documenta las diferencias. Cualquier pérdida de precisión, unidad, reloj, identidad, orden, permisos o cuarentena bloquea la admisión. Campos desconocidos quedan nulos/desconocidos.

| Campo lógico propuesto | Regla |
|---|---|
| schema, nexus_version, adapter_id/version | Versión exacta; esquema mayor desconocido se rechaza; compatibilidad revisada. |
| module_id, capability_id, backend_revision | Identidades del registro vigente; capacidad fija y versión; no selección automática ni fallback. |
| classification, scope, source_refs, input_sha256 | Solo referencias autorizadas, origen y ámbito fijados; no datos ni URI privados en salida pública. |
| result, disposition, limitations | Resultado nativo conservado o referencia; estado de consulta, prueba y aceptación separados. |
| observed_at_utc, freshness, run_id/attempt (si procede) | Fecha y fuente comprobadas; desconocido sin evidencia, no reconstruir estados. |
| evidence_refs, receipt_sha256, custody_status | Recibo original, verificación independiente de bytes cuando disponible; hash no es firma. |
| physical_status, production_admission, consumer_ack | Puertas separadas; NOT_EXECUTED/NOT_GRANTED por defecto; ACK del consumidor real. |

Ejemplo **documental**, sin operación ni credencial, de respuesta de una consulta local:

~~~json
{"schema":"fm1.nexus.envelope/v1-draft","scope":"local-read-only","adapter_id":"nexus.catalog","disposition":"INSPECTED","execution":"NOT_EXECUTED","live_status":"UNKNOWN","production_admission":"NOT_GRANTED","consumer_ack":"NOT_RECORDED","limitations":["snapshot descriptivo, no estado vivo"]}
~~~

Estados a distinguir: PROPOSED, BLOCKED, REJECTED, NOT_EXECUTED, INSPECTED, VERIFIED_IN_SCOPE, INDEPENDENT_REVIEW_PENDING, ACCEPTED_IN_SCOPE, DEPRECATED. Un exit 0 o un hash igual no significa aceptación global. Registro CHO existente conserva finding_id, solicitud, referencias y estados del CONTRACT v2; este envoltorio no crea un destino ni sustituye los esquemas de órdenes/solicitudes.

## 5. Fases maestras v1.0 y puertas de aceptación

Cada fase genera **un expediente revisable**: revisión exacta, alcance, entradas autorizadas, cambios, pruebas propias (PASS/FAIL/BLOCKED/NOT_EXECUTED), evidencia y manifiesto SHA-256; resultados previos citados sin duplicar; exclusiones, custodia, decisión GO/NO-GO y rollback. Un bloqueo en una fase permite preparar trabajo independiente, no ejecutar sus dependientes ni abrir autorizaciones. Dirección registra el GO real de cada fase y CHOA contrasta; no usar este guion para emitir órdenes.

### V1-00 — Admisión de la base y congelación
- Recuperar #280 exacta, fuentes y manifiestos; revisión independiente por responsable distinto al productor, análisis de alcance de CI y entorno. Reutilizar 95/95; ejecutar solo regresión diferencial si cambia el candidato.
- Acordar rama canónica de producto NEXUS sin incluir cambios de #233 no aceptados; evitar fusionar código de producto a main. Inventario y matriz documental permanecen independientes.
- **Puerta A00:** revisión independiente publicada, decisión de Dirección con SHA y capacidades admitidas, alcance read-only y pendientes. NO-GO si difieren pines, permisos o fuente.

### V1-01 — Núcleo, contrato y distribución reproducible
- Versionar el envoltorio común y catálogo de capacidades; conservar adaptadores N1–N5 como referencia y probar compatibilidad de las salidas. Separar API de aplicación, diagnóstico y evidencia de aceptación.
- Definir límites de bytes, recursión, recursos, tiempo y cancelación medibles por adaptador; rutas locales autorizadas, rechazo de recursos fuera de ámbito, sin secretos ni stdout privado. No añadir instalador de terceros.
- Paquete local versionado con dependencias fijadas/licencias verificadas, manifiesto, instalación offline, prueba de retirada y rollback. Windows MSI 16 GB/GTX 1060 y Android solo si equipo/ejecutor autorizado y con pruebas específicas; no afirmar paridad por Linux.
- **Puerta A01:** contrato congelado, regresiones previas equivalentes, nuevas pruebas de esquema, versión errónea, falta de fuente, tamaños y semántica; paquete reproducible y rollback probado. No promover por mero empaquetado.

### V1-02 — EMULATOR LAB y servicio E05: consulta oficial
- Reutilizar [#233](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/233) y [#238/E05](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/238) sin replicar dispatcher, cola, transporte ni ledger.
- Responsable E05 ofrece interfaz read-only aprobada; vincular trabajo, run, intento, revisión, perfil, capacidades, recibo y vigencia. Distinguir HOST_WASM/FULL_SYSTEM_WASM/nativo y capacidades efectivamente observadas. N2-R0 histórico no es estado vivo.
- **Puerta A02:** consultas comparadas con fuente oficial; ausencia de recibo, estado obsoleto o identidad inconsistente se conserva bloqueada; ningún job creado ni envío, reintento, ACK o modificación de cola. Sin interfaz aprobada: BLOCKED_E05.
- No hay autorización para nueva ejecución de firmware o emulación por v1.0.

### V1-03 — STORAGE, custodia y procedencia
- Aprovechar el transporte de STORAGE y CENTRAL ARCHIVE v1.4. Consultar solo originales y copias autorizados; conectar metadatos/recibos a capacidades con ID y huella, no duplicar bytes sin necesidad.
- Distinguir existencia, hash de origen, hash de copia recuperada y custodia. Mantener original inmutable, no borrar ni sobrescribir, no almacenar enlaces privados en GitHub. Si Biblioteca canónica inaccesible, registro de bloqueo y réplica autorizada; no confundir VALIDATED_SINGLE con VALIDATED_DUAL.
- **Puerta A03:** contraste de ambas copias o excepción formal, prueba de archivo ausente/alterado/revisión equivocada, ninguna divulgación, sin cambiar permisos. No inventar transporte privado.

### V1-04 — Guías visuales y QA documental
- Reutilizar N3-R0 y [Leyenda gestos #277](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/277), STD-LESSON y SOP LCD. Formato preferido de Javier: un HTML autónomo por guía, dentro de ZIP; conservar nombres cuando se solicite.
- Inspector estático de ZIP, CRC, rutas, anclas, fichas, recursos y estructura, más prueba gráfica autorizada de plantilla y muestra real, sin modificar maestros. Validar tablet horizontal y móvil; navegador offline, controles visibles, peticiones externas, errores y legibilidad; distinguir captura LCD real y conceptual.
- **Puerta A04:** plantilla y muestra autorizada verificadas visualmente, conservación de bytes de recursos originales cuando corresponda, informe por guía. Si navegador sigue ausente, BLOCKED_BROWSER; QA estática no acredita render, música, firmware o dispositivo.

### V1-05 — MUSIC ANALIZER y TRACK STUDIO: intercambio de contratos
- Reutilizar [MA-EXACT-TIME-001](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/d5cf7cb66f4b8f38c4ca704c723fcdf9ff820721/fm1-music-analizer/hybrid/MA-EXACT-TIME-001.md), [#119](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/119) y [TRACK STUDIO #61](https://github.com/josxtm/SEQTIK-ANDROID/pull/61). No falsear el pin histórico del consumidor ni duplicar RP03/RP04/V08.
- N4-R0 diagnóstico escalar, sin admisión. Fijar productor, revisión de esquema, autorización y recibo, geometría, origen, reloj/alineación, identidad y cuarentena. Probar nueva combinación diferencial con datos sintéticos autorizados; comprobar aceptación/rechazo atómicos y preservación de precisión. STEPPA solo aporta referencias autorizadas sin tocar la reserva.
- **Puerta A05:** productor/consumidor y contrato ratificados por responsables, paridad de precisión, casos de frontera, duplicado/conflicto y rollback reproducibles. RP05 real requiere autorización específica, fuente autorizada, custodia y propia aceptación; no se desbloquea por este guion. Mantener confidence:null y BLOCKED_FOR_SELECTION.

### V1-06 — Adaptadores por producto, sin duplicar motores
- Priorizar perfiles documentados y consultas útiles: ANALIZER/SCREEN, LINK, SYNOPTIK, TD-3-MO y L6 EMULATOR LAB, APK BRIDGE, MUSIC THEORY/CHORDS, AUTO PATCH, SEQTIK; ZERO W, CONNECTION LAB y otras referencias solo tras localizar fuentes y autorización del responsable.
- Cada adaptación pequeña en rama propia: ficha de capacidad, versión/pin de fuente, entrada/salida, semántica y prueba diferencial equivalente. No imponer API ni modificar interfaz de usuario sin petición. No aceptar una capacidad inexistente por similitud.
- **Puerta A06 por adaptador:** fuente localizada, responsable y alcance aprobados, interfaz original reutilizada, paridad de resultados, negativos de contrato, reversión, evidencia/custodia y ACK del consumidor. Si no aporta valor, clasificación NOT_APPLICABLE aprobada. Mantener pausados/excluidos.
- Consultas únicamente. Cualquier transmisión, instalación, escritura, firmware, hardware o acción externa requiere otro encargo específico y validación independiente.

### V1-07 — Coordinación, auditoría y observación
- Integrar **referencias de evidencia**, no mecanismos nuevos: CHOA recibe material verificable y audita; CHOCOR usa solicitudes y dependencias CHO existentes; Base de conocimiento recibe solo lotes pertinentes conforme a CONTRACT v2 y destinos ya habilitados. Radar/Knowledge/YouTube conservan una sola ejecución.
- Agenda/Dashboard/AgendaPR consultan proyecciones fechadas (estado UNKNOWN sin evidencia); no crear telemetría ni nueva cadencia. Propuestas/Órdenes/Synchronizer y mantenimiento transversal conservan su naturaleza documental y workflow existentes.
- **Puerta A07:** IDs y destinos existentes intactos, pruebas de referencias rotas, duplicados, conflictos y estados obsoletos; observadores no ejecutan; no publicar ACK ajeno ni simular evento.

### V1-08 — Integración, regresiones y limitaciones de entorno
- Montar banco local de contratos admitidos con fixtures sintéticos/propios y originales autorizados; comprobar interacción sin ejecutar música, firmware o hardware. Revisar límites de recursos, aislamiento del workspace, autenticación e identidad de consulta, no mezclar estados de módulos, errores y recuperaciones, integridad de fuente y compatibilidad por versión.
- El host Linux actual solo acredita piloto; MSI Windows/Node/Python y Android se validan por separado, sin nuevas instalaciones, permisos ni infraestructura no autorizada. Matriz de plataforma con PASS/FAIL/BLOCKED/NOT_EXECUTED; no convertir una prueba virtual en física.
- **Puerta A08:** reejecución integrada de capacidades admitidas, equivalencia de productor/consumidor, fallos sin consecuencias fuera de alcance, evidencia íntegra y revisión independiente. Las conexiones denegadas/desconocidas se mantienen fuera del candidato efectivo.

### V1-09 — RC1, aceptación v1.0 y mantenimiento
- Generar candidata versionada (no afirmar release antes de Dirección), documento de instalación/uso, matriz final de capacidades y limitaciones, manifiesto, licencias, evidencia de custodia, reversión y registro de decisión. No fusionar, publicar release ni activar por una prueba verde.
- **Puerta A09:** cierre A00–A08 de las capacidades incluidas, aceptación independiente y decisión explícita de Dirección para alcance concreto, pines y entorno; custodia según CENTRAL ARCHIVE. Los pendientes/excluidos deben quedar declarados, sin contabilizar como integrados.
- Tras aprobación, cada módulo aplica mantenimiento en sus ciclos existentes: verificar cambio de versión, reevaluar solo si es necesario, mantener estado UNKNOWN/BLOCKED al romperse un pin. No crear automatizaciones, no modificar AUTO-RESOLVED, horarios ni permisos.

## 6. Matriz de cobertura del universo

[JSON de planificación](fm1-nexus-master-matrix-v1.0.json) conserva las 37 identidades y 26 proyectos de la instantánea, con alcance propuesto y criterio por fila, no nuevas aristas. La etiqueta PILOT_RELATED significa que hay evidencia local pertinente, **no** que el módulo haya instalado o integrado NEXUS. PROPOSED, DISCOVERY_ONLY, REFERENTIAL, REFERENCE_ONLY y OBSERVER son modalidades propuestas; PAUSED y EXCLUDED no se activan. Toda integración queda NOT_ADMITTED.

| ID canónico | Fase | Modalidad propuesta | Uso de NEXUS |
|---|---|---|---|
| knowledge-radar | V1-07 | REFERENTIAL | Catálogo de capacidades y referencias de evidencia |
| radar | V1-07 | REFERENTIAL | Subrol de Knowledge Radar: descubrimiento de fuentes, no nueva interfaz |
| knowledge | V1-07 | REFERENTIAL | Subrol de Knowledge Radar: clasificación y evidencia |
| wifi | NONE | PAUSED | Conservar referencias históricas, no iniciar investigación Wi-Fi |
| analyzer | V1-06 | PROPOSED | Consulta de perfiles de compatibilidad y diagnósticos existentes RX ONLY |
| practice | V1-04 | PILOT_RELATED | QA de guías autónomas y Leyenda gestos; no modificar maestro |
| screen | V1-06 | PROPOSED | Consulta de identidad, tipo de LCD y caducidad de capturas registradas |
| manager | NONE | EXCLUDED | Exclusión expresa del mantenimiento; conservar referencia histórica |
| multiboot | NONE | PAUSED | Conservar material histórico; no reactivar, instalar ni actualizar firmware |
| zero | V1-06 | DISCOVERY_ONLY | Consultar alcance de transporte/diagnóstico existente si responsable admite |
| emulator-qa | V1-02 | PILOT_RELATED | Lectura de capacidades, trabajos y recibos del servicio oficial; sin envío |
| choa | V1-07 | REFERENTIAL | Consumo de resultados y evidencias estructurados para auditoría |
| chocor | V1-07 | REFERENTIAL | Consulta de dependencias y bloqueos en registros CHO existentes |
| kb | V1-07 | REFERENTIAL | Consulta de referencias, versiones, conflictos e índices existentes |
| proposals | V1-07 | REFERENCE_ONLY | Registro existente, no adaptador ejecutor |
| orders | V1-07 | REFERENCE_ONLY | Buzón existente, no adaptador ejecutor |
| link | V1-06 | PROPOSED | Lectura de perfiles MIDI, canales y diagnóstico autorizado |
| music-analyzer | V1-05 | PILOT_RELATED | Diagnóstico de precisión y compatibilidad del contrato de exportación |
| agenda | V1-07 | OBSERVER | Consulta y presentación de estados fechados, referencias y límites |
| dashboard | V1-07 | OBSERVER | Proyección de resultados sanitizados existentes |
| agendapr | V1-07 | OBSERVER | Vistas de PR y estados documentados, si propietario admite |
| visorpr | NONE | PAUSED | Visor histórico, mantener sin reactivación |
| synchronizer | V1-07 | REFERENCE_ONLY | Reutilizar resultados de CI de índices y auditorías |
| cross-cutting | V1-07 | REFERENCE_ONLY | Mantenimiento documental autorizado con referencias NEXUS |
| steppa | V1-05 | DISCOVERY_ONLY | Contratos de procedencia, evaluación y referencias del corpus autorizado |
| connection-lab | V1-06 | DISCOVERY_ONLY | Validación de metadatos de conexión y documentación, si se localizan fuentes |
| td3-practice | V1-04 | DISCOVERY_ONLY | QA estática de guía al localizar versión autorizada |
| youtube-radar | V1-07 | REFERENTIAL | Subrol de Radar, consulta de índices y procedencia |
| music-theory | V1-06 | PROPOSED | Consulta de catálogo y contrato teórico ya versionado |
| firmware-lab | V1-04 | REFERENTIAL | QA documental de guías, compatibilidad registrada por versión |
| chords | V1-06 | PROPOSED | Validación de estructura/versión de contratos y evidencias de visualización |
| td3-mo-emulator | V1-06 | PROPOSED | Consulta del perfil y evidencias RC1 headless existentes |
| zoom-l6-emulator | V1-06 | PROPOSED | Consulta de perfil y evidencia del laboratorio headless |
| apk-bridge | V1-06 | PROPOSED | Reutilizar contrato de planificación y compatibilidad de APK |
| storage | V1-03 | PILOT_RELATED | Metadatos y lectura autorizada de manifestaciones y recibos de custodia |
| synoptik | V1-06 | PROPOSED | Consulta de evidencia RC, identidad y frescura de paneles |
| auto-patch | V1-06 | PROPOSED | Consulta de catálogo de firmware y evidencias existentes |

Referencias adicionales ya documentadas, **no nuevos nodos** ni alta de repositorios/destinos:

| Referencia | Fase | Evidencia | Alcance |
|---|---|---|---|
| SEQTIK-ANDROID | V1-06 | [Fuente](https://github.com/josxtm/SEQTIK-ANDROID/issues/5) | Consulta de contratos, diagnóstico MIDI sin emisión, QA; SYNC #5. |
| TRACK-STUDIO | V1-05 | [Fuente](https://github.com/josxtm/SEQTIK-ANDROID/pull/61) | Contrato temporal y admisión diferencial; RP05 no autorizada. |
| STUDIO-LAB | V1-04 | [Fuente](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/277) | QA de guías; aprobación visual y fuentes separadas. |
| EMULATOR-EXECUTION-SERVICE | V1-02 | [Fuente](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/238) | Consulta oficial de estado/recibo, no trabajo nuevo ni transportes paralelos. |
| USB-STORAGE | V1-06 | [Fuente](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/263) | Consulta de resultados/manifestos y perfiles admitidos; sin habilitar F05 ni escritura. |
| TRIMUI-OZMA | V1-04 | [Fuente](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/279) | Referencia de equipo y QA de material; no presumir emulador ni instalación. |
| ARTIST-LAB | V1-05 | [Fuente](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/222) | Consulta de métricas y perfiles autorizados; no recuperar canciones externas, publicar originales ni afirmar mediciones sin señales. |
| FIRMWARE-INTELLIGENCE | V1-06 | [Fuente](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/230) | Consulta de inventario, pines y evidencia de adquisición; no adquirir/ejecutar nuevos firmwares por este guion. |
| OPTIMIZATION-LAB | V1-08 | [Fuente](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/261) | Contraste de evidencia de aislamiento, límites y acceso autorizado; UNIVERSAL_ACCESS_PENDING no equivale a permiso. |

Otras líneas de investigación o nuevos equipos se incorporan a la matriz únicamente cuando haya fuente localizada, relevancia y decisión del responsable; no ampliar por inferencia. Las relaciones de este guion no alteran FM1-UNIVERSE.json, PROJECTS.json ni las registradas en CHO.

## 7. Control de avance, pruebas y seguridad

Contabilizar por **capacidad**, no por número de archivos ni de mensajes. Registrar: módulo/ID, responsable confirmado, fase, revisión origen/destino, pruebas exigidas y ejecutadas, estado, bloqueos, prueba de reversión, evidencia/custodia, dictamen independiente, decisión Dirección y ACK del consumidor. El registro del guion es descriptivo y se mantiene por el responsable en ejecuciones autorizadas.

- Cobertura documental de este guion: 37/37 nodos considerados, 26/26 IDs de proyecto cubiertos; nueve referencias externas separadas. Integraciones productivas aceptadas por este guion: **0**. No inferir porcentaje técnico de esa cobertura.
- Una capacidad está aceptada solo si tiene alcance y revisión congelados, tests pertinentes aprobados, evidencia verificable, revisión independiente y aceptación/destino autorizados. Diferenciar PASS en QA, integración, producción y prueba física.
- Probar entrada errónea/ausente, pin cambiado, versión desconocida, duplicado, fuente inaccesible, límites, interrupción, caducidad y aislamiento; no realizar pruebas ofensivas ni sobre sistemas externos ajenos. Respetar limites efectivos del host. No rebajar controles para conseguir PASS.
- No repetir pruebas históricas si la evidencia exacta es equivalente y la revisión no cambia. Justificar regresiones por delta. Un fallo detiene la promoción de la capacidad; conserva último candidato válido y registra la corrección por el responsable.
- Ramas independientes, PR trazable, sin modificar código ajeno ni main de producto, sin fusiones por el guion. No crear automatizaciones, ampliar permisos, instalar CLI-Hub, contratar servicios, reactivar Manager/Multiboot/VisorPR/WIFI, usar datos reales sin admisión, publicar material privado ni ejecutar hardware.
- Si no existe trabajo admisible, registrar bloqueo/no-op en el ciclo existente; no generar informes repetidos. Usar coordinación DIR-SYNC #264 y SEQTIK SYNC #5 cuando corresponda; no presuponer comunicación directa ni ACK.

**Criterio global de v1.0:** todas las capacidades dentro del alcance v1 aprobado cumplen A00–A09 aplicables; los nodos de referencia/observación verifican sus propios límites; las exclusiones, pausas, descubrimientos sin fuente y bloqueos tienen disposición explícita de Dirección. Si la aceptación se limita a un subconjunto, denominarlo RC1/alcance parcial, no integración total. La cobertura de todo el universo no implica que todos sus productos estén desplegados ni que las pruebas físicas se hayan realizado.

## 8. Primera decisión solicitada a Dirección

Aprobar o corregir el guion y autorizar explícitamente V1-00. El siguiente encargo concreto es la revisión independiente de la candidata #280 y elección de la ruta canónica de NEXUS. Después, V1-01 y las puertas que correspondan; V1-02/03/04/05 pueden preparar documentación independiente dentro de sus ámbitos, pero ninguna implantación comienza sin las autorizaciones pertinentes. No se solicita nuevo agente ni nueva programación.

## 9. Fuentes y revisiones

- [AGENTS.md](../../AGENTS.md), [FM1 DOCUMENTATION STANDARD](../../FM1-DOCUMENTATION-STANDARD.md), [CENTRAL ARCHIVE v1.4](../../FM1-CENTRAL-ARCHIVE.md).
- [CONTRACT v2](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/docs/fm1-practice/fm1-practice/knowledge-base/CONTRACT.md), blob 27ae7cdbf149012f984ac478e19a57eaa004699e; [MODULE-RESPONSIBILITIES](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/docs/fm1-practice/fm1-practice/knowledge-base/MODULE-RESPONSIBILITIES.md), blob c557f5c8e8924c56bede8e244c5c9b824a875e51; [CHO v2](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/docs/fm1-practice/fm1-practice/knowledge-base/CHO-V2-USER-GUIDE.md), blob 308803313d84a228c5e65ae5904f4b1a96d63033; [AUTO-RESOLVED v1.3](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/docs/fm1-practice/fm1-practice/knowledge-base/AUTO-RESOLVED.md), blob 682949d77fe13c1cf3b068f82c6d67f30eaf2159.
- Fuentes técnicas exactas y pruebas previas: [informe #280](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/aa64dab45684cce551faae6b3b7c0994bccbfd7e/fm1-nexus/INFORME-FINAL.md), [DIR-SYNC #264](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/264), [SEQTIK SYNC #5](https://github.com/josxtm/SEQTIK-ANDROID/issues/5).

**Historial:** 24/12/2026, guion v1.0 solicitado por Javier; borrador de planificación integral, no fase ejecutada ni aprobación simulada.
