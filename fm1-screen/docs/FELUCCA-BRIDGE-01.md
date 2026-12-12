# FELUCCA LIVE · BRIDGE-01

**SCREEN · 2026-12-12 UTC · investigación host-only.** Una secuencia FL válida permite reconstruir los parámetros base de la pista seleccionada y los globales en el motor web original. El fotograma muestra la vista virtual que produce ese motor al arrancar. La página física, navegación, cursor, botones, LED y LCD siguen siendo desconocidos.

Base SCREEN `817b50c9dc171fa43c6d5b3a48d6c947a66e43de`. [Implementación y pruebas](https://github.com/josxtm/FM1-USB-MULTIBOOT-/commit/3d34a01e70da0bafd60288cd1ac4bf5ddbd0257c) en `feat/screen-felucca-live-bridge-01`. [Contrato](FELUCCA-ADAPTER-CONTRACT.md) · [Referencia independiente](FELUCCA-184-VALIDATION.md) · [Separación de tareas](PARALLEL-HANDOFF-20261212.md).

## Qué se reutiliza

Felucca de Leo Kuroshita y Hügelton Instruments, GPL-3.0-only. El [job 150387209003](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/48899683877/job/150387209003) identifica el commit `a099e112dafc1654127ad5c9e560257dd0d31159` de v1.8.4, BSP `9670b5d34082700d0a7413eb6264abe1756c0ece` y motores `9a304aac5b2c29b14f38b8c7777f2dea5531bb92`.

- [felucca_web.c](https://github.com/hugelton/Felucca/blob/a099e112dafc1654127ad5c9e560257dd0d31159/web/emu/felucca_web.c) incluye el motor, la UI y el framebuffer virtual. Excluye el editor USB. `web_midi` solo entiende mensajes de canal. El puente carece de entradas de transporte.
- [editor.c](https://github.com/hugelton/Felucca/blob/a099e112dafc1654127ad5c9e560257dd0d31159/firmware/src/editor.c#L277-L292) asocia cada ámbito e ID con un descriptor y una celda. El [script](../tools/felucca-bridge-build.sh) exige el blob `5584a0cd181f7cc49c4f0f40187bfc9c3b19d292` y extrae literalmente `ed_eng`, `ed_val`, `ed_tdesc` y `ed_desc` a una cabecera temporal. Excluye el despachador general `ed_handle`, las operaciones de proyecto, OTA y el envío de respuestas.
- [ED_SET y ED_DUMP](https://github.com/hugelton/Felucca/blob/a099e112dafc1654127ad5c9e560257dd0d31159/firmware/src/editor.c#L496-L530) distinguen cambios interactivos y valores base. [params.c](https://github.com/hugelton/Felucca/blob/a099e112dafc1654127ad5c9e560257dd0d31159/firmware/src/params.c#L198-L286) define `param_desc_of`, `GP` y `enum_skip`. BRIDGE-01 rechaza valores fuera de rango, alias retirados y bancos ausentes para evitar normalizaciones silenciosas. Omite captura de movimiento, automatización, grabación y edición de pasos.

El [adaptador C](../tools/felucca-bridge.c) solo compila con Emscripten. En una instancia nueva valida los 141 valores antes de modificar la pista. Usa `track_select` para la selección FL observada y `set_engine` si cambia el motor. Conserva el número de preset como identidad y aplica los valores editados del DUMP. Las inicializaciones internas del motor y de la interfaz pertenecen a la simulación. No se pulsa ningún control.

El ámbito 0 contiene los 114 valores de la pista elegida, incluidos los ocho del motor desde el ID 106. En el ámbito 1 solo se escriben los ID 0–11, 14, 16 y 24. Los demás globales, incluidas las acciones y `G_ENGSEL`, deben coincidir con el estado inicial. Las celdas de rango fijo se comprueban sin escribirlas. TRACK aporta selección e identidad. Sus niveles y banderas son información de contexto, pues el nivel instantáneo puede diferir del valor base. Las otras pistas conservan sus valores virtuales. No se reconstruyen muestras, bancos de usuario, patrones, modos de reproducción ni el sonido real.

## Contrato de integración Android propuesto

Esta PR no incorpora un runtime a la APK. El [host Node](../tools/felucca-bridge.mjs) es el oráculo del futuro adaptador. El contrato de [FL v1.8.4](https://github.com/hugelton/Felucca/blob/a099e112dafc1654127ad5c9e560257dd0d31159/web/EDITOR_PROTOCOL.md) y el [reductor](../tools/felucca-state.mjs) gobiernan el estado.

1. Procesar tramas FL completas y ordenadas en un único trabajador fuera del hilo de UI. Entregar bytes sin signo, máximo 664, con delimitadores y datos de siete bits. Mantener el flujo aislado de Big Screen, `QueryGate` y las colas de salida. No iniciar sondeos ni suscripciones.
2. Cargar únicamente una variante local aprobada por SHA-256 y commit. El hash esperado debe proceder del paquete de confianza. Verificar cero importaciones y la lista cerrada `bridgeExports`. No proporcionar red, acceso USB, archivos persistentes, salida MIDI o audio. Conservar `build/emu/felucca.wasm` como control independiente.
3. Aplicar las transiciones de la tabla. En cada DUMP aceptado crear una instancia aislada, llamar a `_initialize` y validar motores, presets y niveles de las cuatro pistas. `bridge_init` inicia la NOR simulada en RAM y avanza el reloj 1024 × 128 muestras internas. No se exportan buffers de audio.
4. Copiar exactamente 141 enteros de 16 bits con signo, little-endian, en `bridge_stage()`, primero pista y después globales. `bridge_apply(selected, engine, preset)` devuelve −1 por contexto inválido, índice más uno por valor rechazado o 0 tras forzar un redibujo y avanzar otros 64 × 128. `bridge_read()` devuelve 144 enteros del motor, selección, motor efectivo, preset y 141 valores. Exigir igualdad completa, aumento de `web_screen_draws` y cero escrituras en `web_flash_writes_count`.
5. Validar cada intervalo de memoria antes de leer o copiar. Tomar de `web_screen()` exactamente 115200 bytes, RGB565 de 240 × 240, 480 bytes por fila, byte alto primero según la fuente web. Conservar los bytes para SHA-256. En Android reconstruir el píxel con `((hi and 255) shl 8) or (lo and 255)`. El [informe AUDIT-01](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/988cefda89e33425ef4931af38d565c28e0c52dc/fm1-screen/docs/FELUCCA-184-AUDIT-01.md) confirma el orden de bytes de la referencia. La prueba comprueba 36086 píxeles de fondo 0x2104 y el control invertido 0x0421.
6. Publicar una copia inmutable en un canal virtual propio con una sola imagen pendiente. Adjuntar `epoch`, `stateRevision`, `parameterSnapshotRevision`, `virtualFrameRevision`, `firmwareVersion`, `sourceCommit`, `rendererSha256`, `frameSha256` y contadores de dibujo. Al completar trabajo asíncrono descartar cualquier resultado cuya generación o revisión ya no esté vigente. Los contadores de dibujo son locales a cada instancia. Liberarla al acabar.
7. Mantener `physicalScreenKnown`, `physicalNavigationKnown`, `physicalCursorKnown`, `physicalButtonsKnown`, `physicalLedsKnown`, `midiTx` y `audioOutput` en `false`. Solo `parameterSynchronized` permite usar la imagen como reconstrucción de esos parámetros. Una coincidencia de píxeles tampoco acredita duplicación física.

| Entrada en decimal | Estado y recuperación |
|---|---|
| INFO 1 | Nueva generación. Exigir `FELUCCA v1.8.4`, 14 nombres en orden, 114 parámetros, 27 globales, 64 pasos e inicio 106. Conservar opaca la cola. |
| TRACK 27 | Requiere INFO y cuatro pistas. Retirar la imagen y esperar DUMP. |
| DUMP 4 | Exigir TRACK, longitud e identidad coincidentes. Publicar solo tras lectura y redibujo verificados. |
| CHANGED 23 | Retirar la imagen y esperar DUMP nuevo. Nunca aplicar el valor del aviso directamente. |
| RELOAD 24, STEP_CHANGED 26, TRACK_CHANGED 32 | Retirar imagen y selección. Esperar TRACK y DUMP nuevos. |
| Otra trama FL bien formada | Devolver `false` sin ejecutar la orden. |
| Error, pérdida de flujo, desconexión o cambio de dispositivo | Invalidar, descartar pendientes y exigir INFO → TRACK → DUMP. El consumidor llama a `reset()` al perder la sesión. |

Mientras falten datos, `virtual` y ambas revisiones de imagen e instantánea valen `null`. La revisión del fotograma crece incluso si los píxeles son iguales. La revisión del reductor puede repetirse tras INFO. El transporte futuro deberá aislar generaciones y desechar respuestas anteriores aún en vuelo, porque DUMP carece de identificador de solicitud. Antes de integrar, medir latencia y memoria en Android, comprobar cambios rápidos de sesión, validar el color y repetir los [fixtures](../tools/fixtures/felucca-184.mjs). ANALIZER mantiene la responsabilidad de compatibilidad física.

## Reproducción desde la raíz de SCREEN

Usar Node.js 22, Emscripten 3.1.74 activo y las dependencias de generación del [workflow exacto](../../.github/workflows/fm1-felucca-exact.yml). Dar a `FELUCCA` una ruta temporal libre. Solo se compila el destino web.

```sh
set -eu
export SOURCE_DATE_EPOCH=1797032448
export FELUCCA="$(mktemp -d)/Felucca"
git clone --branch v1.8.4 --depth 1 --recurse-submodules https://github.com/hugelton/Felucca.git "$FELUCCA"
(
  cd "$FELUCCA"
  test "$(git rev-parse HEAD)" = a099e112dafc1654127ad5c9e560257dd0d31159
  mkdir -p build/gen
  python3 tools/gen_aa_font.py build/gen/ui_fonts.h --preset inter-tight
  python3 tools/gen_aa_icons.py build/gen/ui_icons.h
  python3 tools/gen_aa_keycaps.py build/gen/ui_keycaps.h
  python3 tools/gen_ui_palettes.py build/gen/ui_palettes.h
  python3 tools/gen_tables.py build/gen/felucca_tables.h
  python3 tools/gen_fm6_patches.py build/gen/felucca_fm6.h
  python3 tools/gen_samples.py build/gen/felucca_samples.h
  python3 tools/gen_adpcm.py build/gen/felucca_adpcm.h
  EMU_PREVIEW=0 sh web/emu/build.sh
)
node fm1-screen/tools/felucca-wasm-probe.mjs "$FELUCCA/build/emu/felucca.wasm" "$FELUCCA/build/control.rgb565"
sh fm1-screen/tools/felucca-bridge-build.sh "$FELUCCA"
node --test --experimental-test-isolation=none --test-reporter=tap fm1-screen/tools/felucca-*.test.mjs
```

El [conjunto de pruebas](../tools/felucca-bridge.test.mjs) exige las dos huellas. Sin `FELUCCA` se omite explícitamente la suite WASM. El adaptador se puede consumir en Node desde la raíz con los mismos datos sintéticos.

```js
import {readFileSync} from 'node:fs';
import {FeluccaBridge} from './fm1-screen/tools/felucca-bridge.mjs';
import {info, track, dump, changed} from './fm1-screen/tools/fixtures/felucca-184.mjs';

const wasm = readFileSync(process.env.FELUCCA + '/build/bridge/felucca-bridge.wasm');
const bridge = new FeluccaBridge(wasm, '3a84a55ddde663ef56f1c26567a166d55a891a70f9eab6a0461941788ad3ff26');
for (const f of [info, track(), dump({g: {0: 155}})]) bridge.accept(f);
console.log(bridge.snapshot().virtual.frameSha256);
bridge.accept(changed);
console.log(bridge.snapshot().virtual); // null
bridge.reset();
```

## Evidencia local y límites

Dos compilaciones en directorios distintos reprodujeron ambos binarios byte a byte. Node.js 22.24.0 y 24.22.3 pasaron 18 pruebas cada uno, sin omisiones. Emscripten 3.1.74, Python 3.12, Pillow 10.2.0, NumPy 1.26.4 y FontTools 4.46.0. Las huellas proceden de reconstrucciones locales. El SHA-256 del original y el de su framebuffer coinciden con los publicados por AUDIT-01 para el artefacto 16582133359. El puente tiene huella propia.

| Resultado | Bytes | SHA-256 |
|---|---:|---|
| Original web | 806310 | `d4a73d499656b319d1cd88fd9b0fe2f5adc719cce3da59a6ad22e26f5d8b4f3b` |
| Variante BRIDGE-01 | 801521 | `3a84a55ddde663ef56f1c26567a166d55a891a70f9eab6a0461941788ad3ff26` |
| Control, DUMP de arranque y ATAMT −48 | 115200 | `be958ccdd96fa929898101e6677192c0f6732683456668be04d62c7009378642` |
| BPM 155 | 115200 | `05c817275cb37744f9e5b03bbb9ed0a98d2c61f7d249b3a8a1141ddfeee5a7b0` |

El redibujo pasó de 105 a 126 operaciones. De 120 a 155 BPM cambiaron 268 bytes. ATAMT de 0 a −48 cambió en memoria sin alterar la vista HOME. La secuencia A → B → A reprodujo la misma imagen. Se probaron también cambio a FM6, reinicio de sesión virtual, avisos, datos malformados y rechazo del último global sin mutación parcial.

En Linux se repitió la suite de Node 22 con `strace -f -qq -yy -e trace=%network,open,openat,write,writev,ioctl -o /tmp/bridge.strace` antepuesto al comando de pruebas. La traza solo contiene escrituras al informe TAP y a canales internos de Node. Cero aperturas de MIDI, USB o audio, cero envíos de red y cero intentos o bytes TX al instrumento durante este replay. La variante no importa funciones del host ni exporta accesos a MIDI, buffers de audio, panel o almacenamiento.

El primer intento de ejecutar la imagen completa del SDK agotó el disco temporal (`no space left on device`). Se usó solo la capa verificada del SDK. Con Pillow 13 la referencia medía 806329 bytes. Al igualar las versiones de generación de CI se reprodujeron los tamaños de las fuentes y del WASM. El 12 de diciembre, incluso con 806310 bytes y el mismo framebuffer, el SHA-256 de la referencia empezaba por `189dcf05`. [ui_menu.c](https://github.com/hugelton/Felucca/blob/a099e112dafc1654127ad5c9e560257dd0d31159/firmware/src/ui_menu.c#L128) incrusta `__DATE__`. Fijar `SOURCE_DATE_EPOCH` a 2026-12-11 23:40:48 UTC, hora de compilación de la referencia, reprodujo la huella auditada. `cmp -l` aisló un único byte distinto en la posición 583913. La fecha solo afecta al motor virtual. Si falla una huella, revisar dependencias y procedencia antes de aceptar otra referencia.

Seguimiento MWAVE-FM1 según [UNIVERSE](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/775e552231ed0f671506ba7d144c0c70d26069f7/FM1-UNIVERSE.md) y [mantenimiento de SCREEN](DOCUMENTATION.md). Se consultaron los índices y la auditoría de la base `1769349fe9b1656f9beb7a8b07b4cef4fa58882f`. Esta prueba específica de SCREEN no aporta una conclusión de compatibilidad para los otros productos. No se publica lote CHO, APK, firmware ni release. Pendientes la revisión independiente y la validación de integración. El respaldo se registra exclusivamente en privado.
