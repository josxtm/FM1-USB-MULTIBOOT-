# Transferencia privada de STAB-277-EMPTY-MASK

Este paquete no incluye maestro, inventario privado, motor, datos musicales ni parche ejecutable. La corrección aislada en `stability.py` expresa el contrato, no modifica v2.77. Una integración real sigue BLOCKED hasta obtener el código del motor y comprobar su contexto.

## Entradas que debe aportar el responsable del maestro

1. `FM1_MUSIC_INTELLIGENCE_v2.77_EXPERIMENTAL.zip`, 35.774.747 bytes, SHA-256 `1822767dcca512bde189b880ec78634f40265135751b583ab94462a820f74cf0`.
2. Inventario privado validado y lista JSON de rutas exactas; herramientas no publican su contenido.
3. Código autorizado que contiene `harmonic275.resolve` y ubicación exacta de la operación afectada.
4. 89 entradas y resultados congelados, controles de silencio, graves, percusión y polifonía, más el ejecutor privado; conservar las reservas sin ajuste.
5. Revisión de Dot sobre el parche específico y pruebas independientes de WAV→CSV, identidad de notas y ausencia de regresiones.

## Procedimiento privado

- Trabajar offline en una copia aislada; guardar el original en modo solo lectura. Verificar tamaño, SHA y CRC completo antes de inspeccionar. Ejecutar `python private_integrator.py MASTER.zip --inventory RUTAS.json`; requiere lista exacta y rechaza miembros inesperados. No extraer rutas inseguras.
- Revisar la línea real y transferir únicamente la lógica documentada por Dot: seleccionar pesos estrictamente > 0,05; si la selección está vacía abstenerse en esa etapa, sin reemplazar el máximo por cero; en caso contrario conservar el cálculo original. No cambiar umbrales, otras rutas ni salida CSV.
- Aplicar el cambio únicamente en una copia con un parche contextual que se haya revisado contra los hashes reales de entrada; aquí no se suministra un parche textual porque el código original no está disponible. Conservar manifest de rutas, hashes anteriores y posteriores y todo contenido sin modificar.
- Ejecutar batería desde el audio, comparar cada archivo e identidad de nota con el maestro, verificar WAV→CSV completo, reproducibilidad y CI; registrar PASS/FAIL/SKIPPED sin modificar la reserva ni inferir Note Off de fin audible. Si falta cualquier prueba o falla una comparación, NO promover candidata.
- Si todas las puertas se cumplen y se autoriza el lanzamiento, generar nueva versión con nombre distinto y sin sobrescribir; registrar huella, evidencias y rollback verificable. El original intacto es el punto de rollback.

El constructor de ensayo de `private_integrator.py` rechaza el maestro real y solo permite un componente sintético identificado. No crea una v2.78.

## Traspaso de ingeniería de fase 6 — no incorporado al maestro

Los componentes y pruebas siguientes fueron incorporados en el commit `22c0f07`; documentación de transferencia actualizada después de ese commit.

- **BP-GLOBAL-ACT-EXPERIMENTAL:** `activation_inference.py` SHA-256 `63cc023d0ce64554d3e09b974ea95bc3ebcd7441d416009ad56de442822d2cc7`; depende de `hybrid.py`, Basic Pitch 0.4.0, librosa, NumPy y ONNX Runtime. Entrada: WAV local y ruta de modelo local con SHA-256 comprobado; salida: eventos y metadatos de ventanas. Datos de voz y música no incluidos. Las activaciones temporales se eliminan al terminar; el audio y el decodificador siguen usando memoria global.
- **BP-REUSE:** `adapters.py` SHA-256 `2a04fbef888d25d32bc89498db06ae05ce8ac08f88886f80f20587c6f74162f2`. Una instancia carga el modelo una vez y devuelve el mismo contrato de eventos; no se garantiza seguridad de hilos.
- **CALIBRATION-PROVENANCE-GATE:** `calibration_gate.py` SHA-256 `f79e12b5876592a0856b03a54d7074576ecd7ea5bbe1e155504521cf2ca314a4`. Comprueba hashes y versiones, devuelve solo integridad, no habilita selección y no verifica independencia científica.
- Prueba pesada: establecer `FM1_BP_MODEL` y `FM1_BP_WAV` y ejecutar `python -m unittest discover -s fm1-music-analizer/hybrid/tests_heavy -v`; el modelo debe ser el ONNX 0.4.0 de SHA `2c3c1d144bfa61ad236e92e169c13535c880469a12a047d4e73451f2c059a0ec`. Ver instalación aislada en `RUN-ONNX.md`; compatibilidad real solo Linux x86/Python 3.12 en casos del QA. Rollback: no activar la ruta experimental y conservar la versión anterior del adaptador. No aplicar cambios al maestro sin evaluación y autorización de ChatGPT.

## Traspaso de ingeniería de fase 7 — experimental, no integrar por defecto

Componente introducido en el commit `5e77ee2`.

- **BP-STREAM-NATIVE-22050:** `activation_inference.py` SHA-256 `c0d05fcd3bb21d04e0d515c7e7ca1c87c38bb54c73e2a7f36a4a0ced0064f3a9`; requiere `hybrid.py`, Basic Pitch 0.4.0, NumPy, librosa, soundfile y ONNX Runtime. Entrada: WAV local mono/estéreo 22.050 Hz, ruta de modelo local y SHA del modelo; salida: eventos y metadatos de rejilla. Invocar `transcribe_global(wav, model, sha, audio_mode='stream-native')`. Otras tasas se rechazan; el modo `whole` conserva el comportamiento anterior con remuestreo de librosa. Sin acceso a Internet durante la inferencia por diseño, pero aislamiento de red de sistema no certificado.
- `benchmark_activation.py` SHA-256 `617cf6da60a24a7ce08a6da2b9a82130277c65afd607dbb90180b8eb3f39faf8`; Linux: `python benchmark_activation.py WAV --model MODELO --sha256 HASH --mode stream-native`. Prueba pesada: `FM1_BP_MODEL=MODELO FM1_BP_WAV=WAV python -m unittest discover -s fm1-music-analizer/hybrid/tests_heavy -v`. Modelo probado SHA `2c3c1d144bfa61ad236e92e169c13535c880469a12a047d4e73451f2c059a0ec`.
- Compatibilidad ensayada: Linux x86/Python 3.12; aún sin validación en Android, otros formatos, tasas o arquitecturas. Fallos antes de completar no producen exportación final; las activaciones están en un directorio temporal. La decodificación global no es memoria acotada. Integrar solo tras reserva independiente y revisión; rollback: usar `audio_mode='whole'` o la versión previa. No se prepara ni aplica parche al maestro privado.

### Solicitud de evidencia pendiente para Dot

Para FMP2 y VELOCITY-SHAPE se necesitan una especificación binaria versionada con orden de bytes, cabeceras, límites, compresión y forma de integridad; vectores sintéticos redistribuibles válidos e inválidos y sus salidas esperadas; y versiones/licencias de codificador y reproductor. Para BP-ONSET-OWNER se necesita el contrato y trazabilidad de picos descartados, propietario de máscara y vectores con reataques genuinos. Esta solicitud queda registrada aquí para el traspaso; no se ha enviado un mensaje externo ni se ha supuesto que los datos ya estén disponibles.

## Traspaso de ingeniería de fase 8 — experimental

Los componentes de este apartado se incorporaron en el commit `70e2e40`.

- **BP-TRACE-PY:** `bp_decoder_trace.py`, SHA-256 `f9d76902735c9ad793ad195322693f047dd6a8fa00000abac26e26c080f20193`. Basic Pitch Python 0.4.0, NumPy y SciPy; `trace_decoder(frames,onsets)` o `trace_wav(WAV,MODELO,SHA_MODELO)` devuelve activaciones y trazas en memoria. Compara hash exacto del código upstream y rechaza otro decodificador. No es seguro para uso simultáneo con otro trazador; no captura propietarios Melodia y no satisface aún el contrato de atribución de Dot. Los arrays pueden contener información privada; no publicarlos. Prueba: `python -m unittest discover -s fm1-music-analizer/hybrid/tests_heavy -p test_decoder_trace.py -v`. Solo Linux x86/Python 3.12 ensayado; rollback: no llamar al observador.
- **FMP2-TRANSPORT:** `fmp2.py`, SHA-256 `7fbc9c941c6bdab6668773a669a3c41f9153828874d770e6be196bbf47b5348a`; Python estándar, `decode_fmp2`, `encode_fmp2` y `decode_fvs1` con hashes de asociación explícitos. Vectores públicos matemáticos en `docs/SCIENTIFIC-TRANSFER-CONTRACTS.md`; prueba `python -m unittest discover -s fm1-music-analizer/hybrid/tests -p test_fmp2.py -v`. No aplica ganancia ni variación de forma, no reproduce sonido, no prueba misma voz/cadena, no recupera preset. No integrar por defecto; rollback: omitir módulo.
- **GROOVE-DEV:** manifiesto SHA-256 `5f31eb5e892faf6c8384d3460609c7bb2d0cf0c627d32f78785b171165f3c291`, herramienta `evaluate_groove.py` SHA-256 `e1f78b1cd475cfac8e37da86fbbcc564f0308e07705fd2f1cd31153e6ea974d0`. Requiere mir_eval y pretty_midi; datos CC BY 4.0 se obtienen separadamente según manifiesto y no se incluyen en la rama. Es una evaluación de desarrollo de batería, no una reserva ni una mejora de consenso. ChatGPT decide cualquier integración privada.

### BP-ONSET-OWNER — política sintética aislada, 2026-12-04 UTC

`bp_onset_owner.py` SHA-256 `e7e5f16acde848d43f470eb9a127cd5c3c9fc5124f45c721b5f7a0f93eb4442c`; prueba `tests/test_onset_owner.py` SHA-256 `9cd03cbdfd698d2c51e82885db6aa4887be73bfb1a51e7a4c242216f838c9ffd`. Depende de NumPy. Entrada: lista de notas y candidatos con propietario suministrado, y PCM mono normalizado a 16 kHz; salida: copia de notas con propuestas y registro de motivos. No modifica la entrada ni el final/altura. Se ejecuta explícitamente con `python -m unittest discover -s fm1-music-analizer/hybrid/tests -p test_onset_owner.py -v`.

Los controles sintéticos no certifican equivalencia con la traza Python real; `bp_decoder_trace.py` registra primer propietario observado mientras el contrato de Dot exige último propietario por celda y mayoría/empates. No conectar ni activar en el pipeline hasta demostrar esa equivalencia y una reserva independiente. Rollback: no invocar el proponente. Compatibilidad ensayada solo Linux x86/Python 3.12. La calibración diagnóstica TS `dc9e30a93c7077f983152b7717fe7cac830f28f4077c7d9bf52b55f2f8034ec9` se comprobó como procedencia únicamente y mantiene `selection_allowed=false`; no transferirla al modelo ONNX.

El recuperador selectivo de los dos miembros públicos de Groove es `fetch_groove_dev.py`, SHA-256 `4cc3296b494ecbac54328c4c22a37429861e26516f0b89e378f325d3bb631e31`, con `remotezip==0.12.3`; `python fm1-music-analizer/hybrid/fetch_groove_dev.py /ruta/nueva` descarga y comprueba hashes, sin incluir audio o MIDI en la rama. Evaluar con `evaluate_groove.py` y el manifiesto fijado. El ensayo pertenece a desarrollo; rollback: no utilizar sus salidas como reserva ni criterio de promoción.

Dot `496f60a` rechaza la transferencia de confianza de Dettato desde síntesis a mezclas reales; no habilitarla. Su verificación de identidad BP-ONSET-OWNER corresponde a TS y no certifica esta implementación Python. No integrar automáticamente en el maestro.

### 2026-12-04 UTC — Phase 9 experimental transfer, not approved for master

- BP trace, commit `09c7529`: `bp_decoder_trace.py`, SHA-256 `ba45f8e645ba5d0b705a51e3dacf31e592a0c0f5b94a66eec7bbf67516f4b4b8`; requires Basic Pitch Python 0.4.0 with source hash checked by the module, NumPy and SciPy. Input: in-memory frame/onset matrices; output: unchanged stock notes plus attack and Melodia write ledgers. Reproduce with `python -m unittest discover -s fm1-music-analizer/hybrid/tests_heavy -p test_decoder_trace.py -v`. Four synthetic tests PASS. Logs scale with writes; no independent correction test. Diagnostic only: do not activate or transplant into the private master.
- FMP2 renderer: `fmp2_render.py`, SHA-256 `1f3cb616558a57b98728038fd7e339e9eef3073d111072a93efb4667d31f7ee6`; requires NumPy and existing `fmp2.py`. Input: six validated FMP2 arrays and pitch/gate; output: 16 kHz PCM16 or WAV bytes. FVS1 stage function requires explicit verified chain and v80 base; no whole-note FVS1 renderer. Test: `python -m unittest discover -s fm1-music-analizer/hybrid/tests -p test_fmp2_render.py -v`. Three exact base PCM hashes and eight synthetic stage controls PASS; complex full-buffer byte match FAIL and ≤1 LSB SKIPPED. Zero-phase approximation, not FM preset recovery. Do not integrate until these gaps and independent validation are resolved. Rollback: leave this optional module unimported or remove it from an isolated integration copy; retain original master unchanged.

Follow-up: the Melodia ledger also records `discard_reason` for attempts at or below minimum duration. Updated `bp_decoder_trace.py` SHA-256: `252c4e7faa6b470086a24dc1283078cf3dfa6086281d0b4179d98ae6c6611c84`; four decoder trace tests PASS again. The earlier hash identifies the `09c7529` snapshot only.

### 2026-12-04 UTC — FMP2-GRID-ORDER-68

`fmp2_render.py` SHA-256 `8c8efa5125db04e4a0184c4f44a8468536d8cd79c2ffa913dab4688910e8f520`; dependencies NumPy and `fmp2.py`. Compose six decoded tables on 10 ms anchors before interpolation to 16 kHz; input six decoded matrices, MIDI pitch and gate; output PCM16 bytes and gain metadata, optionally WAV with `pcm16_wav`. `python -m unittest discover -s fm1-music-analizer/hybrid/tests -p test_fmp2_render.py -v`: eight published synthetic PCM hashes PASS (256,000 samples) and eight stage controls PASS. Numerical renderer only; zero synthetic phase, no physical instrument claims, no full-note FVS1, no private-master integration. Integration into an isolated copy requires matching the FMP2 format and this contract; rollback by removing the optional module from that copy and restoring the original backup. The earlier mismatch report and older file hash describe the superseded renderer.

### 2026-12-04 UTC — ONNX owner runner and Neon source recovery

- `run_onset_owner.py` SHA-256 `f129a65b83c5b48161d2fb63e1dc03a5f346fe31703d7c9a8b0aa11ea62610b0`; dependencies: Basic Pitch 0.4.0 ONNX, matching SHA-pinned model, NumPy/SciPy/librosa, `bp_decoder_trace.py` and `bp_onset_owner.py`. Run `python fm1-music-analizer/hybrid/run_onset_owner.py INPUT.wav --model MODEL.onnx --sha256 MODEL_SHA256 --out NEW_LOCAL.json`. Output includes stock and proposal, candidate decisions and original frame activations around emitted ends, with unknown acoustic end/Note Off kept null. The command refuses to overwrite an existing output; the diagnostic can consume considerable memory and results may contain sensitive note data. Local Groove 5 events unchanged; four heavy trace tests PASS. Offline after models/dependencies are installed; no master integration approved. Rollback: remove the optional runner from the integration copy, leaving the original untouched.
- `fetch_vibez_neon.py` SHA-256 `469295577d4ad4d3750c8d96129353411d1522a44387c8dc711bf91c820b5b7a`; requires Git/network, destination must not exist. Fetches the pinned GPL-3.0-or-later project and verifies demo SHA; no rendering, reference generation or master integration. `python fm1-music-analizer/hybrid/fetch_vibez_neon.py NEW_DIRECTORY` PASS on this host. Native 48 kHz float stereo render and 123 frozen tonal gates are BLOCKED pending Rust 1.94.0, exact driver and Dot's reference manifest. No substitution of absent drum kit is allowed.

Follow-up runner SHA-256 `8fdc13fd50540401c59f08d6ed0ab0ca9515e7bc7cc543d6960ceea1c3144830`: output now includes all onset candidate decisions and Melodia attempts; opt-in `--include-ledgers` additionally saves the full ordered attack and Melodia writes locally. On the same Groove WAV the real ONNX run exported 10 candidate diagnostics, 16 Melodia attempts and 1,525 Melodia writes, with all five stock events unchanged. The output may be very large and sensitive; do not publish private diagnostics. The earlier runner hash identifies commit `acab4b2`.

### 2026-12-04 UTC — RAW-END-OUTSIDE-AUDIO-72 (pipeline-only gate)

Files/SHA-256: `pipeline.py` `644697598ad2bb929fbfb60b58161d6c98bc437824371e20766f32c237074887`; `adapters.py` `f000bdd6ae0f929331df697c56bd3ddb250762bcbb56e1dc9e6a464ca8c572c0`; `midi_export.py` `c35d24fd1c47e107ea5bd47000b55d55115157f9111385e91e8dbb4a72b0492b`; test `tests/test_audio_support.py` `5b78aa3edcf5558c53818808e1a41d297098ad5a7c9c4c79aa89c8cf31e177e8`. Dependencies: existing Python/pretty_midi pipeline and validated PCM WAV. Input raw events and frame-count/sample-rate; output in-support musical events plus diagnostic rejected raw records; no inferred Note Off. Test `python -m unittest discover -s fm1-music-analizer/hybrid/tests -p test_audio_support.py -v` PASS, including Dot's stub. MIDI tick quantization may make a boundary end earlier by at most a tick; an unrepresentably short note fails the export. This does not certify external callers that bypass the main pipeline. Integrate only as a reviewed complete change into a copy with the master-specific contracts and private regression suite; rollback by restoring all three prior files from the original backup. No private master modified.
