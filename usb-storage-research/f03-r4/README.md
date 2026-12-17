# MWAVE-FM1 · USB-STORAGE-CJOS-002 · F03-R4

2026-12-17 · CODEXJOS · [coordinación](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/263#issuecomment-7789352888) · [auditoría](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/263#issuecomment-7789306239) · [reasignación](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/263#issuecomment-7799825788)

**GO acotado a CPU sintética y lectura de sectores.** Base c837351546e76b5835bcfcb8ceb0fc1a0f459b49, última entrega de CODEXJAV encontrada en #263 y ramas usb-storage al iniciar. Se reutilizan [motor y referencias MIT de F03-R3](../f03-r3/README.md) sin modificar el candidato. Los cambios se aplican fuera del árbol central a [fm1-emu v0.6.0](https://github.com/joakimeriksson/fm1-emu/tree/6aa022580b3f264b58ff60a73896436c0775c5e8). Sin merge, F04, permisos, servicios ni cambios de hardware, firmware o contrato.

## Qué ejecuta la CPU

guest.py ensambla instrucciones de inmediato, carga y almacenamiento según los ejemplos imm32, st y LOAD de crates/fm1-soc/src/machine.rs. El código de 18564 bytes no contiene el payload. cpu_usb.rs monta el disco en Soc, arranca Cpu::new en 0x02000000 y usa Cpu::step con límite de 10000 pasos. El ejecutor observa PC, operandos y RAM. No escribe registros del invitado ni llama al bus para conducir el USB. Todas las instrucciones avanzan en línea recta. No hay intérprete Python en el proceso Rust.

El invitado configura USB0, inicia sesión y reset, solicita descriptores, asigna dirección y configuración, consulta MAX LUN y envía cinco READ(10) de un bloque. Lee CON1, estado y cuenta, y copia los paquetes DMA a RAM mediante instrucciones. Ejecutó 4038 pasos hasta 0x02004884. Los sectores son fijos para el medio F02. El invitado no toma decisiones de reintento ni busca rutas FAT. El verificador externo comprueba los resultados, la entrada TEST.BIN y la cadena 3 → 7 → fin.

|LBA|Destino relativo a RAM_BASE|Contenido|
|---|---|---|
|0|512|Arranque FAT32|
|32|1024|FAT|
|1058|1536|Directorio raíz|
|1059|2048|Primeros 512 bytes|
|1063|2560|188 bytes restantes y relleno|

[Traza](guest.trace) en hexadecimal con PC, tipo, dirección y valor. R/W son accesos inferidos de instrucciones ejecutadas y operandos, con resultado de carga tras el paso. SETUP, EP0, CBW y RX son instantáneas de RAM en el mismo PC de disparo. EP0 y RX muestran ventanas de 32 y 64 bytes, con cola residual fuera de COUNT. Se validan cinco CSW de 13 bytes con etiquetas correlativas, residuo y estado cero. [Hashes y verificación](logs/verify.log). El [control diferencial](logs/control.log) altera un byte de una copia efímera antes de montarla. Con idéntico invitado cambia exactamente ese byte en RAM. No se emiten escrituras de almacenamiento.

## Diagnóstico del núcleo

En la fuente limpia el caso determinista pair_op_heads_from_their_bytes_run_in_blocks_as_stepped termina con exit 101 en 7153. Clocked, el bus auxiliar del test JIT, incrementaba direcciones u32 por byte con suma comprobada al cruzar el final del espacio. La primera corrección de write32 descubrió el mismo fallo en write16 (7152, 96/97). [Parche independiente](core.patch) con wrapping_add en ambos y en read32 por el mismo riesgo. read16 ya alinea a par. Se conserva el comportamiento modular de 32 bits del bus, sin cambiar CPU de producción, JIT, semillas, aserciones o comparador. Véanse logs/repro.log y logs/corefix.log.

## Reproducción y alcance

En Linux con Rust y Cargo de logs/pins.log, Python 3.12, GCC, pkg-config y ALSA, clonar el pin del motor en directorio desechable y ejecutar desde allí bash con la ruta absoluta de [run.sh](run.sh). El script aplica los dos parches, genera el medio y el invitado localmente y compara la traza. Usar el target local por defecto. En esta máquina se reutilizaron los metadatos ALSA temporales de R3. Para reproducir el fallo antes de aplicar cambios, ejecutar en otra copia limpia `cargo test --locked -p fm1-core pair_op_heads_from_their`. La compilación directa exploratoria con rustc mezcló artefactos de distintas configuraciones (E0277). Se usó Cargo con lock para las ejecuciones.

## Resultado por capa

|Prueba|Evidencia|
|---|---|
|Núcleo con parche|97/97, incluido el caso de 7153. Perfil test opt-level 2, overflow-checks activo. [Registro](logs/corefinal.log)|
|SoC|176/176 en dos ejecutables (173 unitarias y 3 de integración), 180 s por caso, dos procesos. Incluye los 5 host y 5 USB device, MIDI y audio. Sin timeout. [Registro](logs/suite.log)|
|EMU, ISA, live, map y web|110/110, incluidas 76 live/map. [Registro](logs/rest.log)|
|CPU invitada|Misma traza en dev normal y con CARGO_PROFILE_DEV_OPT_LEVEL=2. 256 escrituras y 240 lecturas MMIO. [Pins](logs/pins.log)|
|Recepción|[Prueba local y manifiesto](logs/intake.log)|

383 casos nativos, ejecutados por paquetes. El binario SoC se compiló con el parche R3 antes de terminar el ajuste de Clocked, exclusivo de los tests internos de fm1-core. No se recompiló el workspace completo en un solo perfil. Se comprobaron aparte los doctests. La ejecución SoC se lanzó desde la raíz de fm1-emu con los dos ejecutables que imprimió Cargo. Para repetir el control diferencial usar la versión dev normal.

## Recepción DOTJOS

**Originales NOT_EXECUTED.** Consumido [manifiesto febe746](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/febe7467b9dbed734832d7d56b79834b92443a98/usb-storage-research/f03-fw-intake/firmwares.json). FLUTTER 0.2-beta y SAMPLA 1.6 tienen BLOCKED_PROFILE, sin perfil central Host MSC ni autorización de ejecución. DOTJOS informa VALIDATED_DUAL para el archivo anterior R3. No se solicitaron ni descargaron originales.

Ejecutar `python intake.py firmwares.json` desde este directorio con el manifiesto fijado. El lector solo informa del estado. La función review ensaya en memoria un posible estado futuro ADMITTED y comparación local de tamaño y SHA-256 con [datos ficticios](test_intake.py). Este supuesto no define contrato ni habilita ejecución. Exigir revisión explícita de permisos, placa, perfil y arranque antes de cualquier ensayo posterior. El punto de integración es Machine::from_package o from_image según formato autorizado, seguido de machine.soc.attach_host antes del primer run y sin cable device. Requiere instrumentar la ejecución general, pues el observador de este ejemplo reconoce únicamente el código sintético. Se conservan las limitaciones síncronas de R3. Sin garantía de temporización, IRQ, compatibilidad física o aceptación global.
