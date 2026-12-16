# OPT-CJ-ACCESS-005 · Registro de ejecuciones y acceso privado bajo demanda

**16 de diciembre de 2026 UTC · CODEXJOS · MWAVE-FM1 · propuesta para OPTIMIZATION LAB y Dirección EMULATOR LAB**

**Decisión técnica** — El parche de unicidad está listo para revisión. La prueba local de admisión, aislamiento, bloqueo seguro y relectura histórica es reproducible. Se mantiene `LAB_VALIDATED / UNIVERSAL_ACCESS_PENDING`. Hay **cero arranques nuevos**, cero admisiones de módulos y cero autorizaciones concedidas. El piloto aceptado se conserva.

[Encargo RC1 en #238](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/238#issuecomment-7770293469) · [rama de partida de #238](https://github.com/josxtm/FM1-USB-MULTIBOOT-/commit/7c4341d24bcd352a47817a4388d4bf32b0e926cb) · [dispatcher #233](https://github.com/josxtm/FM1-USB-MULTIBOOT-/commit/ec7ea14f3c18e4c8ec4b75cd1da2f06454b3bbee) · [servicio #258](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/258) · [directiva de archivo v1.4](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/1d9084e5faa34d4d0a4d25d2ca6ae6a0c69ffca2/FM1-CENTRAL-ARCHIVE.md).

## 1. Qué fallaba y qué se protege

Al repetir un trabajo fallido, `retry` borraba `j.claim`. La comprobación de unicidad consultaba solo los campos aún presentes. Otro trabajo, o el siguiente intento del mismo, podía recuperar ese identificador. [El reductor](execution_ledger.mjs) conserva cada reserva aceptada en un `Set` durante la reproducción completa, como hace con `runIds`. El intento activo puede limpiarse. El conjunto se reconstruye desde el historial en cada lectura. El formato y las transiciones públicas siguen iguales.

Se recuperó RC1 por el canal privado de José. SHA-256 `258c2a8f5ddc7a16c2abf0300d91d9e54e76ebb264b2142e58a92db55ea54cf6`, CRC correcto y 21/21 entradas cotejadas. El parche coincide byte por byte con su candidato, blob `fc64d56ebd54a416b15975f4b3ebefe49343dc14`. [Las pruebas](evidence/OPT-CJ-ACCESS-005/checks.txt) reproducen tres fallos en cinco casos sobre el blob `4f3797dc88d49bcff5409a4f968702958e594c96`. El candidato pasa los cinco, incluso tras dos reintentos.

[La comparación con R01](evidence/OPT-CJ-ACCESS-005/history.json) conserva las nueve proyecciones en los prefijos de longitud 0 a 8 del registro real. Los dos trabajos, ejecuciones históricas 49201308337 y 49201542642, permanecen `verified`. Faltan los eventos de archivo y acuse. El respaldo de esta entrega es independiente.

- [Escritura condicional](execution_ledger_cas.mjs) comprueba hasta 4 MiB y 10 000 eventos, antes y después del añadido. Exige JSONL compacto según `JSON.stringify`, UTF-8 y LF final. Rechaza datos truncados, campos duplicados, líneas vacías y cambios del prefijo al releer tras un conflicto. Detenerse ante registros incompatibles y revisarlos sin reescribirlos. El adaptador debe entregar UTF-8 válido y condicionar el cambio a la versión realmente leída.
- Solo un conflicto explícito permite releer y validar de nuevo, con tres intentos por defecto. Un resultado desconocido requiere conciliación. `ALREADY_RECORDED` indica que el evento ya existe. No concede turno de ejecución. Una reserva sin ejecución vinculada permanece inmovilizada. Se exige confirmación terminal auténtica del proveedor y una aprobación independiente para cada reintento, hasta el tercer intento.
- [Auditor Git](audit_execution_ledger.mjs) verifica el commit y el SHA-256 de un punto de control confiable y recorre hasta 128 commits posteriores. Cada uno debe tener un padre y añadir una línea válida al único archivo regular esperado. Rechaza también cambios intermedios revertidos, fusiones y sustituciones. Un cambio de despacho o de política exige revisión separada. El operador necesita conservar fuera del alcance del escritor la última punta aceptada y su huella. Volver a una punta antigua válida podría pasar una comprobación contra una base anterior. La auditoría local comprueba el historial presentado, sin autenticar al escritor ni impedir una reescritura en origen.

### Resultado de concurrencia y recuperación

| Prueba | Resultado observado | Alcance |
|---|---|---|
| Git local con barrera, seis procesos de escritura | Una confirmación y cinco conflictos. Con la misma reserva se deduplican cinco peticiones. Con identificadores distintos se rechazan cinco. | Objetos Git reales, refs desechables, cero despachos. |
| Dos solicitudes distintas y pérdida de respuesta | Ambas solicitudes se conservan. Tras perder la respuesta de otra escritura ya realizada, reabrir encuentra un solo evento y la reserva se mantiene bloqueada. | Fallo de transporte inyectado. Cancelación y proveedor simulados. |
| GitHub, dos avances condicionales desde la misma punta | B confirmó el avance. A devolvió `UNKNOWN`. La lectura independiente por API y Git encontró un único añadido, B. La reproducción rechaza añadir A después. | Dos llamadas solapadas en el cliente, una identidad. Sin evidencia de código HTTP de conflicto ni de simultaneidad interna del proveedor. |
| SQLite E01, cuatro procesos | Solo el ganador sale abruptamente tras reservar. Reapertura, paso del plazo y finalización atrasada conservan la exclusión. Tras confirmar su parada se permite un segundo intento con nueva autorización y token. `integrity_check` devuelve `ok`. | Base temporal y procesos Linux reales. Sin motor. |

El [registro del experimento en GitHub](evidence/OPT-CJ-ACCESS-005/ref-observations.json) incluye ambos SHA, tiempos, padre esperado y respuesta. Los dos commits hermanos proponían exclusivamente un añadido a [una muestra inerte](evidence/OPT-CJ-ACCESS-005/git-ref-fixture.jsonl) de esta rama. Se usó `force=false`, sin reintentar A. La etiqueta de esquema y la solicitud ficticia carecen de identidad operativa. La punta medida corresponde al momento de la prueba, antes de añadir este informe. [Comparación exacta del único añadido](https://github.com/josxtm/FM1-USB-MULTIBOOT-/compare/9027c18037d913aada1d31323acf96d376799a54...5f85cacb48b3fca520f4f3332920880022fe56a9).

### Por qué sigue pendiente el canal remoto

1. El [workflow de R01](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/7f566ded6a043ef87ecf5f1ffc7f8527a557831d/.github/workflows/fm1-r01-live-ledger.yml#L46-L47) fija el comprobador `7b1a70d9dfe1c184d49bb7b0798f93a6079f1f02`. [Ese comprobador](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/dc11c051134f7943b308cee69ffb62ac46aab780/fm1-practice/knowledge-base/emulator/headless/probe_r01_live_ledger.py#L222-L230) sigue leyendo el reductor antiguo de `5748e6bba89e7198ef2867bfaa8f8f9f1c098414`, admite solo el primer intento y lee hasta 1 MiB. Integrar únicamente la biblioteca dejaría intacto el camino activo. Antes de usarlo, revisar la cadena completa de pines y armonizar el límite con el lector más estricto.
2. [Observación de GitHub](evidence/OPT-CJ-ACCESS-005/protection.json) en R01, E06, #238 y #258. Las cuatro ramas indicaban `protected=false` y cero reglas efectivas visibles. La lista visible de reglas del repositorio con herencia estaba vacía. La consulta administrativa de protección de las tres primeras dio HTTP 403. No se acredita control de escritores, excepciones administrativas, borrado ni sustitución del historial.
3. [E06](EMU-SVC-E06-PUBLIC-REQUEST.md) acredita una vía acotada para operador y LCD sintético público sin eventos. La identidad del operador y las etiquetas `screen` o `fwi-001` no autentican a otros módulos. Ningún audio, entrada privada o solicitud de los tres consumidores se dirige a ese canal.

## 2. Operación puntual con el servicio central

[`work_once`](execution_once.py) es una función síncrona de operador para una cola nativa privada ya admitida. Consume como máximo una petición FIFO y devuelve el control. Reutiliza [E03](execution_admission.py), [E01](execution_queue.py), [E02](execution_worker.py), [E05](EMU-SVC-E05.md) y el sandbox original. No instala servidor, agente, programador, credenciales ni almacén. La interfaz de comprobación [check_access_once.py](check_access_once.py) solo permite un ensayo con objetos vacíos o una relectura privada.

1. Preparar en un host ya aprobado un proceso de confianza sin privilegios, Python aislado, código y ancestros inmutables, reloj fiable, límites agregados para memoria, disco y procesos, supervisor y limpieza de descendientes. Verificar el manifiesto E05 y sus 16 miembros **antes** de importar. Colocar primero el directorio verificado y después el del adaptador revisado en la ruta de importación. Mantener el adaptador y el verificador fuera de esos 16 miembros. Proteger por separado la cola persistente, entradas por SHA-256 de solo lectura y salidas privadas nuevas. Ninguna ruta procede del consumidor.
2. E03 autentica al cliente local por `SO_PEERCRED` sobre AF_UNIX. Requiere un UID no privilegiado exclusivo por consumidor y una aprobación vigente por `(consumer, request_id, attempt)` ligada al SHA-256 del sobre canónico con solicitud exacta, revisión y caducidad. TTL máximo de 3600 segundos. Exigir transporte con límites, denegar UID compartido o reenviado y proteger el historial de autorizaciones. Un comentario o el propio JSON no establece esa identidad.
3. En el proceso privado, invocar `work_once(queue, lab, objects, runs, lookup=lookup, host_ready=host_ready, audit=audit)`. El operador aporta las tres dependencias de confianza. `lookup` devuelve la aprobación actual y el registro E03 `AUTHORIZATION_MATCHED` de esa clave, o `None` ante ausencia o revocación. Verificar también alcance de reintento y retorno. `host_ready` debe confirmar de forma efectiva supervisión, cuotas, raíces y política. `audit` persiste el evento o lanza excepción. El ensayo solo simula la política en un directorio vacío.
4. Se vuelve a verificar la aprobación después de la reserva y después de la prueba de aislamiento y auditoría. El planificador se ejecuta en Bubblewrap sin binarios de entrada. E02 comprueba los objetos por hash y modo, usa una raíz nueva, despacha y exige una segunda lectura del recibo antes de `verified`. `run_ref` es una referencia privada derivada del token para conciliar la salida. Mantener ambos fuera de publicaciones y de la proyección E03. Un resultado `blocked` exige revisar la causa. Ante excepción o incertidumbre, mantener `running`, conciliar auditoría, cola, proceso y recibo y confirmar la parada de todos los descendientes antes de `interrupt`. Nunca liberar por reloj.
5. Devolver por `Admission.status` solo al titular. Verificar por separado autorización de exportación, manifiesto, copia privada, relectura y acuse inequívoco de ese consumidor. El estado de la cola por sí solo resulta insuficiente para acreditar entrega. El registro Git público y la cola privada tienen ámbitos separados. No replicar los trabajos privados en R01.

[Resultado local](evidence/OPT-CJ-ACCESS-005/preflight.json) con un UID de ensayo y autorización efímera. Tres envíos del mismo sobre, reapertura de SQLite, una fila y una comprobación. Se observó otra red, solo `lo`, cero rutas principales, sin ruta exterior ni dispositivos USB/audio y montajes de solo lectura. El almacén de prueba vacío produjo `blocked`, ninguna carpeta de ejecución y ninguna repetición al invocar de nuevo. [Otro proceso releyó un recibo histórico](evidence/OPT-CJ-ACCESS-005/readback.json) con captura montada en solo lectura y los dos hashes externos. Se rechazó el hash de recibo alterado. La prueba de proceso satisfactorio E02 usa una simulación. El host de la sesión carece de certificación permanente.

## 3. Admisión independiente de consumidores

Los [nueve planes](evidence/OPT-CJ-ACCESS-005/preflight.json) devolvieron `PLANNED_NOT_EXECUTED` con el contrato v1. Las notas de prueba son C4, canal 1, activación y liberación a 2000 y 2400 ms. Los tres dictámenes son recomendaciones técnicas para Dirección. Cada titular necesita identidad, autorización revocable por petición y capacidad, cuota, originales exactos, destino privado propio y acuse independiente.

| Solicitud | Evidencia y alcance exacto | Decisión de ejecución |
|---|---|---|
| [APK BRIDGE · FAB-ACCESS-001](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/238#issuecomment-7717728096) | 1 plan igual a FAB-04 de [#254](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/254), `native-felucca-184`, 2800 ms, LCD PPM, USB MIDI virtual y PCM16 IN. | **NO-GO** pendiente de identidad propia y admisión expresa de las tres capacidades. Si falta alguna, bloquear el perfil completo. |
| [USB AUDIO LAB · UAL-DJ-001 / B02](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/223#issuecomment-7718829669) | 4 alternativas públicas con hashes coincidentes, 2800 ms, reposo y notas por USB en Felucca PCM16 y `native-pcm24-v15` PCM24. Comparar los JSON originales si reaparecen. El motor PCM24 requiere su propio ejecutable fijado. | **NO-GO operativo**. Se conserva el encargo de José de retomar el lote. Faltan ejecutor privado habilitado, prueba de transporte en ese host, admisión y retorno privado UAL con PCM/WAV y manifiestos. |
| [ARTIST LAB · AL-ACCESS-001 / Q15](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/238#issuecomment-7774931475) | 4 propuestas reconstruidas de la descripción para etapa 1, 6840 ms. Felucca PCM16 con USB activo en ambos controles. `native-v15` usa MIDI interno y tap DAC s16le con USB desactivado en ambos. Validar estos hashes con el titular. | **NO-GO** pendiente de admisión y retorno privado específicos. Etapa 2 bloqueada hasta verificar 4/4 y autorizarla expresamente. Q14 y BB-001 quedan fuera. |

## 4. Reproducción sin escrituras remotas

Desde este directorio en un checkout completo con los objetos de R01 y los dos commits de la muestra. Linux x86_64, Git 2.56.1, Node 24.22.3, Python 3.12.14 y Bubblewrap 0.12.0. Usar usuario sin privilegios, sin dispositivos y con namespaces autorizados. Si faltan objetos, consultar la rama histórica en lectura antes de auditar. Si falla el aislamiento, detenerse sin opciones alternativas de ejecución.

```sh
set -eu
export PYTHONDONTWRITEBYTECODE=1
ev=evidence/OPT-CJ-ACCESS-005
sha256sum -c "$ev/SHA256SUMS"
node test_execution_ledger.mjs
node test_execution_ledger_reconcile.mjs
node test_cleanup_aggregate.mjs
node --test test_execution_ledger_history.mjs test_execution_ledger_cas.mjs test_execution_ledger_git.mjs
node check_access_history.mjs | cmp - "$ev/history.json"
node audit_execution_ledger.mjs 7f566ded6a043ef87ecf5f1ffc7f8527a557831d
for mode in '' '-O'; do
  python3 $mode -B -m unittest -q test_execution_once test_execution_admission test_execution_queue test_execution_worker test_execution_worker_process test_e05_verify_install
  python3 $mode -I -B check_access_once.py | cmp - "$ev/preflight.json"
done
```

El diagnóstico de regresión se reproduce en un temporal, copiando `test_execution_ledger_history.mjs` y extrayendo `git show 7c4341d24bcd352a47817a4388d4bf32b0e926cb:./execution_ledger.mjs` como `execution_ledger.mjs` en ese mismo temporal. Allí `node --test test_execution_ledger_history.mjs` debe fallar en los tres primeros casos. La prueba de GitHub se comprueba por historial, sin lanzar otra carrera. Se pueden repetir las consultas GET de ramas, `rules/branches/{rama}` y `rulesets?includes_parents=true` con acceso existente.

Solo el custodio de una captura nativa preexistente puede ejecutar la relectura opcional con `python3 -I -B check_access_once.py --verify-only "$CAPTURE" --request-sha256 "$REQUEST_SHA" --receipt-sha256 "$RECEIPT_SHA"`. Usar la ruta privada absoluta, hash canónico de petición y hash de bytes del recibo procedentes de una fuente independiente. Los originales quedan fuera del repositorio.

[Registro de pruebas](evidence/OPT-CJ-ACCESS-005/checks.txt) — 5 casos de historia, 9 de Git local, 7 de escritura condicional, regresiones previas de 17, 12 y 11 comprobaciones, y 47 pruebas Python por modo. Los dos modos repiten los mismos casos. [Huellas](evidence/OPT-CJ-ACCESS-005/SHA256SUMS) relativas a este directorio.

## 5. Integración propuesta y criterio de salida

1. Revisar por separado en #238 el parche mínimo y las restricciones de formato, el auditor y el adaptador. Mantener E05 y el dispatcher sin cambios. Revisar y fijar explícitamente la revisión del adaptador y sus dependencias antes de admitir cualquier uso. La reversión del candidato consiste en mantener el despacho detenido y conservar intacto el registro.
2. Dirección debe acreditar protección de ramas y workflows, control de excepciones, revisión independiente, punto de control externo y un único escritor autorizado. Revisar el pin del comprobador R01, sus validaciones y la política de primer intento en una intervención autorizada aparte. No abrir E06 a estos consumidores.
3. Probar en host privado aprobado dos identidades independientes con peticiones nuevas autorizadas, rechazo cruzado, concurrencia, reinicio, revocación y conciliación real de fallo, cancelación y respuesta incierta. Exigir prueba de transporte inocua, originales verificados y relectura independiente antes de la devolución privada por consumidor. Una eventual prueba pública necesitará autorización específica para la vía pública existente.
4. Exigir archivo conforme a v1.4 y acuses independientes antes de cambiar el estado global. Registrar la custodia de este paquete en el índice privado y comunicar el estado sanitizado en #238. Esta propuesta deja sin cambios permisos, workflows, producción y planificación. No implica integración, despliegue, aprobación ni recepción por otros módulos.
