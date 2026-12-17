# USB-STORAGE-CJAV-004 · F03-R6

**PASS para el invitado sintético FAT32 de AUD-005/006 y los cortes ensayados.** [Auditoría de partida](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/263#issuecomment-7807654832) · [SYNC-005](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/263#issuecomment-7807667369) · [Expediente R7](../f03-r7/README.md) · [Registro](logs/results.txt) · [Trazas](logs).

Rama research/usb-storage-cjav-004 desde 28ff1545133e175f172b0b0e3b3d940c44ce8c86. Arquitectura y estándar consultados en main e577c9503a5472f4773b23b0cc8344193f7d96fc, KB en 1769349fe9b1656f9beb7a8b07b4cef4fa58882f. Investigación aislada, sin modificación del contrato, productos, firmware ni F04. No se publica ningún original.

## Evidencia nueva

Seis ejecuciones positivas de [r6.rs](r6.rs), una CPU pi32v2 por ejecución con tres sesiones en el mismo SoC, 12 desconexiones en total. El huésped [guest.py](guest.py) genera instrucciones a partir de los helpers de R5. No recibe lista de sectores de archivo ni resultados de un parser externo. El observador de Bus registra paso acumulado, PC, MMIO, IRQ, CBW, ventana DMA y archivos de RAM. El tiempo es sintético a 1 MHz. En cada fichero de traza SESSION marca el comienzo de generación. FILES precede a la reapertura que se interrumpe.

| Medio intermedio | Paquetes completados al cortar A y luego B | Pasos IRQ | Pasos sondeo |
|---|---|---:|---:|
| B | 0 y 3 | 39649 | 35603 |
| B | 8 y 3 | 40066 | 35964 |
| B reubicado | 8 y 3 | 40066 | 35964 |

- Se inicia Device sin cable, se lee CON0, se desactiva y se selecciona STICK por una marca RAM sintética. Se activa el host al observar esa marca. No se simula la interfaz de FLUTTER. El invitado realiza EP0, EP1 TX y EP2 DMA IN, comprueba los estados de datos, RXCOUNT, firma, tag, residuo y estado CSW. SIEIE, IRQ9 con RTI y sondeo siguen R5. Con IRQ hay 171 entradas hasta cada FILES y más durante el intento interrumpido. En sondeo hay cero.
- El invitado lee el BPB y calcula las bases de FAT y datos. Busca TONEA y TONEB por sus once bytes 8.3, extrae tamaño y clúster alto/bajo, sigue enlaces de 28 bits, compara ambas copias de cada entrada visitada y exige EOC al agotar la longitud. En AUD-005 obtiene TONEA en 1089→1090 y TONEB en 1173→1117→1281. Con el serial de A y los datos de B en MEDIA-B-MOVED encuentra 1129→1377→1093. Véase [traza de IRQ con traslado](logs/irq-8-moved.trace.gz).
- Tras verificar los dos archivos se vuelve a abrir TONEB. El corte ocurre durante READ(10) tag 21 en su segundo clúster, después del CBW aceptado sin primer IN, después de tres paquetes o antes del CSW. Se pierde CON1.DONE, se limpia RADR y no hay IRQ pendiente. La CPU agota 16 sondeos en 200, 202 o 203 pasos desde CUT hasta INVALID, con tope estricto inferior a 256. Invalida los marcadores de montaje y entrega, avanza la generación y señala reconexión. La RAM parcial no se publica. Al remontar, compara el identificador de archivo anterior con la nueva generación y registra su rechazo antes de emitir lecturas nuevas.
- [late.patch](late.patch) permite retener el CSW de 13 B realmente encolado antes del corte de ocho paquetes. Al reintentarlo en la siguiente sesión, la generación antigua impide encolarlo. Se verifica la palabra DMA intacta y la secuencia completa posterior. La inyección está limitada al banco experimental. No modela el bus eléctrico.
- Cada paso exige cero resets, ausencia de MMIO desconocido en el registro del SoC, revisión NOR cero y centinela 0xc0ffee desde su creación. CONTINUITY registra la comparación NOR completa. La imagen conectada se compara byte a byte antes de retirarla. Se mantiene la misma instancia de CPU, con PC que continúa tras la notificación de reconexión. No se reutiliza el primer PC para montar.
- [check.py](check.py) valida desde fuera la traza y los SHA-256 de los WAV entregados y sus PCM a partir del byte 44. Coteja cada DMA con el LBA del CBW y los archivos con sus destinos RAM. No interpreta FAT. Las 36 parejas coinciden. El generador de DOTJAV valida sus propias imágenes antes de la ejecución. Ningún resultado de ese análisis entra al huésped.

### Negativos y regresiones

Los cinco defectos FAT de AUD-006 terminan en GUEST_REJECT sin publicar WAV. El ciclo se detecta por la longitud incompatible con la cadena, sin lista general de visitados. WAV-MUTATED es estructuralmente legible y falla el hash externo. Los resultados incluyen hashes de cada traza sin comprimir. Se ejecutaron 18/18 regresiones seleccionadas del motor tras los parches, incluidas Device, MIDI, audio, flash, host y FWSC. Se reejecutaron ambos caminos de R5 y se compararon sus trazas byte a byte, incluido rechazo WRITE por STALL, recuperación y lectura. R6 solo emite READ. No se suman los 383 históricos.

**Límites.** Superfloppy de 67584 sectores, dos FAT, sector y clúster de 512 B, primer sector del directorio raíz, dos nombres cortos conocidos y archivos de hasta 2048 B. El contador de comandos exige la geometría de estos ensayos. No se reivindica FAT32 general, LFN, particiones, exFAT, rendimiento ni reproducción de audio. El ensayo no mide tiempos de hardware. Durante el desarrollo una codificación de store corto truncaba el registro alto del tag. La verificación CSW detectó el fallo y se añadió el traslado a un registro bajo. El primer build del observador compartido requirió corregir un comentario Rust. La reproducción limpia posterior pasó.

## Reproducción sin originales

Linux x86_64, glibc en /usr/lib/x86_64-linux-gnu, Bubblewrap con namespaces habilitados, GNU coreutils, Bash, Python 3.12 y Rust/Cargo según el registro. Ejecutar desde la raíz de la rama. Se requieren los objetos de [AUD-005](https://github.com/josxtm/FM1-USB-MULTIBOOT-/tree/894667a708445e75de607362f60abe85d48a2036/usb-storage-research/aud-005) y [AUD-006](https://github.com/josxtm/FM1-USB-MULTIBOOT-/tree/67de1ac63f794bde4265fc0d93687a084db7b22d/usb-storage-research/aud-006). El script verifica ambos y trabaja en un clon desechable.

```bash
set -e
git fetch origin research/usb-storage-djav-003
git fetch origin 894667a708445e75de607362f60abe85d48a2036
D=$PWD/usb-storage-research/f03-r6
(cd "$D" && sha256sum -c SHA256SUMS)
(cd "$D/../f03-r7" && sha256sum -c SHA256SUMS)
work=$(mktemp -d)
git clone https://github.com/joakimeriksson/fm1-emu.git "$work/emu"
cd "$work/emu"
git checkout --detach 6aa022580b3f264b58ff60a73896436c0775c5e8
bash "$D/run.sh"
```

[run.sh](run.sh) aplica R3, R4, R5 y late.patch, genera medios locales, ejecuta las pruebas y compara las doce trazas descomprimidas con la publicación. Los resultados de cargo test pueden variar en tiempo. Si falla el aislamiento se aborta. No hay vía alternativa para ejecutar un original.
