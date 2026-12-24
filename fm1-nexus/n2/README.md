# FM1 NEXUS — N2-R0 / consulta histórica E05–E06

2026-12-24 UTC · DOTJAV · candidata 0.2.0-dev independiente dentro de #280.
N1 permanece intacta. Dirección no ha emitido aún aceptación de #280; esta extensión
no activa servicio, no registra destino CHO y no habilita ejecución. Se consulta
solo evidencia pública ya existente, no estados actuales ni colas privadas.

## Novedad y fuentes

- [N1 / PR #280](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/280), corte 0ba6601c2653dd6b3c023f5aa5f1110361210d34.
- [E05 / PR #238](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/238), corte 7c4341d24bcd352a47817a4388d4bf32b0e926cb. Se aprovechan los dos JSON publicados por el productor, sin copiarlos a esta rama.
- [E06 resultados](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/7c4341d24bcd352a47817a4388d4bf32b0e926cb/fm1-practice/knowledge-base/emulator/headless/evidence/EMU-SVC-E06/public-request-results.json), Git blob 62ffdba87a8516eb1bb213b3954bf473189a9eda, SHA256 589c187d2d60e9115e4c6cb6e932b999c1ae4df9200dc0777169eafa920d22aa.
- [Matriz histórica F01](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/7c4341d24bcd352a47817a4388d4bf32b0e926cb/fm1-practice/knowledge-base/emulator/headless/evidence/EMU-SVC-F01/hosted-profile-matrix.json), Git blob d5d3d87a76a612002e383c2c91981a03df25481b, SHA256 eb5c0651b045457cb8b7e7912394de984dbdde050bd554edb019e09afabf67ca.
- [Registro de coordinación](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/264#issuecomment-8015828394); no nueva respuesta NEXUS encontrada al inicio de N2.
- Arquitectura main 4723660deea399a58a010f844fc499abb5aceaad, FM1 UNIVERSE 1.8.0, AGENTS.md, PROJECTS.json, DOCUMENTATION STANDARD e INTAKE. NEXUS es una iniciativa transversal candidata, no nuevo agente.

## Resultados propios

N2 recuperó los dos JSON exactos y cotejó sus Git blobs (2/2). Los dos trabajos E06
[SCREEN](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/49195246526/job/151339545958)
y [FWI](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/49195392914/job/151340031516)
constan completed/success en el proveedor. En ambos logs originales se recuperó
exactamente un registro FM1_PUBLIC_REQUEST_RESULT, coincidente campo a campo con
el JSON histórico (2/2). Los trabajos de la matriz F01 (49196428131 y 49194580718)
también constan success; no se han reprocesado sus capturas ni sus recibos. La
matriz muestra **4/9 perfiles históricos**, no 4/9 activos hoy. Pocket conserva
panel.input NOT_EXERCISED, no se confunde audio.tap con USB Audio.

14/14 nuevas pruebas en Python 3.12.16 Linux normal y 14/14 -O (misma batería).
Dos consultas reales reproducen los campos de los JSON; modificaciones, tipo
equivocado, rutas, enlaces, FIFO, tamaño, comando no admitido y falta de entrada
se rechazan o bloquean. Entrada intacta. No se repiten ni cuentan como propias
pruebas de motor, firmware ni antiguos ensayos E05/E06. Resultados agregados en
evidence/provider-checks.json; logs y manifiesto en este directorio.

## Uso reproducible

Desde el checkout de #280, depositar los dos JSON originales (bytes completos,
sin reformatear) en un directorio autorizado. No usar checkout dinámico, credenciales
ni descargas desde la CLI. El módulo N1 permanece necesario como utilidad local.

~~~sh
python -B fm1-nexus/n2/nexus_history.py --workspace /ruta/autorizada requests public-request-results.json
python -B fm1-nexus/n2/nexus_history.py --workspace /ruta/autorizada profiles hosted-profile-matrix.json
NEXUS_E05_FIXTURES=/ruta/autorizada python -B -m unittest discover -s fm1-nexus/n2 -p 'test_history.py' -v
NEXUS_E05_FIXTURES=/ruta/autorizada python -B -O -m unittest discover -s fm1-nexus/n2 -p 'test_history.py' -v
~~~

El esquema independiente fm1.nexus.history/v1 devuelve HISTORICAL_SNAPSHOT_MATCHED
(0), REJECTED (2) o BLOCKED (3). No se emplea RECEIPT_VERIFIED: un resumen
histórico no es recibo ni validación criptográfica de captura. Las capacidades
y estados son **reportados**, todos los resultados conservan NOT_EXECUTED para
nueva ejecución, físico y relectura de recibos; estado vivo UNKNOWN, admisión
NOT_GRANTED. Validación contra pines exactos, sin evaluar código del productor.
Rutas fijas por entrada, límite 64 KiB, sin egress, shell, motor, archivo privado,
escritura, ni instalación. Se conserva el modelo local de confianza de N1;
no se certifica aislamiento multiusuario.

## Puertas de integración

GO histórico local, NO-GO servicio vivo, envío, reintento, modificación de colas,
privados, automatización, publicación de binarios, ejecución de motores o merge.
El reductor y reconciliador E05 son autoridad de estados, no se duplican.
El acceso futuro a un estado en vivo requiere una interfaz read-only del responsable
de E05, identidad autenticada, vinculación del trabajo a revisión/attempt/recibo
y reloj, reconciliación de estados ambiguos y lectura sin efectos de cadena.
La relectura real requiere originales de recibo y artefactos autorizados, pins
independientes y custodia. No usar el antiguo trigger E06 como conector productivo.

## Guion maestro propuesto (no autorización de fases)

| Fase | Entrega | Criterio de aceptación |
|---|---|---|
| N1 | CLI local + contrato #233 | baseline fijada, 26 pruebas por modo, revisión independiente pendiente |
| N2-R0 | Evidencia histórica E05/E06 | 2/2 registros originales cotejados, 14 pruebas por modo |
| N2-R1 | Consulta viva de estado, capacidad y recibo | equipo E05 proporciona API read-only y prueba autorizada, identidad y frescura acreditadas; sin submit |
| N3 | QA de guías visuales | inspección ZIP/HTML único, Leyenda gestos y recursos, prueba offline/render solo en entorno aprobado; no cambiar maestros |
| N4 | Validación de contratos MUSIC ANALIZER / TRACK STUDIO | versiones fijadas, precisión temporal, cuarentena, pruebas sintéticas; sin datos reales ni inferencia por defecto |
| N5 | Catálogo de módulos admitidos | fichas de capacidades con versión, procedencia, ámbito, propietario y prueba; sin plugins remotos ni nuevas rutas CHO |

DOTJAV mantiene adaptador, documentación y pruebas. Los responsables de cada
producto mantienen el backend. CHOA revisa evidencias, CHOCOR dependencias y
Dirección acepta las fases; no se crean agentes ni permisos. Registrar
FM1 UNIVERSE por propuesta documental solo tras decisión, sin modificar main
ni ramas ajenas. Aplicar CENTRAL ARCHIVE v1.4 y DOCUMENTATION STANDARD 1.0.
