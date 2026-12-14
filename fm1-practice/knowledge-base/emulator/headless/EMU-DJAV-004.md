# EMU-DJAV-004 · Relectura independiente de recibos WASM

**DOTJAV · 2026-12-14 CET · [EMU-SYNC-004](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/226#issuecomment-7683730644)**. Rama nueva desde [#228](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/228) `f6206a2383f9b042a4225630367489bd4bfbf1a0`. Contraste de interfaz con [#229](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/229) `36ce168056372541a617f70a419a45ee482d95ec`. Los dos archivos compartidos `lab_contract.py` y `lab_dispatch.py` y los adaptadores `lab_wasm.py` y `wasm_worker.mjs` son byte-idénticos a #228. CODEXJOS es el único editor de la convergencia. No fusionar por este candidato.

## Qué añade

`lab_wasm_verify.py` reabre un recibo exitoso en modo **solo lectura**. No arranca motores, no crea archivos, no utiliza el kit y no decide acceso a entradas externas. Revalida el contrato y el SHA de la solicitud, modo, perfil, pines de motor/sujeto/kit, estado, reloj y cuotas. Solo admite el nombre y geometría previstos para RGB565LE y PCM estéreo f32le de **tap digital**. Recalcula SHA, longitud, uniformidad LCD, recuento y pico de PCM; rechaza NaN/Inf, rutas no previstas, symlinks finales, FIFO, JSON duplicado, entradas sobrantes y cuotas. Verifica tipos, orden y reloj registrado de eventos, y cruza el resumen de arranque con los artefactos disponibles.

- Resultado `RECEIPT_VERIFIED` significa relectura estructural/de bytes, no una nueva ejecución. El arranque, la inyección de eventos y el round-trip de flash se cotejan como registros del productor. No hay instantánea cruda de flash en el recibo y no se presenta como revalidada desde disco.
- Con pin independiente del recibo, se comprueba su anclaje por SHA-256. Sin pin, el resultado se etiqueta `UNANCHORED_LOCAL_INTEGRITY`: cambiar conjuntamente un artefacto y su hash puede conservar coherencia. Tampoco un SHA constituye una firma o una prueba de origen físico.
- Los controles de ruta y formato son parte de un flujo privado y de un solo usuario. No sustituyen aislamiento entre usuarios, control de permisos del sistema completo ni compartición autorizada.

## Interfaz lista para CODEXJOS

```python
from lab_wasm_verify import verify_wasm_receipt
# Solo dentro de --verify-only y después de plan(request) en el dispatcher común:
if planned["mode"] in ("HOST_WASM", "FULL_SYSTEM_WASM"):
    result = verify_wasm_receipt(root, request, expected_receipt_sha256=pin_externo)
else:
    result = verify_receipt(root, request)  # Mantener sin cambios la ruta nativa de #229.
```

`pin_externo=None` es válido y conserva advertencia de integridad no anclada. Capturar `ValueError` y `OSError` con salida no cero. Para la CLI unificada, aceptar retorno 0 de `RECEIPT_VERIFIED` **solo** en `--verify-only` WASM; conservar `CAPTURE_VERIFIED` para el nativo y para una captura normal. No pasar `--kit` ni cargar motor durante una relectura. `--kit` sigue requerido para ejecutar HOST_WASM; Pocket requiere motor WASM y FWSC autorizados. No reutilizar la rutina nativa de #229, que exige `FULL_SYSTEM` y su propio `request.json`/manifest. Este delta no demuestra una ejecución del dispatcher convergido ni reemplaza sus regresiones nativas.

Equivalente independiente para revisar un resultado real:

```sh
python3 lab_wasm_verify.py request.json --root /directorio/del/recibo \
  --receipt-sha256 SHA256_DEL_RECIBO_OBTENIDO_POR_CANAL_INDEPENDIENTE
```

## Validación reproducible

Linux x86_64, Python 3.12.16, Node 24.24.0, lib de sistema util-linux. Se reutilizó sin reconstruir el kit DJ001 exacto; SHA y CRC comprobados. Se volvieron a adquirir los WASM comunitarios por revisiones fijadas y a construir Workbench en Linux con WASI SDK 27, con el SHA esperado. Los hashes de binario/sujeto son los de #228; no se adjuntan binarios, instantáneas ni capturas.

```sh
python3 -m unittest -q test_lab_wasm_verify test_wasm_integration test_lab_contract \
  test_lab_dispatch test_acquire test_pcm_capture test_verify_pcm24
parent=$(readlink /proc/self/ns/net)
unshare -Urn python3 wasm_verify_matrix.py --root /directorio/nuevo \
  --parent-network-ns "$parent" --kit /ruta/DJ001-original.zip \
  --v15 /ruta/FM-1_015.fwsc --workbench-v14 /ruta/official.wasm \
  --sloop-wasm /ruta/sloop.wasm --felucca-wasm /ruta/felucca.wasm \
  --pocket-v15 /ruta/fm1_web.wasm
```

La matriz vuelve a leer los resultados desde disco y compara sus picos con un control sin nota. En cada perfil: un control inicial, cuatro procesos concurrentes (solo uno recibe el guion) y relectura del resultado activo por la CLI. Los tres pares sin eventos conservan los hashes del control. En el mismo namespace donde se ejecutaron los WASM se observó solo `lo`, sin rutas IPv4 o IPv6 útiles; conexión UDP fuera de loopback rechazada (errno 101/99 en los controles); el proceso Node con permisos acotados no leyó ni escribió un archivo sintético de un directorio hermano. No se inició un servicio de red. Esto no acredita aislamiento multiusuario completo ni se extrapola al backend nativo #229.

| Perfil | Modo | Recibo y dos artefactos | Procesos concurrentes | Frames PCM del tap |
|---|---|---|---:|---:|
| Workbench V14 | HOST_WASM | PASS | 4 | 145.536 |
| SLOOP | HOST_WASM | PASS | 4 | 145.536 |
| Felucca | HOST_WASM | PASS | 4 | 145.536 |
| Pocket/V15 | FULL_SYSTEM_WASM | PASS | 4 | 138.496 |

Negativos reales: byte cambiado en copia de LCD rechazado; kit ausente `NOT_EXECUTED`; kit corrupto del mismo tamaño rechazado por SHA; evento SysEx no permitido rechazado antes de lanzar. El ensayo inicial de red no continuó porque el worker devolvió errno 99 para IPv6 sin dirección local; se registró ese rechazo junto con la comprobación previa de rutas y se volvió a ejecutar desde una raíz nueva, sin levantar interfaces.

Evidencia depurada: [emu-djav-004-matrix.json](emu-djav-004-matrix.json). No modificar la custodia asignada a DOTJOS, ni publicar rutas privadas, firmware, snapshots, PCM o imágenes. El siguiente paso es que CODEXJOS cablee el verificador únicamente para los modos WASM y ejecute la convergencia con ambas rutas, sin fusionar.

**Regresión confirmada:** 76 pruebas unitarias en normal y 76 en Python `-O` (misma batería, no se suman). Dos matrices reales en raíces nuevas, una normal y otra `-O`, produjeron el mismo JSON agregado byte a byte, incluidos los SHA de recibos, LCD y PCM. Este resultado corresponde al stack #228 y al relector de esta rama. El dispatcher convergido, los 14 escenarios nativos y el CI remoto no han sido ejecutados por DOTJAV.
