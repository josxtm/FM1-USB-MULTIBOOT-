# Cambios

## Sin publicar — 2026-12-03 UTC

- Añadido prototipo aislado de intercambio, consenso conservador, evaluación y pruebas sintéticas. No modifica v2.77 ni integra modelos.

## Fase 2 — 2026-12-03 UTC

- Sincronizada la evidencia de Dot hasta d0bbd0d sin modificar su rama.
- Eventos con identidad de modelo y finales separados; importación simétrica y evaluación con tolerancia MIREX opcional.
- Consenso con abstención ante coincidencias ambiguas, doble familia, tiempos sin evidencia y discrepancias de octava; conserva entradas originales.
- Interfaces para Basic Pitch ONNX y Dettato; seis backends declaran bloqueo explícito. Sin inferencia real ejecutada.
- Puerta de regresión por caso, esquema de eventos, prueba comparativa con mir_eval y workflow específico.

## Fase 3 — 2026-12-03 UTC

- Ejecución WAV con Basic Pitch ONNX, empaquetado atómico sin sobrescritura y exportaciones originales; evaluación reproducible de dos anotadores de Vocadito con mir_eval.
- Sincronización de documentación Dot hasta 55a8586. Inferencia real del maestro y Dettato pendientes.
- Ejecutado Dettato 2.0.1 con pesos locales verificados; combinación conservadora de ambas salidas WAV sin reemplazar el motor de referencia.

## Fase 4 — 2026-12-03 UTC

- Ensayo FluidSynth de desarrollo contra MIDI conocido, comparación de motores y contraste con mir_eval; resultado sintético no extrapolable.
- Exportación MIDI multipista y procedencia de programa, velocidad y final. Inspector de ZIP privado y prueba sintética aislada.
- Procesamiento experimental por bloques y puerta por identidad; la paridad de bloques falló y no se promueve.

## Fase 5 — 2026-12-03 UTC

- Corregida la pertenencia a bloques en la rejilla de muestras, con controles de bordes a cuatro tasas; la paridad musical sigue fallando.
- Añadidos diagnósticos de diferencias por evento y paquete reproducible de herramientas públicas para transferencia privada, sin maestro ni parche aplicado.

## Fase 6 — 2026-12-03 UTC

- Prototipo opt-in de rejilla y activaciones Basic Pitch con una sola decodificación global; paridad exacta en dos WAV de prueba, sin promoción ni mejora de precisión afirmada.
- Reutilización de instancia ONNX y comprobador de procedencia para futuras calibraciones; selección automática permanece deshabilitada.

## Fase 7 — 2026-12-03 UTC

- Lectura progresiva optativa para WAV 22.050 Hz con rejilla y decodificación global; pruebas de paridad y mediciones de proceso separadas. Sin promoción para producción.
- Herramienta reproducible para medir huella de eventos, CPU, RSS y almacenamiento de activaciones. Otras tasas y memoria acotada siguen pendientes.

## Fase 8 — 2026-12-03 UTC

- Añadida observación optativa de picos y máscaras del decoder Python y control de percusión Groove con referencia MIDI; sin corrección automática.
- Separadas las categorías de percusión y eventos sin rol de percusión en el consenso.
- Implementados transportes independientes experimentales FMP2/2 y FVS1 a partir de los nuevos vectores documentales de Dot.
- Política experimental optativa BP-ONSET-OWNER sobre procedencia suministrada: controles sintéticos, sin conexión al transcriptor ni aceptación musical.
- Incorporadas evidencias de calibración de Dot hasta `496f60a`; selección automática permanece bloqueada.

### 2026-12-04 UTC — Phase 9 experimental transfer

- Track ordered last-owner attack writes and independent Melodia attempts, including discarded candidates; preserve stock output.
- Add experimental FMP2 PCM/WAV and bounded FVS1 stage controls, with fail-closed binding. Complex PCM hash mismatch and independent validation remain open; no experimental correction enabled.

### 2026-12-04 UTC — Phase 10 FMP2-GRID-ORDER-68

- Compose FMP2 envelope on the original 10 ms grid before sample interpolation; verify eight complete PCM hashes, including off-grid gates.

- Add an opt-in ONNX owner trace/proposal runner and emitted-end activation diagnostics, with note-field preservation and no overwrite. Fetch the exact public Vibez revision with SHA-verified demo; native benchmark remains blocked.

### 2026-12-04 UTC — Phase 11

- Quarantine raw detections outside physical WAV support before musical exports and consensus, retaining diagnostic raw values and reasons; constrain MIDI boundary quantization.

- Add opt-in FMP2/FVS1 whole-note synthetic rendering with authenticated-association gates and exact base fallback; verify 14 published PCM hashes.

- Add fail-closed WAV-to-CSV outcome classifier requiring an independent completion record and event count.

- Add opt-in PHASE-COH-RELEASE-79 proposal diagnostics and five transferred synthetic controls; source corroboration is required and stock events are untouched.

### 2026-12-04 UTC — interrupted-turn recovery

- Synchronize Dot's replay contracts and prepare a hash-verified local Neon Skyline runner from the transferred source and lock blocks.

- Validate finite IEEE float WAV inputs without clipping; reproduce all six frozen Neon source renders twice with the transferred offline controller.

- Add provenance-checked Neon command-reference evaluation and preserve baseline provenance in hybrid-combination reports; record the local Basic Pitch diagnostic and unresolved two-event difference.

- Reproduce the frozen Neon comparison locally: Dettato tonal counts match Dot; the hybrid abstains and retains Basic Pitch exactly. No global selection or acoustic-accuracy claim.

### 2026-12-04 UTC — Phase 13 MIDI tick admission

- Abstain per unrepresentable MIDI event after tick quantization, preserving original JSON/CSV and other playable notes.

- Validate ordinary RIFF chunk lengths, padding, format and frame alignment before audio decoding; reject malformed data extents and preserve native float samples.

- Independently validate Neon archive events and quarantines before role filtering, preserve hybrid baseline quarantine and report all emissions alongside tonal metrics.

- Restore original unnormalized PHASE pitch projection and sample-grid centers; add transferred gain controls.

- Capture the actual Basic Pitch model-input PCM and preprocessing provenance; add explicit offline polyphase diagnostic and reproduce Neon 144/146 discrepancy without changing defaults.

- Add an isolated Dettato RAW/REPAIR/GROUPED observer with source pins, exact stock comparison and verified stage identity links; reproduce the Neon stage loss/recovery matrix.

- Add a diagnostic-only review contract for separately recorded recovery, end restoration and split proposals with provenance and conflict abstention; never modify baseline automatically.

- Add a scoped frozen-reference Tectonic evaluator and record local Basic Pitch, Dettato and abstaining hybrid results with rendering and partial-reference limitations.

### 2026-12-04 UTC — Phase 14 MIDI overlap

- Abstain per same-pitch/same-channel overlapping notes after quantization, retaining JSON/CSV and unrelated MIDI; cap playback groups before ambiguous channel reuse.

- Compare Dettato stock output as an exact raw/valid/quarantined partition instead of treating filtered-out raw events as an observer failure.

### 2026-12-05 UTC — expanded Phase 14

- Bind Dettato raw/valid/quarantine comparison to independently checked physical WAV metadata and hash.

- Independently validate JSON/CSV/MIDI/provenance consistency and report MIDI abstention counts; protect ambiguous same-channel cross-track boundary ordering.

2026-12-05 UTC — Añadidos manifiestos de realización externamente fijados, revisión atómica de propuestas e inspección numérica opt-in ONNX. Sin activación automática de correcciones ni selección de motor.

2026-12-05 UTC — Sincronizados cortes científicos 203–205; revisadas atómicamente las 11 pruebas 202, reproducida la discrepancia ONNX por lote y evaluadas identidades Neon fuera de cuarentena. Sin corrección musical activada.

2026-12-05 UTC — Fase 15: publicación de candidatas de CI fijadas, instalación local ONNX offline con limitación de dependencia declarada, corrección Path para pretty_midi 0.2.10, vinculación explícita de testigos y ensayo diagnóstico de larga duración. Sin recuperación musical automática.
