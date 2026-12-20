# USB-STORAGE-CJAV-F05-001

**GO técnico para F05 sintética.** Los 34 controles pasaron en un laboratorio privado Linux x86-64. OLD y NEW escribieron y se recuperaron mediante F04 nativa. UNKNOWN y las solicitudes incompatibles quedaron denegadas antes de abrir el destino para escritura. El estado de custodia se acredita en el recibo de esta entrega.

[Issue #263](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/263) · [Cierre F04](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/263#issuecomment-7890687500) · [Resultados por caso](evidence/results.json) · [Log general](evidence/execution.log) · [SHA256SUMS](SHA256SUMS)

## Referencias

- Base nativa `d479d6fd41491d1825805f7d0539bd056ea72f3a`. Se verificaron las 61 entradas de su manifiesto y se compiló su puente Rust y lector C con las recetas fijadas. El diff de F04 es vacío. La evidencia de fallo de publicación, ENOSPC, cancelación, replay y restricciones BOT se hereda de F04 en su alcance documentado. [Base nativa F04](https://github.com/josxtm/FM1-USB-MULTIBOOT-/tree/d479d6fd41491d1825805f7d0539bd056ea72f3a/usb-storage-research/f04-cjav-final)
- El expediente `536be9bb7b399a2dba750ef124df77e218f0c107` se consultó como antecedente. La ejecución de FLUTTER original tiene su propio expediente y su propia autorización. [Expediente previo F05](https://github.com/josxtm/FM1-USB-MULTIBOOT-/tree/536be9bb7b399a2dba750ef124df77e218f0c107/usb-storage-research/f05-djav)
- Inventario y reglas consultados en main `4723660deea399a58a010f844fc499abb5aceaad`. La revisión de arquitectura FM1 UNIVERSE 1.8.0 tiene SHA-256 JSON `fe89563816ed30583b1e8023b5d0a5d3df01ebf66e5af8c2941ba0965800ec72`. La coordinación de esta investigación se registra en #263. [FM1 UNIVERSE](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/4723660deea399a58a010f844fc499abb5aceaad/FM1-UNIVERSE.md) · [CENTRAL ARCHIVE v1.4](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/4723660deea399a58a010f844fc499abb5aceaad/FM1-CENTRAL-ARCHIVE.md)

## Contrato de la prueba

La identidad observada la entrega el supervisor de confianza en un montaje de solo lectura y coincide campo por campo con el perfil fijado de F03-R9. OLD identifica JEDEC `856014` y NEW identifica `B36014`. Ambos tienen 1 MiB de NOR sintética. Una observación distinta o incompleta se clasifica como UNKNOWN. Para operaciones admitidas se ejecuta primero READ10 de F04 sobre A. Antes de ese recorrido, el arranque nativo verifica RDID en el emulador y deja `BOOT … RDID=…` en la traza. La prueba de escritura usa OLD por sondeo y NEW por IRQ.

La geometría de almacenamiento corresponde a FAT32 superfloppy A con 67.584 sectores de 512 B, 32 sectores reservados, dos FAT de 520 sectores, un sector por clúster, clúster raíz 2 y LBA raíz 1072. La puerta valida la capacidad medida, el BPB y el SHA-256 completo de A. La autorización del supervisor liga el manifiesto canónico a una operación, perfil, medio, entrada, plan, vista, generación y destino específico por dispositivo e inodo. El SHA-256 esperado llega por un canal de control separado de los bytes examinados. El digest verifica integridad dentro del modelo de supervisor de confianza.

La escritura invoca F04 unificada sobre una superposición privada desechable y se limita a su primera transacción aprobada en LBA 1089 y 1090. El backup incremental combina un manifiesto ligado al perfil con el estado F04 sellado. A permanece disponible como base regenerable fijada por SHA. Antes de escribir el destino de restauración se verifica el backup completo y se ejecuta el replay en memoria con la semántica R11. El destino debe estar vacío y tener un solo enlace. Tras persistir mediante la rutina nativa de F04 se reabre en otro proceso respecto de la escritura original y se comprueba por READ10, DMA, lector FAT y recibo. Se compara también el estado restaurado completo con el estado respaldado.

## Matriz de aceptación

| Criterio | Resultado | Evidencia |
|---|---|---|
| Aislamiento dinámico y límites | PASS | `00–02`. Montajes RO, raíz RO, sin nodos de dispositivos, socket y fork denegados, memoria y archivo comprobados, parada real por CPU y pared, árbol retirado |
| OLD y NEW legítimos | PASS | `OLD-commit` y `NEW-commit`. RDID nativo y mismo recibo de referencia para la transacción sintética |
| UNKNOWN, contradicción y manifiestos incompletos | PASS | `unknown-jedec`, `contradictory-jedec`, `identity-incomplete`, `nor-capacity-contradiction`, `configuration-altered`, `unknown-backup`, `unknown-restore` |
| Capacidad, BPB y huella real del medio | PASS | `media-short`, `media-bpb-changed`, `media-byte-changed` |
| Autorización, manifiesto y plan | PASS | `request-sha-mismatch`, `manifest-corrupt`, `manifest-duplicate-key`, `plan-incompatible` |
| Cruce OLD↔NEW | PASS | Dos perfiles cruzados y dos backups cruzados. Destinos idénticos antes y después |
| Backup auténtico y recuperación | PASS | `OLD-backup`, `NEW-backup`, `OLD-restore`, `NEW-restore`. SHA de sidecar restaurado y lectura FAT/DMA iguales al original respaldado |
| Alteración de backup o estado | PASS | `backup-state-tampered`, `backup-content-tampered`, `backup-header-tampered` |
| Restauración no autorizada | PASS | Sin autorización, con autorización de escritura, destino distinto o destino ocupado |
| Conservación | PASS | Archivo A original cotejado en las 34 pruebas. En los 25 rechazos el destino conservó su SHA completo y las trazas carecen de efectos F04 |

El estado por operación está en [results.json](evidence/results.json). Los 34 casos se componen de tres controles de aislamiento, seis operaciones aceptadas y 25 denegaciones. Las pruebas históricas de F04 quedan fuera del recuento. A conserva SHA-256 `830a69797ca8929187e444267821e115ba38144e046a0a70321789c7759ce707`. La vista recuperada en OLD y NEW produjo SHA-256 `ef864c57f5c554501193a74a78a62c18e1b7d39c1db089ac3e1ab27f5fd017a9`. [Traza OLD](evidence/OLD-restore.log) · [Traza NEW](evidence/NEW-restore.log)

## Reproducción

Linux x86-64, usuario ordinario, Python 3, Rust/Cargo 1.100.1, compilador C, Git, patch, libseccomp y Bubblewrap 0.12.0. Desde la raíz de la rama, pasar una carpeta privada existente del espacio de trabajo. El guion crea un checkout desechable de fm1-emu y produce logs y resultados en el espacio de trabajo. La preparación usa Git y Cargo antes de lanzar los workers aislados.

```bash
bash usb-storage-research/f05-cjav/reproduce.sh /ruta/privada/existente
```

La evidencia original registra el toolchain, los artefactos de compilación y los controles efectivos. El supervisor permite un solo worker por caso, 1 GiB de espacio virtual, 20 s de CPU, 30 s de pared, 1 MiB por archivo, 64 descriptores y core dumps desactivados. Los controles de terminación usan umbrales de un segundo. El puente F04 permite 50.000 instrucciones de CPU0 por arranque y mantiene CPU1 detenida. El alcance es un escritor síncrono, dos sectores autorizados y una generación respaldable. La cuota agregada, los cortes físicos, FAT general, la concurrencia arbitraria, los dispositivos físicos y el firmware original quedan fuera del dictamen.

Las sondas previas detectaron dos incompatibilidades del arnés. Bubblewrap aporta `PWD=/` tras limpiar el entorno. El lector final utiliza apertura sin seguir enlaces y lecturas acotadas por descriptor compatibles con el seccomp de F04. Esos intentos de diagnóstico se excluyen del recuento.
