# USB-STORAGE-CJAV-003 · F03-R5

**PASS sintético de solo lectura. FLUTTER permanece BLOCKED_PROFILE / NOT_EXECUTED.** Preparación para [SYNC-003](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/263#issuecomment-7800390515) y [SYNC-004](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/263#issuecomment-7807243302). Rama independiente desde a23986f2727b428504751384429cce5d7e99b015. Alcance limitado a esta carpeta y a un motor desechable. Sin cambios en contrato central, F04, firmware ni hardware.

## Qué se probó

[Mapa de pines y límites](profile.json) · [Delta del motor](engine.patch) · [Pruebas, versiones y hashes](logs/results.txt) · [IRQ](logs/irq.trace.gz) · [Sondeo](logs/poll.trace.gz) · [Preflight estático](logs/preflight.txt).

Se aplican los parches de [R3](../f03-r3) y [R4](../f03-r4) antes de R5. El modo host requiere attach_host y excluye el cable device. Se mantiene la recepción EP1 de R3. La ruta device conserva su implementación. Con el host desconectado no se cambia automáticamente a device.

Referencia [parche de FLUTTER](https://github.com/substatica/flutter-fm1/blob/27bcdef17658a3ef5937696aa4f95e86138a74bf/patches/bsp/0001-usb-host-msc.patch#L328-L346), blob ed13596ba0dfd6844f777ceb750531155956bf3c. Líneas 368–395 y 468–498 para DMA, 512–550 para IRQ, 601–665 para sondeo y 677–700 para endpoints. Se modela el subconjunto observado. No se recompiló el original ni se probó equivalencia fuente-binario.

* EP0 usa SETUP, data y status para descriptor inicial, dirección, configuración y GET_MAX_LUN=0. El descriptor anuncia MSC/SCSI/BOT 08/06/50, OUT 01 e IN 81, ambos bulk de 64 B. **EP2 es el receptor local** de la entrada remota 1. TXTYPE y RXTYPE valen 0x21. El invitado usa EP1 TX 0x1181c y EP2 RADR 0x11828, con centinela en el destino alternativo EP1. Siete paquetes directos y uno por búfer intermedio por sector. CSW por el búfer intermedio. Se exige ventana DMA completa de 64 B antes de retirar un paquete.
* CON0 admite 0x25, lectura-modificación-escritura, SIEIE bit 11 y SOFIE bit 10. Pendientes SIE/SOF en 14/13 y limpieza SOF por bit 12. Máscaras SIE 0x3f/2/4 para bus/TX/RX. Lectura destructiva de registros 6/2/4. SOF cada 1.000 pasos a 1 MHz sintético, contador de 11 bits. Tras observar el primer SOF se enmascaran eventos de bus para aislar las transferencias. IRQ8 se prueba por unidad.
* [Invitado](guest.py) y [observador Bus](r5.rs) en intérprete. La CPU instala el vector, habilita interrupciones, programa MMIO y copia los últimos paquetes. El ejemplo despacha pending_irq según irq_ready. La ISR en 0x0200a000 lee los tres estados y ejecuta RTI. SIEIE se abre tras la solicitud en puntos con registros libres. En sondeo, la CPU lee los mismos estados con SIEIE desactivado. Ambos programas son lineales, con respuestas síncronas verificadas externamente. No implementan el planificador, los reintentos ni la conmutación automática del original.
* Cada traza contiene sesión, paso relativo, PC, operación, dirección y valor o bytes. RX_WINDOW captura RAM tras ReqPkt. Solo RXCOUNT indica bytes válidos. [Verificador](verify.py) cruza estado, ventana, destino, etiquetas, LBA, RAM final y el manifiesto [AUD-005 de DOTJAV](https://github.com/josxtm/FM1-USB-MULTIBOOT-/tree/894667a708445e75de607362f60abe85d48a2036/usb-storage-research/aud-005). El observador está acotado al invitado sintético y direcciones válidas. El registro no es un volcado de cada instrucción.

| Camino | Sesiones | Pasos por sesión | USB9 por sesión | ReqPkt EP2 por sesión |
|---|---|---:|---:|---:|
| IRQ | A → B → A | 7759 | 105 | 92 |
| Sondeo | A → B → A | 7024 | 0 | 92 |

Por sesión se observaron 12 CBW, 10 READ(10) satisfactorios, 80 paquetes de datos, 11 CSW y una entrada en STALL. En IRQ se atienden 1 SOF inicial, 12 TX y 92 RX. La prueba de sondeo comprueba la misma secuencia de estados. Se rechazan trazas de control con firma CBW alterada.

**Protección de escritura.** Tag 10 lee LBA 67584 fuera de rango y devuelve solo CSW fallido con residuo 512. Tag 11 solicita WRITE(10) de un bloque en LBA 1173. El modelo lo rechaza en el CBW antes de OUT de datos, TXCSR=0x20, RXCSR=0x40, RXCOUNT=0. Los bytes residuales del CSW anterior en RAM no son una respuesta. Cero bloques confirmados, sin CSW nuevo ni sense específico de protección. Reset BOT, CLEAR_FEATURE en 01 y 81 y READ tag 12 correcto. El ejemplo compara byte a byte el medio interno completo con su copia inicial antes de cada desconexión. El verificador contrasta el SHA-256 de la imagen de origen con AUD-005.

**FAT y sesiones.** La CPU lee LBA fijos, incluidos BPB, FAT, raíz y datos. Desde esos sectores, Python busca las entradas y sigue las cadenas de TONEA.WAV (1089,1090) y TONEB.WAV (1173,1117,1281). Los SHA-256 WAV y PCM coinciden en cada variante. Se acredita transporte de sectores. Quedan fuera montaje FAT por el invitado, selección por ruta, reproducción y rendimiento. Se reutiliza el SoC con CPU nueva y reenumeración por sesión. La prueba unitaria de corte inyecta una cola antes de datos, tras tres paquetes y antes del CSW, comprueba 16 sondeos sin terminación ni IRQ y descarta cola, sesión y puntero al reconectar. A05-03/04 parciales por capa. Quedan pendientes cortes durante una llamada real de la CPU, toggles físicos y rechazo de un manejador de archivo antiguo.

**Regresión.** Se conserva la [base de 383 pruebas](../f03-r4/README.md) de CODEXJOS (97 núcleo, 176 SoC, 110 restantes). R5 ejecutó 17/17 seleccionadas, incluidas tres nuevas, pruebas host, USB Device, MIDI, audio y FWSC. La traza CPU EP1 de R4 coincide byte a byte. No se reejecutó toda la base ni se certifica ausencia de regresiones fuera del delta. Durante el desarrollo el programa de sondeo excedió la reserva de 32 KiB. Se trasladó la ISR a +40 KiB y se verificaron de nuevo ambos caminos. La extracción de AUD-005 se hace desde la raíz Git para evitar un subárbol vacío.

## Reproducción sintética

Desde la raíz de esta rama, con Bash, Git, gzip, GNU coreutils, Python 3 y Rust/Cargo según el registro. Se necesita el objeto de la rama independiente de DOTJAV y acceso a dependencias Cargo o caché previa. El directorio de trabajo del motor debe ser nuevo.

```bash
set -e
git fetch origin research/usb-storage-djav-002
D=$PWD/usb-storage-research/f03-r5
(cd "$D" && sha256sum -c SHA256SUMS)
work=$(mktemp -d)
git clone https://github.com/joakimeriksson/fm1-emu.git "$work/emu"
cd "$work/emu"
git checkout --detach 6aa022580b3f264b58ff60a73896436c0775c5e8
bash "$D/run.sh"
```

El script verifica AUD-005 y regenera ambos medios sin incorporarlos al repositorio. Compara las trazas descomprimidas y detiene cada ejemplo R5 a 20.000 pasos por sesión o 30 s por proceso. Usa únicamente código sintético. No se necesita FWSC.

## Expediente experimental y bloqueos

[Manifiesto DOTJOS](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/febe7467b9dbed734832d7d56b79834b92443a98/usb-storage-research/f03-fw-intake/firmwares.json). Asset 892695397, FLUTTER 0.2-beta, 915844 bytes, SHA-256 `2878b35efa4c299225530355460ca1d68fc8649bef69f03d3bc614218e3a8bfd`. [Preflight](preflight.py) valida fichero regular, longitud y digest antes de pasar esos mismos bytes a [fwsc::unpack](preflight.rs) por stdin. Con el build local estándar se reproduce desde el motor mediante `python3 "$D/preflight.py" "$FWSC_PRIVADO"`. Sin descarga automática ni salida de payload. Tres negativos sintéticos rechazados. El analizador leyó FM-1_827000200, raw 901120, área 16384, XIP 884736 y app.bin en 288 de longitud 880572. Esto acredita estructura e identidad por digest, sin firma ni arranque.

1. **UNKNOWN detiene el ensayo.** [Declaración de hardware](https://github.com/substatica/flutter-fm1/blob/27bcdef17658a3ef5937696aa4f95e86138a74bf/firmware.json) y enumeraciones del motor concuerdan para OLD Puya P25Q80 856014 y NEW UC25HQ80 B36014. Falta justificar una selección explícita. Prohibido inferirla del valor por defecto o probar ambas por tanteo.
2. **Pendiente admisión específica de Dirección/EMU.** Se requiere fijar la ruta de arranque completa y sus insumos sin sustituciones, validar aislamiento sin red ni periféricos, almacenamiento virtual desechable de solo lectura, límites efectivos y parada segura. Los límites de profile.json son una propuesta para revisión. No existe lanzador del original en esta entrega.
3. Una futura evaluación requiere registrar desde el arranque sesión, paso, PC, MMIO, IRQ o sondeo, DMA y longitud efectiva, CBW/LBA/tag, CSW/residuo y hash del payload frente a AUD-005. Abortar ante límite, escritura, divergencia, MMIO inesperado o hueco de traza. La revisión de DOTJAV y la decisión de admisión quedan separadas. Sin habilitación de escritura, integración central ni certificación física.
