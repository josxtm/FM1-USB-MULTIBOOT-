# CJAV-006 · F03-R8 · entrega de aplicación y selección del puerto

Rama research/usb-storage-cjav-006, base a6307449057dbdeda49118f24149ac99a22130dd. Se recuperó el delta local de CJAV-005 y se conservó en eb2d8c1cdb9d9b9c560805df9b80c1908827d0fe. [R9, reproducción y decisión](../f03-r9/README.md) · [Auditoría de partida](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/263#issuecomment-7808123659) · [Protocolo AUD-007](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/9a166f170feb7848e2fd12c3e4fee5cd96d480c1/usb-storage-research/aud-007/PROTOCOL.md).

**GO técnico para el banco sintético.** La ruta acotada es la entrada a app.bin tras la entrega de parámetros del SPL. No se certifica el arranque en frío de ROM, cargador o placa. Las observaciones de paquete y de ejecución sintética se conservan separadas.

## Carga RO

1. [layout.rs](layout.rs) consume por stdin los bytes comprobados por [supervise.py](../f03-r9/supervise.py) con tamaño y SHA-256 fijados. Solo construye Stock en memoria. Exige identidad exacta, aplicación única, offset y tamaño explícitos, área protegida, USR y clave coherentes, sin recursos suplementarios. No crea Machine ni CPU. [Salida estática](../f03-r9/logs/static.txt).
2. El [delta de fm1-emu](engine.patch) comparte boot_fields entre la validación estática y write_boot_info. En 0x01c7fc00 se entregan 6 palabras y 32 bytes de cabecera desenmascarada. r0 apunta al bloque, el primer puntero vale r0+24, la base física 0x4000 y la lógica 0x02000000. La clave procede del paquete en el análisis. El modelo usa trim de referencia 0xf80a y MAC FF. Ninguna clave ni cabecera se exporta. Código de referencia [stock_boot](https://github.com/joakimeriksson/fm1-emu/blob/6aa022580b3f264b58ff60a73896436c0775c5e8/crates/fm1-soc/src/lib.rs#L1735-L1768).
3. NOR de 1 MiB, prefijo exacto del FWSC hasta 0xdc000 y cola FF. El ensayo propone arranque limpio sin fábrica ni restauración, con USR 0xea000 vacío, sin banco DX7 ni SYX. Se omite la rutina de relleno genérico. Se comprueba cada uno de los 884736 bytes entre la ventana XIP y la NOR descifrada por bloques con la transformación del motor. El contraste usa el mismo algoritmo de origen. Se rechazan diferencias XIP y un byte no borrado en USR con copias sintéticas.
4. [boot.inc](boot.inc) crea el equivalente con código pi32v2 propio, NOR generada con clave sintética y sin lector de originales. Machine::from_stock y SFC activos, ventana en claro desde 0x020d8000 hasta 0x07ffffff, CON=3, RAM 0x01c00000..0x01d00000, PC 0x02000120. Comprobaciones de r0, cabecera, ventana, USR y sectores antes del primer paso. El invitado comienza en la misma dirección de aplicación. La cabecera física sintética no reproduce la de una unidad.

## Perfiles obligatorios

| Perfil de laboratorio | JEDEC esperado y observado mediante SPI0, RDID 9F | Resultado |
|---|---|---|
| [OLD](OLD.json) | Puya P25Q80 85 60 14 | PASS |
| [NEW](NEW.json) | UC25HQ80 B3 60 14 | PASS |
| Ausente, UNKNOWN o perfil cruzado | Sin sustitución | REJECT |

El [predicado fijado en fm1-base](https://github.com/charlesvestal/fm1-base/blob/4ac1a169be2d95da77b4b82c9fddfcf78f64ac68/device/fm1_flash_ok.h#L21) y el [análisis previo](../f03-r7/README.md) permiten dos candidatas. La verificación de cada perfil fija el documento completo por SHA y contrasta el ID con el leído por MMIO sobre el chip virtual. Ninguna variante queda seleccionada para el original. La dirección del laboratorio debe designar una variante virtual o aportar referencia trazable. Los 360 MHz son una opción del banco, con avance de 2880 ticks por instrucción para entrada y periféricos. No se mide rendimiento del hardware.

## COMPUTER → STICK por entrada

[Parche del invitado R6](input.patch). El alcance empieza con el ajuste USB PORT ya seleccionado, en COMPUTER sin cable. Sigue la selección de [FLUTTER](https://github.com/substatica/flutter-fm1/blob/27bcdef17658a3ef5937696aa4f95e86138a74bf/docs/DESIGN.md#L830-L843). El medio A queda preparado y sin un controlador host activo. El supervisor no escribe un selector en la RAM ni llama a attach_host al detectar un PC.

- El modelo de panel recibe Action::Enc del encoder K1, índice 2, un paso horario en el tick 1152000. La CPU desplaza 16 bits en PA4/PA3, enclava con PA1 y lee PA5 por GPIO 0x50004 para las columnas 8 y 9. El verificador reconstruye la secuencia de niveles 11→10→00→01→11. Sin giro o con giro inverso se conserva COMPUTER y no aparecen SETUP ni CBW.
- Tras el giro completo, el invitado escribe la dirección EP0, reinicia CON0/1 y programa USB_IO_CON0=0x630 y CON0=0x25. El controlador reconoce esa configuración con cable ausente y conserva punteros DMA. Solo entonces atiende DEVCTL=3 y la enumeración. Referencias [fm1_usb_host_attach](https://github.com/hugelton/felucca-bsp/blob/90fca9db7c30a8c012bed75b9ba5d6451d8c07fb/chip/fm1_usb.h#L75-L89) y [uh_host_up](https://github.com/hugelton/felucca-bsp/blob/90fca9db7c30a8c012bed75b9ba5d6451d8c07fb/chip/usb_host.c#L371-L386).
- Solo se ensaya la transición de ida y el subconjunto de registros indicado. No hay automatización del menú real de FLUTTER, vuelta a Device, STICK + TEST ni operaciones de grabación. El invitado reutiliza los límites FAT32 de R6.

## Protección previa

Se arma stage_ro antes de cualquier instrucción invitada. El estado de la NOR admite solo RDID, lectura de UID, estados y lecturas 03/0b. Un comando no permitido se detiene antes de actualizar WEL, dirección, cola de página o contador de operaciones. Pruebas independientes 06, 02, 20 y d8. El filtro BOT acepta únicamente comandos de consulta/lectura de R3 y rechaza OUT con datos antes del despacho SCSI. Para el negativo se altera exclusivamente el CBW sintético en RAM antes de TX. El observador detiene la CPU al detectar la infracción, sin recibir datos ni confirmar bloques. Se comparan las imágenes completas. Esto protege las rutas del modelo ensayadas, sin afirmar protección física o una barrera contra un proceso anfitrión malicioso.
