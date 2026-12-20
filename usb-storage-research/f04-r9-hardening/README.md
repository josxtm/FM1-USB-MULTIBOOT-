# USB-STORAGE-CJAV-007 · F04-R9

Candidato para auditoría diferencial sintética. Base R8 `5707713a7ebcdacd1b6c8ee308e318042e2a5437`, vía la continuación `9370e1a3ebc0fbbcc1c61ea8a427bea556c0fa38`. El transporte Python se importa directamente desde R8 sin editarlo. La directiva y los criterios están en [GO #263](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/263#issuecomment-7854933937), [AUD-008](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/263#issuecomment-7854911215) y [SYNC-012](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/263#issuecomment-7883266426).

## Contrato de ejecución

- Perfil requerido `f04-r9-synthetic-fat32-rw-v2`, exclusivo de la base sintética AUD-005 A fijada por SHA-256. El API carece de resolución de perfiles F03. `create=True` requiere un directorio privado nuevo y vacío. La base entra como bytes inmutables y las escrituras se limitan al estado derivado.
- Un directorio aprovisionado por medio para todos los consumidores. `flock(LOCK_EX|LOCK_NB)` sobre su inode cubre desde antes de recuperación hasta desconexión. Apertura y reemplazo de estado relativos al descriptor. Requiere que el supervisor preserve el directorio, su ubicación y todos los accesos por este contrato. Otro actor con el mismo UID que ignore el protocolo o aprovisione otro directorio está fuera del perímetro ensayado.
- `begin(tx, generación, sha_vista, sha_plan)` fija identidad y presupuesto antes de aceptar WRITE(10). El CSW confirma únicamente staging. El supervisor publica solo tras reconstruir una vista inmutable y obtener una aprobación FAT32 explícita con SHA igual al autorizado, además del SHA del plan. No admite callbacks de validación.
- El validador específico comprueba geometría, dos boot sectors, dos FAT, firmas y contadores FSInfo, raíz con dos WAV, cadenas sin bucles, cruces ni clústeres huérfanos y cabeceras PCM coherentes. Es un perfil restringido de superfloppy y no cubre FAT32 general.
- Una confirmación incorpora datos, identidad de transacción, generación, SHA de vista y prefijo encadenado en el mismo documento. `fsync` temporal, `replace` y `fsync` directorio preceden el recibo `COMMITTED`. Ante error de escritura o pérdida del acuse, reabrir bajo bloqueo y consultar `receipt(tx)` antes de decidir un nuevo intento. Los cortes de proceso no prueban protección contra apagón. Sin ancla externa, un snapshot completo antiguo válido es indistinguible. Con `expected_checkpoint=(generación, prefijo)` de un recibo conservado fuera del directorio se rechaza la regresión respecto de ese prefijo.
- Tope de 32 sectores distintos, 512 operaciones de transporte, 24.576 bytes de entrada y 10 s cooperativos por sesión. Cuenta reescrituras y fragmentos. Estado y temporal de 1 MiB cada uno con máximo 64 transacciones confirmadas y rechazo previo si supera el tamaño serializado. Sin compactación automática. El perímetro QA aplica además RLIMIT_AS 256 MiB, RLIMIT_FSIZE 1 MiB por fichero, RLIMIT_CPU 80 s y timeout externo de 90 s con 2 s de gracia. El tiempo cooperativo no interrumpe una llamada fsync bloqueada. El lanzamiento aislado acota la batería y sus procesos en el grupo de ejecución ensayado.

## Reproducción y resultados

Linux POSIX, Python 3.12 y herramientas `prlimit` y `timeout` de sistema.

```bash
sha256sum -c SHA256SUMS
python3 -B run_qa.py normal
python3 -B run_qa.py optimized
(cd ../f04-r8 && sha256sum -c SHA256SUMS && python3 -B -m unittest discover -v)
(cd ../f04-r8 && python3 -B -O -m unittest discover -v)
```

[Normal](evidence/normal.log) y [optimizado](evidence/optimized.log) registran métodos individuales, tiempos y RSS pico. [R8 normal](evidence/r8-normal.log) y [R8 optimizado](evidence/r8-optimized.log) acreditan la regresión con la misma batería de 42 métodos. [Entorno](evidence/environment.txt). Las primeras dos ejecuciones de desarrollo quedan en [initial.log](evidence/initial.log) y [second-attempt.log](evidence/second-attempt.log). La primera expuso presión de espacio virtual con 192 MiB y solapamiento de límites de operaciones y bytes. La segunda expuso una referencia errónea a la variable de tamaño de fragmento en el propio test de reset. Se corrigieron y se lanzaron los dos modos finales.

Los 14 WRITE(10) de AUD-008 pasan por CBW/OUT/CSW de R8. SHA de A `830a69797ca8929187e444267821e115ba38144e046a0a70321789c7759ce707`, SHA de C `a7cc87449cb00b64efb33513e7ac643978d0c18d2b7b27ac99b18e27b803a495`. El lector de DOTJAV se conserva sin cambios para leer C tras commit. El generador sintético independiente procede de `c96bea32f9e225693fd4c703952815c780169782`. Los vectores y lector proceden de `e46f78ace14a4c7123be35bfe07dd9605f01edb2`.

El agotamiento de fichero se probó con el límite real RLIMIT_FSIZE a 4096 B en un proceso nuevo. El temporal alcanzó exactamente la cuota y el kernel devolvió EFBIG durante escritura. Reapertura eliminó el pendiente y conservó A sin recibo. El host denegó el montaje de un tmpfs privado para probar ENOSPC. ENOSPC del volumen y EDQUOT de filesystem quedan NOT_EXECUTED. Tampoco se acredita resistencia a apagón, a otro UID fuera del contrato de aprovisionamiento o a rollback combinado sin checkpoint. La rama nativa aislada se comunica en #263.

Estado de entrega: candidato reproducible para DOTJAV. Sin aceptación para promoción o integración central.
