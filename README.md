# FM1-FLOW-LAB-001 · 0.1.0

Prototipo Rust autónomo de instrumento Flow ABI 1. Investigación abierta. La entrada FM1_SYNTH_LAB_v1.fmx.json sigue pendiente. El repositorio central FM1-USB-MULTIBOOT- en 6bb3bbc64a978c88a179eba3f5f0157e1745a383 no registra este laboratorio en PROJECTS.json. Rama local lab/fm1-flow-lab-001, sin PR, merge, CI ni cambios en SEQTIK. Sin servicios de pago.

## Uso

Preparación única con Rust 1.90.0 y acceso al registro. Cargo.lock fija versiones y sumas. Conservar caché y toolchain para repetir sin red.

~~~sh
rustup target add aarch64-linux-android
cargo fetch --locked
cargo test --release --frozen -- --test-threads=1
cargo build --lib --frozen --target aarch64-linux-android
python3 audit.py
sha256sum FM1_SYNTH_LAB_v1.fmx.json
cargo run --release --frozen -- FM1_SYNTH_LAB_v1.fmx.json
~~~

Las dos últimas órdenes requieren el original. La CLI imprime parámetros, pico y tiempos. Un pico cero requiere investigación aunque el proceso termine correctamente. No reproduce sonido ni escribe WAV. No conectar la sonda de corriente continua a altavoces.

## Contrato y aislamiento

read limita el JSON a 4 MiB. PluginExport::parse interpreta metadata JSON, hasta 256 parámetros consecutivos, rangos y valores discretos. Base64 y gzip limitados a 1 MiB DSP y 8 MiB HTML descomprimidos. validate_editor comprueba texto UTF-8 sin ejecutarlo. La CLI exige ambos componentes. Crear PluginExport::host fuera del hilo de audio. Un Store por instancia. Aplicar on, off y set entre bloques. render entrega F32 planar y render_interleaved devuelve tramas LR válidas, 1–1024 a 48 kHz. Descartar la instancia tras una trampa.

getAbiVersion debe devolver 1 y getNumParams coincidir. init recibe f32, noteOn dos i32, noteOff un i32 y process cinco i32 para entradas, salidas y tramas. Parámetros little-endian desde 65536. reset opcional. Solo env.abort y env.hostExposeBuffer, sin WASI. Memoria lineal hasta 16 MiB con página reservada y crecimiento posterior bloqueado. Presupuesto Wasmi de 10 millones al inicio, 100000 por evento y 100000 + 24000 por trama en cada bloque. Salida no finita sustituida por cero. No hay limitador de amplitud, aislamiento de proceso ni cuota global de CPU para compilación. Usar material autorizado en entorno restringido.

## Fuentes y decisión · inspección 2026-12-31 UTC

- [Nazarii Hrubiian, daw-core 0.2.6](https://github.com/hrubiian/daw-ai/tree/9647df223e68c28e437a166764b79d8e4ff05752/crates/daw-core/src/audio). MIT o Apache-2.0 según Cargo.toml y licencias raíz. Se elige [MIT](LICENSE-daw-ai). src/lib.rs adapta flow.rs sin CLAP, rutas de biblioteca ni editor. src/dsp.rs idéntico a flow/dsp.rs por SHA-256.
- [Claes Lanng, FlowFmxHost 0.3.0](https://github.com/claeslanng/flow-fmx-host/tree/320e834a477d9ea31370c3aac38f4d07d0c1e26b). LICENSE AGPLv3. Solo consulta de README, licencia y CMake. VST3 Windows, WebView2 y wasm3 28ecb9af6d2040e474a70f7cb7f43666740141fb en hilo de audio. Coinciden ABI y separación de interfaz. Cero código incorporado.
- [josxtm, SEQTIK PR 67](https://github.com/josxtm/SEQTIK-ANDROID/pull/67), af6a1e02572312962cd7f6f8e72a6e7e1f283e36. REPORT.md describe un banco experimental FWSC pendiente de enlace NDK. Reutilizado el contrato PCM planar a intercalado y tamaños, sin importar su motor específico de firmware. Compatibilidad binaria y ejecución conjunta sin acreditar.

| Candidato Android ARM64 | Evidencia y decisión |
|---|---|
| [Wasmi 0.47.2](https://github.com/wasmi-labs/wasmi/tree/852223aee0503646a45a89866de6f348e02d15a4) MIT/Apache-2.0 | Elegido por reutilización directa, límites de instrucciones y compilación cruzada verificada. Intérprete sin JIT. |
| [Bytecode Alliance WAMR 2.4.1](https://github.com/bytecodealliance/wasm-micro-runtime/tree/b124f70345d712bead5c0c2393acb2dc583511de) Apache-2.0 con excepciones LLVM | README documenta Android y AArch64. Alternativa C con intérprete y AOT. Requiere adaptar imports, memoria y límites, y validar la cadena AOT si se usa. |
| [wasm3 0.5.0](https://github.com/wasm3/wasm3/tree/6b8bcb1e07bf26ebef09a7211b0a37a446eafd52) MIT | README incluye Android y wasm3_defs.h contempla AArch64. Intérprete C, revisión distinta de la referencia Windows. Falta demostrar interrupción acotada equivalente. |

WAMR y wasm3 revisados en fuentes y licencias raíz, sin compilación ni comparación de velocidad. [Inventario Cargo](evidence/licenses.txt) de declaraciones directas y transitivas, incluidas pruebas. No sustituye una auditoría legal de redistribución.

## Registro FM1 DOCUMENTATION STANDARD v1.0

2026-12-31 14:32:55 UTC según entorno. Ejecución local 001, revisión 596d69421865030de3139a3d3bc299df9fb032cc. [Entorno y fuentes](evidence/environment.txt), [hashes locales](evidence/artifacts.txt), [compilación](evidence/arm.log), [ELF](evidence/elf.txt), [pruebas](evidence/test.log) y [repetición previa al formato](evidence/preformat.log).

PASS 7/7 con caché congelada en Linux x86-64. La sonda WAT cuenta teclas por máscara de 32 bits para 48–63, multiplica por ganancia y rellena el bloque. Se comprobaron altas y bajas independientes, dos instancias, ganancia, estéreo asimétrico 128/256/512/1024, rechazo de metadatos, gzip excesivo, ABI incorrecta, imports desconocidos, memoria excesiva, bucle infinito y saneamiento NaN.

Tras 32 bloques de calentamiento por carga, 1000 bloques de 128 tramas por grupo. p99 de render en microsegundos para 1/4/8/16 notas de 4,323 / 2,360 / 4,038 / 6,043. Cero de 4000 superaron 2,667 ms. La máscara tiene coste casi constante. No demuestra coste de osciladores, voces audibles, latencia de dispositivo ni tiempo real. PASS biblioteca rlib debug AArch64. SKIPPED original, enlace NDK, APK, dispositivo y prueba física. Sin certificación Android.

Mantenimiento local según el estándar FM1 en cada revisión. Conservar registros y separar mediciones de hipótesis. Ver [cambios](CHANGELOG.md), [incidencias](KNOWN_ISSUES.md) y [criterios pendientes](ROADMAP.md).
