# EMU-DJAV-003 · Dispatcher multimotor WASM

**DOTJAV · 2026-12-14 CET · candidato para revisión.** Parte de [#226](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/226) `de12679d67887b9d8a805f163d16b93bd5c0af0a`. Respeta [el registro #224](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/224) y [las fuentes/licencias y pines de #225](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/225). No cambia el backend nativo, workflows, permisos, firmware, hardware ni el registro de agentes. No acredita PCM24 del backend WASM ni repite la entrega nativa #227.

## Original recuperado y verificado

`FM1-EMULATOR-LAB-EMU-DJ-001-r1.zip`, 20.146 bytes, SHA-256 `73f9b1ed91a4ce65b159c7293562f3332fbc28563c0a5d28fb17c362737879f1`. Relectura desde la Biblioteca privada, CRC y 12/12 entradas del manifiesto verificados. Subido al destino privado de adaptadores en Dropbox y recuperado desde allí: comparación byte por byte, SHA-256 y CRC coincidentes. No se recompuso ni se sustituyó el ZIP. La Biblioteca de este operador no expone la ruta canónica del almacén: la recuperación desde la Biblioteca privada verifica el ejemplar de entrega, no prueba su presencia en esa carpeta canónica. Dropbox: HASH_VERIFIED; ubicación canónica: BLOCKED_ACCESS. No publicar links de descarga, rutas, SDK ni binarios.

## Arquitectura

- `lab_contract.py` conserva la API v1 y el planning sin ejecución. Los pines de identidad de #226 no cambian. Amplía las capacidades reales de WASM y admite eventos de botón, tecla y encoder **solo** para perfiles WASM. Mantiene Note On/Off, orden explícito, cuotas y rechazo de capacidades físicas/SysEx crudo. No añade un destino de conocimiento CHO.
- `lab_dispatch.py` delega solo perfiles WASM al adaptador `lab_wasm.py`. Cada ejecución requiere `--trusted-lab`, entradas locales fijadas por hash y raíz nueva. El APP_WASM es a la vez motor y sujeto; los perfiles Workbench, SLOOP y Felucca reutilizan el `headless.mjs` del ZIP original. Pocket ejecuta la FWSC V15 intacta dentro de su emulador de chip WASM, con intérprete y un import JIT que abortaría si se invocase. No usa HTML, navegador, interfaz, servidor, escucha RPC ni dispositivos físicos.
- El worker valida pines, limita CPU/AS/archivo/descriptores y aplica tiempo de pared de 40 s. Node tiene permisos de lectura para archivos de sesión y escritura para artefactos; se eliminan insumos temporales al finalizar. Los tres HOST_WASM no tienen imports. Esto **no** constituye una certificación de filesystem/red o aislamiento entre usuarios cloud. No incluye montaje de dispositivos ni tráfico externo; adquisición fuera del runtime. Los cuatro procesos concurrentes son una prueba funcional de independencia bajo un solo usuario.
- La captura devuelve RGB565LE nativo, PCM flotante estéreo LE (consumo nominal 44.100 Hz, no medición de reloj físico), hashes, tamaños, tiempos de despacho e informe de flash. En Pocket la restauración usa el ABI de deltas de sector de 4.096 bytes; rechaza una copia si el emulador reporta escritura en curso. Los límites de una capacidad no se imputan a otro motor ni al backend USB. Una orden de panel/MIDI se marca DISPATCHED, no éxito funcional por sí sola; los efectos los evalúa la batería A/B.

## Ejecución reproducible

Linux x86_64, Python 3.12.16, Node 24.24.0, util-linux prlimit. Requiere el kit original verificado y los binarios locales fijados en las fichas anteriores. Al recompilar el Workbench desde `m-vave/fm1_open@4c7496daac04a95ff10d1afdcc8f9ead2dbabc41` con el script original y WASI SDK 27, el SHA del reactor volvió a coincidir: `a62ea3c162750815e8b18b5760ba24c4b5e12fdcd690ce69c038c3c76f3c9b80`. Los FWSC y los WASM comunitarios se obtienen autorizadamente por separado y no se adjuntan.

~~~sh
python3 lab_contract.py example workbench-v14 > request.json
python3 lab_dispatch.py request.json --root /ruta/nueva-wb --trusted-lab \
  --engine /ruta/official.wasm --kit /ruta/FM1-EMULATOR-LAB-EMU-DJ-001-r1.zip

python3 lab_contract.py example pocket-v15 > pocket.json
python3 lab_dispatch.py pocket.json --root /ruta/nueva-pocket --trusted-lab \
  --engine /ruta/fm1_web.wasm --firmware /ruta/FM-1_015.fwsc
~~~

El ejemplo es una captura mínima. Para reproducir las comprobaciones con controles, usar:

~~~sh
python3 test_wasm_integration.py --root /ruta/aceptacion-nueva \
  --kit /ruta/FM1-EMULATOR-LAB-EMU-DJ-001-r1.zip --v15 /ruta/FM-1_015.fwsc \
  --workbench-v14 /ruta/official.wasm --sloop-wasm /ruta/sloop.wasm \
  --felucca-wasm /ruta/felucca.wasm --pocket-v15 /ruta/fm1_web.wasm
python3 -m unittest -q test_lab_contract test_lab_dispatch test_wasm_integration \
  test_acquire test_pcm_capture test_verify_pcm24
~~~

## Resultados y límites

- Cuatro perfiles con arranque observado, LCD RGB565 de 115.200 bytes y PCM digital. Tres **HOST_WASM** a 145.536 frames en la prueba de 3,3 s; **FULL_SYSTEM_WASM** Pocket/V15 a 138.496 frames, sin rellenar el arranque sin audio. Botón FX y encoder mostraron cambios de LCD en controles separados; tecla y MIDI elevaron el pico frente al control; Note Off difirió del control de nota sostenida. Esos controles no miden latencia física ni USB.
- Cuatro procesos simultáneos por perfil: un proceso recibió notas y sus tres pares conservaron LCD, PCM y flash iguales al control en reposo ejecutado antes. La flash virtual se restauró byte a byte; los guiones escritos en los tres HOST_WASM alteraron su flash privada, y en Pocket se restauró el cambio que produce el arranque stock. No se certifica persistencia semántica entre versiones, formatos ni equipos.
- **Regresión:** 61 pruebas unitarias, también bajo Python `-O`, más aceptación real y dos entradas CLI. Los artefactos de señal y las imágenes son resultados temporales locales, no parte del commit. Se publican solo hashes y métricas en [emu-djav-003-evidence.json](emu-djav-003-evidence.json).
- **Incidencias resueltas:** primer preflight HOST_WASM rechazó una constante de hash de módulo mal transcrita; se corrigió contrastándola con el manifiesto original. En Pocket la API rechazó una imagen plana de 1 MiB; se verificó en la fuente que espera registros de sector con offset y se incorporó el codificador. El primer escenario de guardado corto de Felucca no alteró flash; el fixture que selecciona SAVE y confirma con OCT+ sí queda separado y registrado. No se ocultaron ni usaron esos fallos como pruebas aprobadas.
- Leer PCM aquí **no** equivale a emular USB Audio; el MIDI Pocket de este dispatcher entra por UART DIN virtual. Faltan, fuera del contrato probado, USB/BLE/Wi-Fi, compatibilidad genérica de firmwares, equivalencia analógica, filesystem/red multiusuario y despliegue cloud. No declarar CI remoto ni fusión solo por estas pruebas.

El cambio se propone apilado sobre la rama de #226 para que Dirección vea únicamente el delta WASM. El resultado previo #225 se conserva como evidencia separada. No fusionar por este candidato.
