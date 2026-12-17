# F03-R7 · Expediente técnico para EMULATOR LAB

**Preparación estática y sintética completada. Admisión de FLUTTER bloqueada.** [Ficha](admission.json) · [Dictamen AUD-006](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/67de1ac63f794bde4265fc0d93687a084db7b22d/usb-storage-research/aud-006/ADMISSION.md) · [Evidencia estática](logs/static.txt) · [Ensayos y reproducción R6](../f03-r6/README.md).

No se registró un perfil en el contrato #233. No existe autorización en el JSON ni comando de lanzamiento del original. Se mantienen separados el [analizador de imagen](map.rs), el [banco de arranque sintético](probe.rs) y el [intérprete del invitado R6](../f03-r6/r6.rs). Solo el analizador recibe el paquete privado.

## Identidad, carga y memoria

Se reutilizó el [pin R5](../f03-r5/profile.json) del asset 892695397 de [FLUTTER 0.2-beta](https://github.com/substatica/flutter-fm1/releases/tag/v0.2-beta), 915844 B, SHA-256 `2878b35efa4c299225530355460ca1d68fc8649bef69f03d3bc614218e3a8bfd`. Después de la reproducción R6, desde el motor desechable y solo si se dispone de la entrada privada, ejecutar `python3 -B "$D/../f03-r7/isolate.py" "$FWSC_PRIVADO"` para análisis estático. No se descarga, altera ni publica el original. Se comprueba fichero regular, tamaño y digest antes de suministrar esos mismos bytes por stdin al analizador aislado. No se emiten claves ni contenido de la imagen.

[fwsc::unpack](https://github.com/joakimeriksson/fm1-emu/blob/6aa022580b3f264b58ff60a73896436c0775c5e8/crates/fm1-soc/src/fwsc.rs#L299) devuelve FM-1_827000200, placa FM-1, un único app.bin, sin recursos adicionales. Comprobados límites y presencia de clave. Se construye una copia efímera de la NOR con cola borrada y se verifica que conserva el prefijo y relleno FF. No se transfirió al intérprete.

| Región | Resultado, fin excluido |
|---|---|
| NOR virtual de 1 MiB | Imagen 0..0xdc000. Área XIP desde 0x4000. USR declarado en 0xea000 fuera del paquete. |
| XIP | 0x02000000..0x020d8000 |
| app.bin | Offset NOR 0x4120. Entrada candidata 0x02000120, fin 0x020d70dc. |
| RAM de la receta Machine | 0x01c00000..0x01d00000. r0 apunta a 0x01c7fc00. R6 usa su propia RAM de 512 KiB. |

Ruta de referencia [Machine::from_package y from_stock](https://github.com/joakimeriksson/fm1-emu/blob/6aa022580b3f264b58ff60a73896436c0775c5e8/crates/fm1-soc/src/machine.rs#L1385-L1443) y [stock_from_package, stock_boot, write_boot_info](https://github.com/joakimeriksson/fm1-emu/blob/6aa022580b3f264b58ff60a73896436c0775c5e8/crates/fm1-soc/src/lib.rs#L1682-L1765). Entrada directa a la aplicación tras una entrega equivalente al SPL. La receta genérica puede rellenar USR por defecto y asumir offset 0x120 si no encuentra app.bin. R7 exige la entrada explícita y mantiene la cola borrada. El motor construye parámetros con cabecera, trim de referencia y MAC genérica. Dirección/EMU debe resolver el estado inicial de USR, el origen de estos parámetros, el arranque a nivel aplicación y la política SFC. No se acredita arranque ROM, SPL o actualización física.

La prueba de layout construye Stock **exclusivamente de ceros y FF** para cada flash, con opciones explícitas en la ficha. Comprueba PC, r0, cabecera en r0+24, offset 0x4000, XIP, SFC, ausencia de segundo núcleo activo y cero sectores alterados. Ningún paso de aplicación. Los 360 MHz son un ajuste del banco basado en el cambio a reloj de stock de main_fm1.c, sin acreditar el reloj inicial real.

## OLD y NEW

[tools/fetch_platform.sh](https://github.com/substatica/flutter-fm1/blob/27bcdef17658a3ef5937696aa4f95e86138a74bf/tools/fetch_platform.sh#L10-L13) fija fm1-base y BSP. El [predicado de flash](https://github.com/charlesvestal/fm1-base/blob/4ac1a169be2d95da77b4b82c9fddfcf78f64ac68/device/fm1_flash_ok.h#L21) permite exactamente 856014 y B36014. [main_fm1.c](https://github.com/charlesvestal/fm1-base/blob/4ac1a169be2d95da77b4b82c9fddfcf78f64ac68/device/main_fm1.c#L1493-L1523) lee JEDEC, condiciona el almacenamiento y contempla un divisor de LCD diferente en NEW según opciones de compilación. [Configuración de FLUTTER](https://github.com/substatica/flutter-fm1/blob/27bcdef17658a3ef5937696aa4f95e86138a74bf/app/fm1.toml#L8-L18) incluye historial de fallos en flash. La inicialización de almacenamiento puede implicar mantenimiento OTA. Se exige detener cualquier intento de escritura antes de aceptarlo en un ensayo de solo lectura.

| Perfil | Evidencia del paquete exacto | Prueba del modelo vacío |
|---|---|---|
| OLD Puya P25Q80 | Un inmediato 856014 en 0x0201ad80 | SPI0 RDID 9F devolvió 85 60 14 |
| NEW UC25HQ80 | Un inmediato B36014 en 0x0201ad72 | SPI0 RDID 9F devolvió B3 60 14 |

El decodificador estático identifica una carga r_mov_i de seis bytes en ambos sitios. La presencia de constantes y los predicados de fuente no demuestran alcance dinámico, equivalencia reproducible del build ni arranque exitoso. **UNKNOWN detiene.** Falta un JEDEC trazable de la referencia elegida o la designación explícita de un perfil virtual por Dirección/EMU. No se elige OLD por defecto ni se ensayan variantes del original.

## Aislamiento y observación

[isolate.py](isolate.py) usa Bubblewrap en Linux x86_64 con namespaces separados, entorno vacío, capacidades eliminadas, raíz RO y solo ejecutable, bibliotecas y entradas permitidas. No hay /dev, /proc, /sys, directorio personal ni montaje del repositorio. Salida combinada a fichero temporal del supervisor. Solo se admiten los dos hashes de invitado R6 al usar su ruta. La compilación, generación de medios y regresiones históricas se realizan fuera de este aislamiento. Los procesos R6, probe y map sí se aíslan.

[Resultados](../f03-r6/logs/results.txt) de los controles efectivos del banco:

- Ruta de red a dirección de documentación rechazada con ENETUNREACH sin enviar datos. Sin acceso a fichero vecino ni escritura en raíz. Una reserva de 600 MiB falla bajo RLIMIT_AS 512 MiB.
- Supervisor externo de 15 s, RLIMIT_CPU de 10 s, sin core dumps y máximo conjunto de traza de 2 MiB. Se provocaron abortos reduciendo tiempo a 1 s, pasos a 100 y salida a 4096 B. El límite de CPU se configura sin prueba de saturación independiente.
- R6 aborta al alcanzar 100000 pasos de CPU0, ante acceso desconocido registrado, fallo de instrucción, reset, mutación NOR o señal de incoherencia. Comprueba hashes de entrada y ventanas DMA de las tres sesiones. CPU1 ausente en R6. La inmutabilidad comprobada al final no sustituye una barrera previa a cada escritura para un original.
- [Observador](observe.inc) de revisiones, cuadros, audio y sumas de control ligeras. Probe inyecta un píxel RGB565 y dos muestras de control. En R6 se observaron cero cuadros y cero muestras. No se presenta la inyección como renderizado o reproducción. Las huellas criptográficas son las de ficheros, trazas, WAV y PCM.

## Decisión pendiente

1. Mantener el contrato central intacto. Identificar recibo externo de admisión por intento, SHA exactos de paquete, perfil, código, runtime, medio y política de arranque. Ninguna selección en un archivo local autoriza una ejecución.
2. [El original arranca en COMPUTER](https://github.com/substatica/flutter-fm1/blob/27bcdef17658a3ef5937696aa4f95e86138a74bf/docs/DESIGN.md#L830-L843). El [cambio a STICK](https://github.com/substatica/flutter-fm1/blob/27bcdef17658a3ef5937696aa4f95e86138a74bf/app/drive.c#L120-L139) exige una acción posterior. R6 demuestra un cambio sintético desde Device sin cable. Falta instrumentar la selección real por entrada virtual y señal observable, sin marcador artificial, atajo de RAM ni host forzado al inicio.
3. Antes de admitir el original, validar límites por núcleo, traza completa de CPU/MMIO/IRQ/DMA/BOT, guardas previas de NOR y USB, memoria y salidas con la ruta real de Machine. Parar ante huecos de traza, escritura, límite, MMIO o instrucción no admitida. Falta el dictamen independiente de DOTJAV sobre este SHA. **Sin GO de ejecución.**
