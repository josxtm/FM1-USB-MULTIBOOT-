# CHECKPOINT CODEXJOS · SCREEN / BRIDGE-02

12 de diciembre de 2026 UTC. Desarrollo detenido para transferencia. GitHub es la fuente maestra. [PR #202](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/202), rama `feat/screen-felucca-live-bridge-01`, destino `feat/fm1-screen-android`. **No fusionar.**

Último SHA funcional publicado y probado localmente [`940a0b1be79fc60092acbfa92bd5bf75adaab773`](https://github.com/josxtm/FM1-USB-MULTIBOOT-/commit/940a0b1be79fc60092acbfa92bd5bf75adaab773). El commit siguiente añade solo este documento. Obtener su SHA exacto con `git log -1 --format=%H -- fm1-screen/docs/BRIDGE-02-HANDOFF.md` y cotejarlo con la cabecera de la PR al retomar. No depende de archivos temporales de CODEXJOS.

## Estado de AUDIT-02

Se reprodujeron ambos fallos de [DOTJOS](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/202#issuecomment-7640236368) en `72c55ac9533278b99538026c2cd681cf8cf84025` con WASM real y las 18 pruebas antiguas en verde. Ambos están corregidos en laboratorio y pendientes de nueva auditoría independiente.

| Secuencia | Comportamiento exigido y comprobado |
|---|---|
| INFO → TRACK → DUMP 120 → CHANGED 155 → DUMP anterior | Retira imagen y revisiones. Rechaza la repetición, la respuesta en vuelo y el valor contradictorio incluso firmado. Solo una nueva captura acreditada permite recuperar. |
| Dos pistas ANALOG/PC4, selección 0 → 1, DUMP de 0 | Descarta el ticket anterior. Rechaza origen distinto, etiqueta alterada y bytes sin prueba. Acepta una captura nueva de la pista 1. |

FL omite pista y correlación en DUMP. Se decidió exigir una fuente independiente con clave pública Ed25519 fijada al crear el host. `beginDump()` emite exclusivamente un reto local de un uso, ligado a generación, revisión, pista, motor y preset. La fuente firma la pista observada y los bytes exactos con ese reto. Ventana monotónica de laboratorio inferior a 1000 ms. Los avisos invalidan el pendiente. CHANGED solo veta contradicciones. Ante ambigüedad se pierde la instantánea y se exige volver a INFO y TRACK. El motor y el redibujo se cotejan antes de publicar. `liveSynchronized` siempre es falso.

**Límite pendiente.** Solo existe una fuente sintética. El firmante debe acreditar el origen al capturar. Firmar al recibir o deducir la pista de la selección actual reproduciría el fallo. La integración Android, el productor real, la latencia y la validación física siguen pendientes, fuera de este checkpoint. No habilitar sincronización en vivo. Mantener cero TX, sin transporte, salida de audio, intervención en firmware, reinicio físico, GUI ni traducciones. No inferir navegación, cursor, botones, LED o LCD.

## Cambios preservados respecto a 72c55ac

Rutas relativas a `fm1-screen/`.

| Archivo | Función |
|---|---|
| `tools/felucca-state.mjs` | Verificación de origen, vigencia, correlación, contradicciones e invalidación. |
| `tools/felucca-bridge.mjs` | Retirada de imagen, acceso al reto y publicación virtual con huella de la fuente. |
| `tools/fixtures/felucca-184.mjs` | Fuente efímera de laboratorio y pistas gemelas. |
| `tools/felucca-state.test.mjs` | Regresiones obligatorias sin motor, repetición y aislamiento entre hosts. |
| `tools/felucca-bridge.test.mjs` | Reproducciones con WASM, reloj, manipulación y barrido de 282 rechazos. |
| [FELUCCA-BRIDGE-02.md](FELUCCA-BRIDGE-02.md) | Contrato de captura, ejemplo ejecutable, evidencias y límites. |
| [FELUCCA-BRIDGE-01.md](FELUCCA-BRIDGE-01.md) y [FELUCCA-ADAPTER-CONTRACT.md](FELUCCA-ADAPTER-CONTRACT.md) | Receta reproducible y requisitos actualizados. |
| [CHANGELOG](../CHANGELOG.md) y [KNOWN_ISSUES](../KNOWN_ISSUES.md) | Unreleased y SCREEN-008. |

Este HANDOFF cierra la transferencia documental. El adaptador C, los dos WASM de referencia y variante, los workflows y Android no cambian en BRIDGE-02.

## Pruebas y problemas

- **28/28** en Node 22.24.0 y 24.22.3, cero fallos u omisiones con ambos WASM. Se conservaron las 18 pruebas previas. Sin WASM se ejecutaron 14 pruebas incluidas ambas regresiones del reductor. El conjunto parcial no valida el motor.
- **282/282** rechazos donde correspondía, dos extremos v14 por cada una de 141 celdas. Lectura, framebuffer de 115200 bytes, dibujos y NOR intactos. Se aceptó después BPM 155 con 268 bytes de diferencia. La variante recompilada con Emscripten 3.1.74 conservó su hash y el original permaneció independiente.
- `ptrace` falló dentro del sandbox. La traza autorizada de Node 22 verificó cero aperturas de MIDI, USB y audio y cero envíos de red. Ejemplo documental, enlaces, `git diff --check` y compatibilidad con base `35386511` comprobados. Sin cambios locales pendientes antes de añadir este documento.
- Al iniciar el checkpoint seguían en curso [Felucca exacto](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/48909802721) y [SCREEN Android](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/48909802734) de `940a0b1`. Endurance omitida. Consultar el resultado final en GitHub. El commit documental lleva `[skip ci]` para ahorrar otra compilación. Si una regla exige controles en la punta, quedarán pendientes para la siguiente sesión autorizada.

## Reanudación independiente

Desde un directorio nuevo con Git, Node 22 y Python 3, ejecutar primero solo la recuperación.

```sh
git clone --branch feat/screen-felucca-live-bridge-01 https://github.com/josxtm/FM1-USB-MULTIBOOT-.git screen-bridge02
cd screen-bridge02
git status --short --branch --untracked-files=all
git rev-parse HEAD
git ls-remote origin refs/heads/feat/screen-felucca-live-bridge-01
git log -1 --format=%H -- fm1-screen/docs/BRIDGE-02-HANDOFF.md
git diff --stat 72c55ac9533278b99538026c2cd681cf8cf84025..940a0b1be79fc60092acbfa92bd5bf75adaab773
git diff --name-status 940a0b1be79fc60092acbfa92bd5bf75adaab773..HEAD
```

Para la futura auditoría, aislar el código exacto en otro árbol. El último comando ejecuta la receta versionada completa con el upstream fijado, generación, compilación web, prueba de control, variante y suite. Requiere Emscripten 3.1.74 activo y dependencias del [workflow](../../.github/workflows/fm1-felucca-exact.yml). Usar el entorno de CI si las fuentes generadas cambian. Conservar `SOURCE_DATE_EPOCH=1797032448` porque el menú upstream incrusta la fecha.

```sh
git worktree add --detach ../screen-audit02 940a0b1be79fc60092acbfa92bd5bf75adaab773
cd ../screen-audit02
node --test --experimental-test-isolation=none --test-reporter=tap fm1-screen/tools/felucca-state.test.mjs
sed -n '/^```sh$/,/^```$/{ /^```/d; p; }' fm1-screen/docs/FELUCCA-BRIDGE-01.md > ../replay-bridge02.sh
bash -eo pipefail ../replay-bridge02.sh
```

## Custodia MWAVE-FM1

El ZIP original de entrega de BRIDGE-01 corresponde a `72c55ac`, 25299 bytes, SHA-256 `cfeebc58b5e4ee113724d516068a48cf38a53adbebc758cca4084620ed00f2c0`. CRC correcto y 10/10 archivos idénticos a Git. DOTJOS recuperó la copia de Dropbox y verificó ese SHA. CODEXJOS cotejó de nuevo el original local, la revisión, el tamaño y el hash del proveedor. Un HTTP 403 impidió repetir la descarga. El recibo del índice privado coincide y la referencia existe, pero falta releer los bytes y acreditar la ubicación canónica. **VALIDATED_SINGLE**, segunda copia **BLOCKED_ACCESS / PENDING_REPLICA**. El ZIP de CI `16585706788` es un artefacto distinto. Ningún ZIP nuevo de BRIDGE-02 se ha depositado en este checkpoint. Pendiente el respaldo adicional según el protocolo privado. No añadir enlaces privados, credenciales ni paquetes al repositorio.

**Siguiente tarea de DOTJOS**. Comprobar los dos enlaces de CI y repetir de forma independiente las dos carreras y los 282 rechazos sobre `940a0b1`. Registrar el dictamen en #202. SCREEN debe mantener bloqueada la indicación en vivo y conciliar la segunda copia por SHA-256 mediante el mecanismo central ya existente. No fusionar.
