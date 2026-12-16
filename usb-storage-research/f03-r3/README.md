# MWAVE-FM1 · USB-STORAGE-CJAV-001 · F03-R3

[Directiva #263](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/263#issuecomment-7789019166) · 2026-12-17 CET · investigación aislada para revisión.

**GO local de solo lectura** para la ruta Bus → USB0/SIE → RAM DMA → BOT sintético. **CPU + firmware NOT_EXECUTED**. Sin perfil autorizado que acredite a la vez Host MSC, lectura FAT y original verificable por SHA-256 tras consultar disponibilidad de Biblioteca, índice y réplica. No se asigna hash de firmware. Sin aceptación ni cierre de archivo implícitos. NO-GO para merge, despliegue, escritura, hardware, cambios de firmware, arranque o contrato.

## Procedencia

- Base 78ea6defd979c6b5dabc24c4593730ab7d4052bb. Reutiliza F02-R2, guardia R3, puente FAT R4, Host R1 y SIE R2. Se conservan licencias del árbol y del motor MIT. Sin código GPL ni SDK importado.
- [fm1-emu](https://github.com/joakimeriksson/fm1-emu) v0.6.0 por correspondencia con LAB y lock reproducible. USB de dispositivo idéntico al auditado 59842cab93571ad73a763165e5e730c0c946f928 (blobs en logs/pins.log). [m-unbricker](https://github.com/jvitkauskas/m-unbricker/tree/204f88ddfb9d9b552018bd199bfa7daf62c1591d) MIT, src/husb.rs y docs/husb-notes.md cotejados con R2 como referencia de registros.
- Referencias independientes [#233](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/233) ec7ea14f3c18e4c8ec4b75cd1da2f06454b3bbee y [#238](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/238) 7c4341d24bcd352a47817a4388d4bf32b0e926cb. Sin editar perfiles. Main 1d9084e, UNIVERSE 1.6.0, STANDARD, ARCHIVE 1.4, CONTRACT v2 y construcción local de índices en 1769349. Sin destino CHO nuevo ni certificación de auditoría Actions.

## Evidencia por capa

|Prueba|Resultado|logs/|
|---|---|---|
|C/Python sobre base limpia|16 + 19 + 14 PASS en normal, -O y UBSan, exit 0|reg|
|Workspace intacto|101 por alsa.pc ausente, después 101 por overflow en bus de test fm1-core:7153, 96 PASS y 1 FAIL|pre, base|
|Ampliación previa de SoC|INCOMPLETE, dos ejecuciones detenidas con SIGTERM durante pruebas largas multinúcleo, Cargo 101|device, socpre|
|USB dispositivo, incluida enumeración MIDI y grabación de audio|5/5 antes y después, exit 0|usbpre, usbpost|
|live + map|76/76 antes y después, exit 0|livepre, livepost|
|Compilación ejemplo|E0277 Default para banco de 48 bytes, corregido a 32 con límite, build final PASS|build, build2|
|Rust host|5/5 exit 0, límites, desconexión, generación, halt, reset, rechazo de escritura|hostpost|
|Extracción FAT fragmentada|PASS exit 0, TEST.BIN 700 bytes, 672 transacciones iguales|cmp|

El script externo genera el medio FAT32 de 34090496 bytes y ejecuta el parser C con callbacks RegisterHost. Primero usa SIE Python como oráculo y después el ejemplo Rust mediante tuberías. El ejemplo escribe RAM de salida y llama Bus::write32/read32 del Soc. Las respuestas EP0, bulk IN y CSW proceden del motor. El script valida contenido y digest externo sin reintentos. No hay instrucciones de firmware, WASM ni prueba física.

trace.bin.gz contiene 672 registros de 524 bytes. Cada uno incluye dirección, escritura y lectura inmediata como tres u32 little endian y 512 bytes de RAM tras la operación. Los punteros se normalizan restando RAM_BASE. CBW en offset RAM 128, datos y CSW en 256. El digest completo y los de imagen y fichero figuran en logs/cmp.log.

## Reproducción en entorno aislado Linux

Usar Rust, Python 3, GCC, pkg-config y bibliotecas de desarrollo ALSA. Aquí se instaló Rust localmente con rustup minimal. Para resolver la falta de alsa.pc se enlazó /tmp/libasound.so a /lib/x86_64-linux-gnu/libasound.so.2 y se indicó PKG_CONFIG_PATH=/tmp con metadatos locales ALSA 1.2.14 y Libs -L/tmp -lasound. No se cambió Cargo.lock. Desde usb-storage-research en un entorno temporal propio con /tmp libre para las bibliotecas de prueba:

```bash
set -e
R="$PWD/f03-r3"
(cd "$R" && sha256sum -c SHA256SUMS)
export PYTHONDONTWRITEBYTECODE=1
bash -x "$R/regress.sh"
cd "$(mktemp -d)"
git clone https://github.com/joakimeriksson/fm1-emu engine
cd engine
git checkout --detach 6aa022580b3f264b58ff60a73896436c0775c5e8
# Diagnóstico adicional previo, puede fallar como en base.log
cargo test --locked || echo "Revisar baseline del workspace"
device_tests() {
  cargo test --locked -p fm1-soc usb
  cargo test --locked -p fm1-live -p fm1-map
}
device_tests
git apply "$R/engine.patch"
cargo build --locked -p fm1-soc --example probe
device_tests
cargo test --locked -p fm1-soc host::
python "$R/check.py" target/debug/examples/probe
gzip -dc "$R/trace.bin.gz" | cmp - trace.bin
```

Las ampliaciones previas fueron cargo test --locked --no-fail-fast -p fm1-soc -p fm1-emu y cargo test --locked -p fm1-soc. No se modificó el núcleo para ocultar el fallo.

## Límites

Soc::attach_host en máquina nueva selecciona el rol explícitamente. Al desconectar no se habilita device. Solo RAM principal, EP0 de un paquete de datos, EP1 de 64 bytes, LUN 0 y READ(10) de hasta 16 bloques. Modelo síncrono sin IRQ host, temporización, hub, hotplug físico ni emulación completa de errores BOT. El timeout ensaya ausencia de MACK con sondeo acotado. No cubre todos los comandos ni todas las secuencias inválidas. El paso pendiente requiere un firmware Host MSC autorizado, arranque reproducible y trazas con PC de CPU y bytes finales.
