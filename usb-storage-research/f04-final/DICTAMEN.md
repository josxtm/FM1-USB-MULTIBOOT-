# USB-STORAGE-DJOS-F04-FINAL-003

**GO para consolidar R11 y cerrar su custodia. NO-GO para el cierre integral nativo.** Estado: **CLOSED_EXPERIMENTAL / OPEN_INTEGRATION**. No se reabre ni se repite el experimento ya aceptado.

- [Resolución experimental](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/263#issuecomment-7888741680), [relevo R11](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/263#issuecomment-7888793374) y [cancelación](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/263#issuecomment-7889333494).
- Candidato CODEXJOS intacto `e80177d429d1603c25ebf9c042db905a30ffc81c`; auditoría previa `c4a732cd0e5d06485476aa8999c2c1de37cdbdce`; manifiesto original R11 `825a57275bc63212cc0f7ec5a8a315abbad0078b`; emulador F03-R9 `fbb45f94d0ae3a9be296960f3bb2ecc844fec517`.

## Recuperación, custodia y evidencias

Recuperé 4/4 originales desde los IDs privados autorizados de Drive, no por una regeneración ni por metadatos de subida. SHA-256 recalculado sobre los 11.113 bytes del ZIP: `e1a93274c9aae6253a36c67574aacd60a17da81e6b954954a99943218aa98e99`. CRC ZIP PASS. El ZIP contiene exactamente diez fuentes y dos registros. Las diez fuentes **10/10** coinciden con el manifiesto original; se publican byte a byte en `r11/`. Los dos logs archivados en el ZIP documentan 13/13 + 4/4; el log de recuperación posterior acredita 17/17 combinadas. **No se suman los recuentos ni se atribuyen a esta ejecución.**

| Original | Bytes | SHA-256 |
|---|---:|---|
| F04-R11.zip | 11113 | `e1a93274c9aae6253a36c67574aacd60a17da81e6b954954a99943218aa98e99` |
| R11-recovery-validation.log | 1112 | `38ae7e6b6e3f521a64861596d5876885892fca52370035033b6bc8e5a2d192f4` |
| test_cancel.py | 1217 | `4b680d26041735611aa8cc9a896a404f38966762e9a30e8bdec255f12158f5b9` |
| cancel.log | 266 | `e42608118a92dcc587576c243a044d5e5eb5bfb54e755396edaa4e981cca5fb8` |

Copia posterior en la carpeta canónica de Almacén Central para evidencia de emulación, usando el precedente F03-R3. Leí esa copia de nuevo: **4/4 cmp byte a byte** con Drive, SHA coincidentes, CRC ZIP PASS. No se modificaron los originales en Drive ni se sobrescribió un archivo canónico. El recibo/índice incremental privado `FM1-CENTRAL-ARCHIVE-USB-STORAGE-F04-R11-2026-12-20.json` registra identificadores de ambos almacenes, tamaños y huellas; SHA-256 `28f072a4d151c2ff9a6cfc5403fbcff7784be96b5e7d70e29b0a05a8d005a607`. Dos ubicaciones acreditadas: Drive y Almacén Central. No se afirma copia Dropbox ni edición del índice global. No se publican el ZIP original, el recibo con IDs ni binarios.

## Matriz de cierre integral

| Requisito | Estado | Evidencia |
|---|---|---|
| 4 originales, 10 fuentes, CRC y SHA; publicación de fuentes | PASS | Hashes recalculados y manifiestos incluidos. |
| Custodia y relectura | PASS | Dos ubicaciones privadas, 4/4 equivalencias de bytes. |
| Evidencia R11 17/17 | PASS | Revisión documental de los registros originales, incluida reejecución del productor de 5,638 s. No ejecutada de nuevo por DOTJOS. |
| Cancelación tras CSW en Python/BOT | PASS | Dos casos del productor, 2/2 en 0,007 s: abortar, rechazar publicación, reabrir sin nuevo recibo y preservar estado previo. No es cancelación en Rust. |
| ENOSPC sobre generación ya publicada, backend Python de R11 | PASS | **1/1 nuevo de DOTJOS**, validación del productor del arnés añadido. Se redirigió solo la apertura del archivo temporal de publicación a /dev/full, que devuelve ENOSPC del kernel. Generación 1 y su recibo permanecen idénticos tras reapertura, sin recibo de transacción fallida; mismo intento reanudado publica generación 2 y ambos recibos sobreviven. No es cuota real del disco, tmpfs nativo ni firmware. El primer intento no pasó la importación porque faltaba el lector C; se compiló la fuente original en el directorio aislado, sin cambiar el arnés ni el producto. Se conserva ese negativo. |
| Toolchain y aislamiento para reproducción nativa | FAIL | Linux x86_64; `rustc` y `cargo` no encontrados en PATH ni en ubicaciones estándar inspeccionadas. Bubblewrap presente; preflight con namespaces rechazado: `Failed to create NETLINK_ROUTE socket: Operation not permitted`. No se relajaron controles ni se repitió la búsqueda de anfitriones. |
| Integración R11 sobre SoC Rust, invitado CPU→MMIO→DMA WRITE(10) y readback | NOT_EXECUTED | Activa solo si el entorno cumple ambos preflight. No se produjeron parches nativos, compilación ni nuevas trazas. La evidencia anterior del bus de laboratorio no es un invitado escritor. |
| Cancelación, desconexión y reset entre staging/CSW y publicación nativa | NOT_EXECUTED | No extrapolar los dos casos Python. En el ensayo nativo futuro exigir ausencia de mutación y de recibo tras cada cancelación. |
| ENOSPC nativo tras generación publicada, atomicidad y recibos | PARTIAL | La novedad Python cubre persistencia y reintento; quedan el backend nativo exacto, su perímetro y el readback. |
| Límites efectivos globales de almacenamiento, memoria, CPU, tiempo y descendientes; RO/RW | PARTIAL | Se hereda evidencia del productor sobre el perímetro experimental; ni se recreó el sandbox nativo ni se verificó un perímetro ampliado. |
| SHA del medio original y regresiones OLD/NEW estrictamente nuevas | NOT_EXECUTED | No se tocaron el medio A anterior ni sus trazas; se conservan los resultados acreditados. No se afirma ejecución propia, protección ante apagado, hardware ni firmware. |

## Reproducción del único delta ejecutado

Desde este directorio, con Linux, Python y un compilador C:
```bash
sha256sum -c SHA256SUMS
d=$(mktemp -d)
cc -O2 -Wall -Wextra -Werror -fPIC -shared r11/fat_read.c -o "$d/fat_read.so"
FAT_LIB="$d/fat_read.so" PYTHONPATH=r11 python -B test_enospc_generation.py
```
`r11/test_cancel.py` no se modifica: se incorpora el original recuperado como evidencia técnica, no como prueba nativa nueva. Uso de /dev/full limitado a la redirección controlada del archivo temporal en el arnés, nunca al medio ni al sistema de archivos real.

**Actuación mínima restante:** disponer en un anfitrión **ya autorizado** de toolchain compatible y preflight Bubblewrap correcto, sin reducir aislamiento. Solo entonces implementar la integración en rama aislada y conservar las trazas nuevas de invitado, cancelación, ENOSPC y regresión. Ningún cambio a main, permisos, infraestructura, firmware, hardware ni F05. No se autoriza fusión.

