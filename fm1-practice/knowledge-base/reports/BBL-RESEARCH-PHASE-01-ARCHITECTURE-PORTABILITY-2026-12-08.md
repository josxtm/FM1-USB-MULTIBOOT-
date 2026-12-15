# Investigación BBL — fase 1/7: arquitectura y portabilidad (BBL-01 y BBL-18)

Fecha local 2026-12-08; PR [#148](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/148), revisión anterior 43219ef50f180c1566cd77e1699080f2e20a1743. Estado: investigación documental y comprobaciones estáticas realizadas; compilación y ejecución bloqueadas. No constituye autorización de integración. [Inventario](BBL-MOD-SWAPPER-VIDEO-FUNCTIONAL-INVENTORY-2026-12-08.md).

## Fuentes consultadas y huellas

BBL: [repositorio gh-pages](https://github.com/UnkleBlairy/BBL-MOD-SWAPPER/tree/gh-pages). Los SHA siguientes son blobs, no commits, y permiten identificar el contenido consultado.

| Ruta | Blob SHA |
|---|---|
| source/README.md | c22018fb2b483e06ea88f75f07d817906c375a12 |
| source/build.rs | e571fcacf7488fc69d7c9e7b74855ef1ff96bf27 |
| source/build.sh | ea4e0e699b64cb10624eadfdc62c99fdeff6197c |
| source/.cargo/config.toml | 68a27ac6393f061c04065aade2824ba02c399101 |
| source/Cargo.toml | 424ab9a86699ae63bd494aea5fa02f383abee63b |
| source/src/main.rs | 84dafbb23fee3e2f31cdbf3cf1dedc844cb3c9b0 |
| source/ports/sloop/web/emu/felucca_teensy.c | 11e7015b10984f023c99dedb869e7a71b517e5da |
| source/ports/x0x/web/emu/felucca_teensy.c | a5d509ed48e658e6b9e18cb1deb4c3d1151567cd |
| source/ports/sloop/SOURCE_COMMIT.txt | b66e563a5fc8577f6f42bd2520e8bc6717600ef7 |
| source/ports/x0x/SOURCE_COMMIT.txt | 66ff98a7765b867be50b46b1f156071d5c0910ea |
| source/ports/sloop/LICENSE y source/ports/x0x/LICENSE | f288702d2fa16d3cdf0035b15a9fcbc552cd88e7 |
| ports/index.html | ebcb259de5f2584003c5c2c17b6264d4d17a30a1 |

Fuentes comparativas:
- [fm1-emu README](https://github.com/joakimeriksson/fm1-emu/blob/master/README.md), blob 577c8d51068ab2d4c13a4583cdfd3510bfda0298.
- [SLOOP README](https://github.com/isod89/sloop-fm1/blob/main/README.md), blob b43504f4aade3b13b4c577fc2330fb357d79d4f0.
- [X0X README](https://github.com/charlesvestal/fm1-x0x/blob/main/README.md), blob 7d9c5d068df86cb1ed0978cba75a55a1ac615824.
- [Felucca README](https://github.com/hugelton/Felucca/blob/main/README.md), blob 5b15042d9600d15bd54b4c371a565233e5a25d56.

## BBL-01: arquitectura confirmada por código

Runtime Rust bare-metal no_std/no_main, target thumbv7em-none-eabihf, linker fm1link.x y BSP de Teensy4. Cada motor C se recompila con adaptador HAL. El runtime consume símbolos C para render, framebuffer, controles, MIDI y LED. FM-1 requiere firmware terminal separado; no se instala ni prueba aquí. El reloj, memoria y periféricos de Teensy no equivalen a Linux ARM64. Los jobs del segundo núcleo se ejecutan inline en los ports inspeccionados. X0X utiliza host/x0x_host.c y SLOOP integra hostsim.c y audio.c; los dos limitan web_render a 1024 frames y usan ring estéreo de 4096 frames. La igualdad de nombres exportados no certifica ABI binaria, timing ni equivalencia DSP.

Comparación: fm1-emu emula el dispositivo y ejecuta paquetes originales sin recompilar cada port; fm1-live documenta Linux ARM64/x86-64 y stock V13/V15/V16. No se prueba en Raspberry Pi en este ciclo. Es una alternativa existente a evaluar antes de duplicar un runtime. X0X nativo documenta host simulator y escenarios que generan audio/pantallas. Felucca declara que el FM-1 es su único objetivo soportado, y conserva ports históricos en research/platforms sin soporte. SLOOP nativo documenta dos núcleos y fallback a uno; no extrapolar equivalencia del port.

## BBL-18: procedencia, compilación y límites

SLOOP 2.8.5, referencia upstream bac9c05; X0X 1.2.2, referencia 512c0da. Las referencias cortas se leen de SOURCE_COMMIT.txt y coinciden con comentarios; no se resuelven a commits completos en este ciclo. Ambos incluyen GPLv3; runtime GPL-3.0-only según Cargo.toml, terminal MPL-2.0 según README. Antes de reutilizar, revisar licencia por archivo y atribuciones; no publicar binarios ni assets de terceros.

build.sh: cargo release para menú y cinco ROMs; Rust, llvm-objcopy, arm-none-eabi-gcc/ar/size/objcopy y Python. Terminal requiere toolchain JieLi y SDK AC79 por separado. Salidas .hex y .R1 para Teensy, .fwsc para terminal; no intercambiables.

| Port | build.sh | Catálogo web | Reserva NOR | Máximo teórico imagen (bytes) |
|---|---|---|---:|---:|
| JAMBOX | 0.9 | 1.0.1 | 1048576 | 4976640 |
| FELUCCA | 1.8.1 | 1.8.1 | 0 | 6025216 |
| JIANT | 0.9.18 | 10.8.42 | 458752 | 5566464 |
| SLOOP | 2.8.5 | 2.8.5 | 1048576 | 4976640 |
| X0X | 1.2.2 | 1.3 | 0 | 6025216 |

Cálculo de capacidad: 0x607C0000 - 0x60200000 - 0x1000 - NOR. No es tamaño real compilado. El HTML contiene 5 etiquetas porter tested y 117 untested. La lista build.sh contiene cinco entradas; tres versiones no coinciden con web. No se acredita reconstrucción de los restantes ports desde esa revisión ni validación externa. PORTING_PROMPT.md devolvió 404 en ruta source/ports/PORTING_PROMPT.md; el prompt está disponible en ports/index.html según investigación anterior.

## Resultados de comprobaciones ejecutadas

Se ejecutaron 20 comprobaciones de texto/cálculo mediante JavaScript sobre el contenido obtenido del conector GitHub (10 archivos de la tabla). 20 PASS, 0 FAIL. No se ejecutó código de los firmwares. Lista y procedimiento reproducible:

1. ABI (11 comprobaciones): por cada nombre web_boot, web_render, web_out_l, web_out_r, teensy_fb, teensy_spans, teensy_redraw, teensy_raw_input, teensy_raw_enc, teensy_raw_adc, teensy_leds, buscar en main.rs patrón de declaración Rust y en ambos adaptadores patrón de exportación C. PASS 11/11. Es presencia textual.
2. TARGET: config contiene thumbv7em-none-eabihf y fm1link.x; main contiene no_std y no_main. PASS.
3. PROV-S y PROV-X: SOURCE_COMMIT.txt contiene 7–40 hex y aparece en su adaptador. PASS 2/2.
4. HAL-S: buscar FELUCCA_CPU1 0, FELUCCA_OTA 0, FELUCCA_UART 0 e inclusión firmware/src/audio.c. PASS.
5. HAL-X: host/x0x_host.c y run_ms(1). PASS.
6. CAT: contar etiquetas HTML exactas >porter tested</span> y >untested</span>. PASS (5 y 117).
7. BUILD-LIST: extraer bloque ROMS del shell, dividir por líneas y contar cinco. PASS.
8. SLOT: calcular límites de tabla, comprobar alineación NOR 4096 y capacidad positiva; comprobar expresión de reserva en build.rs. PASS.
9. RING: ambos adaptadores contienen #define RING 4096u y if (n > 1024u). PASS.

Reproducción de los criterios (JavaScript puro, entradas: textos de los blobs indicados; no necesita dispositivo ni transmite datos):
```js
const names = ["web_boot","web_render","web_out_l","web_out_r","teensy_fb",
"teensy_spans","teensy_redraw","teensy_raw_input","teensy_raw_enc","teensy_raw_adc","teensy_leds"];
// main, sloop, x0x, cfg, sp, xp, ports, sh, build: contenidos de los ficheros de la tabla.
const abi = names.map(f => new RegExp("fn " + f + "\\(").test(main) &&
  [sloop,x0x].every(s => new RegExp("EXPORT[^\\n]*\\b" + f + "\\(").test(s)));
const checks = [...abi,
  cfg.includes("thumbv7em-none-eabihf") && cfg.includes("fm1link.x") &&
    main.includes("#![no_std]") && main.includes("#![no_main]"),
  sloop.includes(sp.trim()) && /^[a-f0-9]{7,40}$/.test(sp.trim()),
  x0x.includes(xp.trim()) && /^[a-f0-9]{7,40}$/.test(xp.trim()),
  ["FELUCCA_CPU1 0","FELUCCA_OTA 0","FELUCCA_UART 0","firmware/src/audio.c"].every(x=>sloop.includes(x)),
  x0x.includes("host/x0x_host.c") && x0x.includes("run_ms(1)"),
  (ports.match(/>porter tested<\/span>/g)||[]).length===5 &&
    (ports.match(/>untested<\/span>/g)||[]).length===117];
const roms = sh.match(/ROMS="([\s\S]*?)"/)[1].split("\n").map(x=>x.trim().split(/\s+/));
checks.push(roms.length===5);
const room=0x607c0000-0x60200000-0x1000;
checks.push(roms.every(x=>Number(x[4])%4096===0&&room-Number(x[4])>0)&&
  build.includes("END[slot] - 0x1000 - fw.nor"));
checks.push([sloop,x0x].every(s=>s.includes("#define RING 4096u")&&s.includes("if (n > 1024u)")));
console.log(checks.length, checks.filter(Boolean).length);
```

Entorno local x86_64: git, gcc y clang presentes; rustc, cargo, arm-none-eabi-gcc, aarch64-linux-gnu-gcc y qemu-aarch64 no localizados. git ls-remote del repositorio devolvió 'Could not resolve host: github.com'. Acceso de lectura por conector sí funcionó. Compilación completa: BLOQUEADA. Ejecución real, emulación, medidas CPU/audio, equivalencia de sonido, pruebas físicas: NO EJECUTADO. El CI de la base central no sustituye estos ensayos.

## Evaluación para el ecosistema (hipótesis, no órdenes)

| Plataforma | Situación |
|---|---|
| Teensy 4.1 | Target explícito del upstream; prueba propia pendiente. |
| RPi4 ARM64 | fm1-live soporta Linux ARM64 según su README. Rendimiento y backend audio de esta placa sin medir. Un port directo del runtime Teensy necesitaría sustituir BSP, memoria, audio, USB y scheduler. |
| RPi5 ARM64 | Misma vía de investigación Linux ARM64, no validación de rendimiento. |
| Zero W original ARMv6 | No figura como target binario/JIT de fm1-live; podría requerir compilación específica o intérprete. Viabilidad en tiempo real no acreditada. |

Posibles consumidores conceptuales: PRACTICE, Emulator/QA y ZERO W; ANALIZER para interfaces, SCREEN como consumidor. No modificar código ni permisos, no transmitir al FM-1, no instalar firmware y no comprar hardware. No asignar destinos nuevos. No duplicar el emulador existente.

## Cierre de fase 1

Investigación estática realizada; verificación dinámica y física pendientes por bloqueos. BBL-01 y BBL-18 conservan evidencias distintas. El propietario puede decidir sobre su aprovechamiento posteriormente. La fase 2 corresponde a BBL-13/14/15/16/17, sin habilitar TX ni modificar STEPPA. No se ha iniciado esa fase en esta revisión. PR #148 continúa como borrador; CI de revisión anterior 43219ef: [Synchronizer](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47943200427) PASS y [Catalogue](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47943200432) PASS; CI de esta revisión debe consultarse por su propio SHA.
