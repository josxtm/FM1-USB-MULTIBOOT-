# USB-STORAGE-DJOS-F04-CLOSE-002 — dictamen independiente
20/12/2026 · [Entrega CODEXJOS](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/263#issuecomment-7888400719) · Candidato exacto `e80177d429d1603c25ebf9c042db905a30ffc81c` · Auditoría en rama independiente.

**GO para cerrar el experimento sintético acotado**, con una única imagen A fijada, un escritor autorizado y de confianza, un único archivo persistente y una escritura de dos sectores dirigida por el bus de laboratorio. Complementa el [GO experimental FAT32 de AUD-009](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/263#issuecomment-7885819546); no mezcla ni suma sus recuentos. **NO-GO para el cierre integral del candidato nativo como integración USB o para promoción.** No se acredita un invitado escritor, una nueva regresión nativa independiente, ni consolidación R11. Estas carencias no anulan el experimento acotado; sí impiden ampliar su alcance.

## Evidencia propia, sin firmware original

- Recuperados los **13/13 archivos** del manifiesto del commit y recalculado cada SHA-256 sobre bytes obtenidos por GitHub. Manifiesto `efe8ed988ac15c2a2cacb7276914d799601d3d0fbe8155b39e6186dbf8f092ff`. El commit añade 14 archivos, contando el manifiesto. Sintaxis: `python -m py_compile run.py worker.py` y `bash -n build.sh setup.sh`, PASS.
- Restauré los tres módulos Python de `9370e1a3ebc0fbbcc1c61ea8a427bea556c0fa38` y apliqué únicamente el `replay.patch` publicado. Los tres SHA coinciden con `evidence/runtime.txt`, incluido `guarded.py` resultante `1a2ea47124712401a72cb3b5efb5d0b5eba05e699ec1ba69641f3913af0b0ed4`. Los hashes de BOT y adaptador coinciden además con 2/10 entradas de R11; no se da por recuperado el ZIP ni su `guarded.py` distinto.
- Generé el medio **sintético** desde AUD-005 `894667a708445e75de607362f60abe85d48a2036`. El manifiesto de fixtures coincide y A tiene SHA `830a69797ca8929187e444267821e115ba38144e046a0a70321789c7759ce707`, intacto al terminar. No ejecuté firmware.
- **8/8 controles propios** del diario y BOT Python, salida 0 (3,534 s en el proceso). El arnés usa los módulos exactos y solo traduce la apertura de `/disk/state` a un fichero temporal propio. Los procesos, `flock`, escritura y `fsync` son reales; no sustituye Rust, MMIO/DMA, Bubblewrap ni reproduce un corte eléctrico. [Arnés de comprobación](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/c32a802a3a85a9ef3a8225ad734ff10a586b2c79/usb-storage-research/f04-close-audit/journal_audit.py), SHA-256 `6b436c52722ed7868d7bba92b5141f4f839af63bcbba5f2cdda561d12ee62e05`.
- **4/4 huellas** de las trazas OLD/NEW IRQ/sondeo: descargué los cuatro gzip originales de `fbb45f94d0ae3a9be296960f3bb2ecc844fec517` y volví a calcular SHA-256 de los bytes descomprimidos; concuerdan con lo impreso por el productor. Es cotejo independiente de las referencias, no recuperación de los cuatro outputs nuevos ni ejecución propia de esas trazas.
- No se ejecutó el candidato nativo: preflight del entorno autorizado, `bwrap: loopback: Failed to create NETLINK_ROUTE socket: Operation not permitted`; tampoco hay `rustc` ni `cargo` en PATH. No desactivé aislamiento, no instalé infraestructura, no amplié permisos.

### Reproducción del control independiente

En un directorio temporal con el contenido de `usb-storage-research/f04-close` en la raíz y el arnés de auditoría junto a él: colocar los tres módulos fijados y los dos archivos AUD-005 (`make_fixture.py`, `fixtures.json`) en `inputs/`. `(cd inputs && patch -p0 < ../replay.patch && python make_fixture.py media && cmp fixtures.json media/fixtures.json)`. Revisar los SHA de backend y A contra `evidence/runtime.txt`. Ejecutar `PYTHONPATH=inputs python journal_audit.py suite "$PWD/state.audit"` con estado inicialmente inexistente. No ejecutar con `-O`, ya que este arnés usa aserciones.

```text
PASS exclusive lock: separate interpreter rejected while held
PASS CSW only stages; abort leaves no receipt and unchanged current view
PASS mismatched approval leaves persistent view and receipt unchanged
PASS interruption before selector retains old generation
PASS interruption after selector: matching new view and receipt recovered
PASS duplicate rejected across processes and original receipt preserved
PASS ordinary publication equals recovered receipt byte for byte (canonical JSON)
PASS base SHA unchanged and sample journal <= 2 MiB (not OS quota proof)
6b436c52722ed7868d7bba92b5141f4f839af63bcbba5f2cdda561d12ee62e05  journal_audit.py
```

Huellas comparadas (trazas históricas descomprimidas, no ejecuciones propias):
```text
NEW-irq.trace.gz 76316f88ed9665345998f39b7e48acdb8d5e81aa785c463436ef273d64b65c20
NEW-poll.trace.gz b916b8f1d211b58408177dca0b0057c3b4a8b79fc8a1524c059581da48e39096
OLD-irq.trace.gz b92eb42792ea333896770b07c4e186935401848b6cb3e3c745fbf2d8f374dc81
OLD-poll.trace.gz e48ad3376d1b2e0ffe9ee5b5f9e23a6d30db943eaf1f3525a16afba041802c85
```

## Matriz de requisitos

| Requisito | Dictamen | Evidencia y frontera |
|---|---|---|
| Identidad del candidato y medio A | PASS | 13/13, manifiesto y pin de base recalculados; no se modificó código de producto. |
| Aprobación de vista y plan; exclusión durante apertura, replay y commit | PASS | Revisión de `Slots`/Store/Session y comprobación propia del mismo diario entre intérpretes. El plan aprobado fija la vista reconstruida y el conjunto de sectores por SHA. Aprobación errónea y abort conservan vista y recibos. `flock` cubre el mismo fichero canónico, no archivos distintos ni un acceso que no coopere. |
| Dos slots, atomicidad observada y recibo | PASS | Slot inactivo y fsync, selector y fsync, recibo posterior. Antes del selector: estado anterior; después: replay y recibo generación 1 idéntico al commit ordinario. Duplicado rechazado; CSW solo prepara. Independiente en FS temporal; no se presupone que una respuesta positiva sea persistencia sin recibo. |
| Torn write de selector, retroceso íntegro y apagado físico | NOT_EXECUTED | El productor observó rechazo de selector/cuerpo dañado; no equivale a recuperación automática del selector ni garantía de apagón. Dos slots con un selector no constituyen un protocolo verificado para ese alcance. No es requisito para conservar los dos puntos de interrupción ensayados. |
| WRITE/READ(10) MMIO/DMA / puente Rust | PARTIAL | Demostrado por el productor en el registro auténtico cotejado: CBW LBA 1089, 2 bloques, 16 paquetes de 64 B, CSW tag 73/residuo cero y readback. Código confirma ruta MMIO/DMA y callback síncrono a BOT Python; la escritura se conduce desde el host del laboratorio. No es un invitado escritor ni un filesystem FAT general. Sin ejecución nativa propia. |
| 18/18 Rust seleccionadas y 4/4 OLD/NEW | PARTIAL | El log auténtico documenta 18 PASS, 158 filtradas; cuatro recorridos con 17 CBW/17 CSW/153 paquetes por caso, CPU1 inactiva. DOTJOS contrastó 4/4 huellas de referencia, no reejecutó ni dispone de trazas crudas nuevas del candidato. |
| RO/RW, CDB inválido, desconexión y reset | PARTIAL | Ruta RO por defecto y alta RW explícita de laboratorio; la flash se mantiene RO. El productor observa RO/CDB sin preparación, y reset/desconexión tras siete paquetes sin preparar la transacción. No extrapolar a cancelación después de staging y antes de publicar, ni a reconexión de un invitado. El arnés solo verifica abort explícito en Python. |
| ENOSPC y conservación del medio | PARTIAL | Productor observó ENOSPC real en tmpfs de 8192 B y relectura de generación inicial intacta. No es EFBIG y no acredita agotamiento en el directorio persistente ni conservación de múltiples generaciones ante ENOSPC. DOTJOS comprobó la base A intacta, no repitió ENOSPC. |
| 2 MiB lógicos agregados, memoria, CPU y descendientes | PARTIAL | Un archivo escribible por worker persistente, raíz RO, RLIMIT_FSIZE 2 MiB y fsync; el productor observa último byte válido, EFBIG y denegación del segundo archivo. AS 1 GiB, NOFILE 64, CORE 0; CPU 20 s, prueba de pared reducida a 1 s, fork denegado y árbol recogido. El filtro base deniega también clone/clone3 y el supervisor es subreaper. Se preservan los negativos iniciales del supervisor. No es cuota de bloques del anfitrión, no incluye logs del proceso supervisor ni suma varios workers. La prueba propia acredita un solo diario dentro del límite, no los límites del kernel. |
| Reproducción exacta de F04-R11 | NOT_EXECUTED | El [manifiesto R11](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/825a57275bc63212cc0f7ec5a8a315abbad0078b/usb-storage-research/f04-r11/MANIFEST.md) fija diez fuentes y ZIP `e1a93274c9aae6253a36c67574aacd60a17da81e6b954954a99943218aa98e99`. Sin coincidencias en las búsquedas de Drive, Dropbox y Biblioteca, ni en sus carpetas de laboratorio consultadas o en el espacio de trabajo visible. No implica inexistencia global. No se renombra otro ZIP, ni se afirma custodia CENTRAL ARCHIVE o regeneración. 17/17 son históricos de R11, no de esta auditoría. |
| Invitado escritor, FAT general, integración central, firmware y hardware | NOT_EXECUTED | No se autoriza ni propone activarlos como consecuencia de este informe. F05 no iniciada. |

## Acciones concretas para ampliar el alcance, no para reabrir el experimento

1. **R11:** recuperar el original por referencia privada del custodio, releerlo y cotejar CRC, SHA completo y los diez miembros antes de publicar fuentes autorizadas en rama separada. No sustituir por los dos módulos coincidentes.
2. **Reproducción nativa:** usar un entorno autorizado existente que supere Bubblewrap sin alterar la política y con toolchain compatible fijado. Publicar logs de exit, cuatro trazas nuevas y hashes; contrastar solo el delta nativo. No es necesario repetir AUD-008 ni la batería FAT32 histórica.
3. **Si se solicita integración:** exigir recorrido con invitado sintético escritor, separación RO/RW y cancelación entre CSW y publicación, recibo recuperable y ausencia de mutación tras desconexión; mantener A intacta. Añadir ENOSPC de un estado ya publicado y prueba del límite exacto bajo el perímetro real; si se amplía al supervisor o a varios workers, definir y acotar almacenamiento y salida de ese nuevo perímetro antes de certificarlo. No afirmar resistencia a apagón ni rollback sin contrato y evidencia específicos.

Sin cambios en main, ramas fuente, permisos o infraestructura. Sin fusiones, firmware original, hardware ni F05.
