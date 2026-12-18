# Estado híbrido

2026-12-03 UTC. Base Dot f2848d8: la recuperación aditiva falló no regresión; el fin audible y Note Off son referencias diferentes. El HTML privado no contiene el motor v2.77. El maestro privado no está disponible: no se ha verificado su SHA ni modificado. No hay resultados de motores nuevos. No se autoriza una versión maestra.

`hybrid.py` define eventos con campos desconocidos, cargador JSON normalizado, consenso experimental y métricas de emparejamiento máximo por altura e inicio, opcionalmente final. Pruebas: `python -m unittest discover -s fm1-music-analizer/hybrid/tests -v` desde raíz. Python estándar, sin instalaciones ni red. El consenso es codicioso y depende del orden de anclaje; no se ha validado en música. El evaluador no implementa mir_eval, métricas instrumentales ni evaluación de recursos. Alternativas de Dot: external-intelligence-v1.0.md.

## Fase 2 — 2026-12-03 UTC

Base documental sincronizada d0bbd0d. Dot encontró regresión de nota completa y pérdida de ataques en el consenso anterior, y falsos al añadir propuestas estables. Ninguna regla de consenso está aprobada para integrar en el maestro.

Se exige identidad de familia, modelo y revisión, y se abstiene ante eventos de una misma familia o modelo, cadenas ambiguas y posibles reataques. El coordinador conserva las entradas. Detecta discrepancias de octava sin decidir cuál es correcta. Cuando los tiempos difieren, exige evidencia espectral declarada y confianza comparable con identificador de calibración; esos campos son suministrados por quien ejecuta, no verificados acústicamente aquí. No se deduce independencia de modelos por sus nombres: el proveedor debe asignar familias correctas.

Adaptadores `adapters.py`: Basic Pitch Python requiere modelo ONNX local y paquete; Dettato requiere instancia ya inicializada. Sin pesos ni dependencias locales de motores, inferencia real SKIPPED. TS/WASM, FM1, YourMT3+, MR-MT3, Demucs y ZFTurbo están BLOCKED explícitamente: no son adaptadores funcionales todavía. Los separadores deben entregar pistas de audio, no notas. Revisar licencias y versiones antes de instalar pesos. El workflow ligero solo instala mir_eval y jsonschema; no descarga modelos ni datos protegidos.

`V278-INTEGRATION.md` describe requisitos de transferencia. La puerta de regresión por caso es una condición necesaria, no certificación. No se han ejecutado ensayos de audio ni validado precisión, regresión musical, perfiles de dispositivo o uso offline con motores.

## Fase 3 — ejecución WAV

El pipeline ejecuta Basic Pitch ONNX real sobre WAV PCM y conserva eventos originales en ZIP con CSV, JSON, MIDI, consenso y metadatos. Un solo motor implica abstención del consenso, nunca borrado de la salida. Los resultados de la voz real y silencio se detallan en QA-REPORT.md y BENCHMARK-RESULTS.json; son diagnósticos, no prueba de mejora ni aceptación. `RUN-ONNX.md` describe instalación y límites. No se ejecutó Dettato, ni hay un integrador funcional del maestro privado. No se calibra confianza ni se aplican transposiciones.

Dettato 2.0.1 también se ejecutó sobre el mismo WAV y el combinador real conserva ambos resultados, usa una salida de referencia intacta y registra abstenciones. No se ha certificado mejora de consenso. La carga de los cuatro modelos exige manifiesto local comprobado; no se publican pesos. Véanse resultados por anotador en QA-REPORT.md.

## Fase 4 — estado

El banco FluidSynth de desarrollo y el comparador se han ejecutado; el consenso no supera a las rutas originales. MIDI conserva el programa GM predicho por Dettato, velocidades suministradas y Note Off si existe, marcando por evento en `midi-provenance.json` los valores predeterminados y finales de reproducción. Esto no valida las etiquetas del modelo. Los tres planes de perfiles son experimentales: BALANCED no realiza selección automática y MAX conserva su baseline. La ejecución por bloques presentó diferencias frente a la ejecución completa y no es una ruta aceptada. El inspector privado exige hash y lista exacta; el constructor se restringe a fixture sintético, sin integración real v2.78. Ver QA-REPORT.md.

## Fase 5 — 2026-12-03 UTC

Corregida propiedad de eventos en límites fraccionarios según el traspaso de Dot `91a5b6d`. La prueba de bordes sintéticos pasa, pero la comparación de audio largo sigue FAIL por discrepancias dentro y lejos de bordes. `diagnose_blocks.py` ayuda a enumerarlas; no se atribuye causa sin evidencia. El proceso por bloques permanece experimental y no se activa por defecto. Baseline seleccionable manualmente conserva Dettato o Basic Pitch; selección automática y consenso con ventaja probada permanecen BLOCKED. El paquete de transferencia privada contiene solo código público e instrucciones; no incluye maestro, inventario ni parche textual no revisado.

## Fase 6 — activaciones alineadas

Nueva ruta opt-in de Basic Pitch con ventanas de la rejilla original y decodificación global, descrita en QA-REPORT.md. En un audio sintético largo y uno vocal resampleado reprodujo exactamente la salida completa; conserva la precisión y limitaciones de Basic Pitch. No es streaming completo, no demuestra reducción de RAM ni se activa por defecto. El adaptador reutiliza la instancia del modelo por objeto. `calibration_gate.py` verifica integridad de procedencia solamente; no habilita selección ni certifica independencia o calibración de Dot.

## Fase 7 — lectura progresiva nativa

`activation_inference.transcribe_global(..., audio_mode='stream-native')` evita cargar el WAV completo cuando es mono o estéreo a 22.050 Hz. Conserva los eventos en las pruebas limitadas de QA, con menor RSS en dos mediciones de una ejecución; todavía usa activaciones y decodificación globales. Rechaza otras tasas para no introducir remuestreo por ventanas no validado. Continúa opt-in, no es memoria acotada ni demuestra mejora musical. `benchmark_activation.py` ejecuta un modo por proceso y registra hash, CPU, RSS y espacio de activaciones. La validación en música electrónica real y la calibración permanecen pendientes.

## Fase 8 — diagnóstico de precisión

Se incorporó el contrato documental de Dot `70b306c` sin modificar su rama. `bp_decoder_trace.py` proporciona observación opt-in del decoder Python fijado; todavía no reproduce toda la semántica de propietario exigida por Dot; existe una política sintética aislada, no conectada al pipeline ni aprobada para corregir ataques. FMP2/FVS1 tienen transporte experimental independiente y pruebas sintéticas, sin reproductor ni aprobación para aplicar suplementos. `GROOVE-DEV-MANIFEST.json` documenta un control de percusión real con MIDI y licencia CC BY 4.0; la evaluación no es una mezcla musical ni una reserva. El híbrido no ha demostrado ganancia ni alcanzado criterios de aceptación; el cotejo de percusión con eventos tonales está separado.

2026-12-04 UTC: Dot `1a7e9ba` publicó calibración diagnóstica que permanece bloqueada para selección. Sus resultados TS no se trasladan a Python ONNX. La política de ataques aislada no tiene reserva independiente ni trazas Python certificadas.

Dot `496f60a` confirmó la pérdida de calibración de Dettato al pasar de síntesis a mezclas reales: la selección basada en ese calibrador sigue bloqueada. El proponente Python de ataques permanece aislado, sin equivalencia certificada con la traza TS ni reserva propia.

### 2026-12-04 UTC — Phase 9 diagnostic trace

PASS: Basic Pitch 0.4.0 attack last-writer map and ordered attack/Melodia diagnostic ledgers; four transferred Melodia vectors (641 writes total) preserve stock notes. Four opt-in decoder trace tests pass. The Groove development excerpt also retained the same five stock notes. BLOCKED: independent onset-correction evaluation and the Dot ONNX 413→416 reproduction require the original authorized inputs; this diagnostic remains disabled and is not an approved musical improvement. Logs are held in memory and can be large.

### 2026-12-04 UTC — Phase 9 FMP2 experimental renderer

PASS: synthetic base renderer, WAV round trip and eight FVS1 stage controls, with invalid binding falling back to the base. The complex reference is not byte-identical; its per-sample tolerance remains unverified without reference PCM. FVS1 is not applied across a complete note, since transitions and harmonics 13–16 are unspecified. These components remain experimental, software-only and not enabled by default. Next: obtain the independent reference PCM and authorized onset inputs through Dot's documented handoff, verify tolerances and per-note regression, then assess independent electronic references without tuning on holdout.

### 2026-12-04 UTC — Phase 10 grid correction

PASS: FMP2-GRID-ORDER-68 eight PCM hashes and 256,000 synthetic samples; previous complex byte mismatch resolved. FVS1 full-note rendering remains BLOCKED pending transitions and harmonics 13–16. Dot independently reproduced the ONNX head on four authorized mshoxxDB windows (413→416 attacks; 228→229 full notes, no lost previously correct identities); local reproduction still BLOCKED on those inputs and no default activation is approved. Next: test trace-to-proposer controls and prepare a reproducible offline runner, then reproduce Neon Skyline if the original renderer and data can be obtained legitimately.

### 2026-12-04 UTC — Phase 10 onset bridge and source recovery

The optional `run_onset_owner.py` runs verified ONNX trace, identity-checked proposal, and frame-level emitted-end diagnostics without altering stable outputs; local Groove WAV: 5 stock notes, 0 candidates, 0 modifications. Four heavy trace tests PASS; this does not measure musical improvement. Dot's BP-OWNER-HEAD-68 independent replay is separately documented by Dot; its source audio/references remain unavailable here. Vibez source and original demo retrieved and hash verified; native rendering BLOCKED without Rust/Cargo 1.94 and Dot's frozen manifest/render driver. Resume by obtaining those reproducible inputs, preserving the absent drum kit, then compare fixed WAV/references through individual engines and hybrid. Selection and corrections stay disabled.

### 2026-12-04 UTC — Phase 11 physical-audio gate

PASS: RAW-END-OUTSIDE-AUDIO-72 on Dot's synthetic stub vectors, plus exact boundary/nonfinite cases; 55 lightweight tests. The main pipeline quarantines invalid raw engine events before consensus and musical exports; `rejected-events.json` retains their raw values and reasons. MIDI uses physical duration for boundary-safe quantization. No duration is repaired or inferred. Follow-up: verify FMP2-FVS1-WHOLE-PCM-69 and WAV-to-CSV failure contracts.

### 2026-12-04 UTC — Phase 11 FMP2/FVS1 whole note

PASS synthetic numerical transfer: all 14 whole-note hashes (448,000 samples), prior eight base hashes and FVS1 stage controls; 56 lightweight tests. The earlier full-note BLOCKED comments describe the previous state; the contract is now available experimentally, without enabling it by default. Acoustic and reserved voice/chain validation and private integration remain BLOCKED. Next: engine/CSV completeness controls and independent review of BP-onset reattack regressions.

### 2026-12-04 UTC — Phase 11 CSV completion gate

PASS: optional classifier distinguishes successful empty output from error/incomplete/partial output using explicit completion and event count; 58 lightweight tests. BLOCKED: automatic use with the private master until ChatGPT supplies a trustworthy completion signal and validates integration. Onset-owner default activation remains FAIL after EGSet12 lost previously correct reattacks; no threshold or Melodia change authorized. Next: review PHASE-COH-RELEASE-79 and remaining regression vectors.

### 2026-12-04 UTC — Phase 11 release proposals

PASS: optional PHASE-COH-RELEASE-79 proponent reproduces all five transferred synthetic controls, explicitly abstains without source corroboration and does not alter events. 59 lightweight tests. Independent guitar/electronic replay and production activation BLOCKED. EGSet12 onset-owner identity losses remain a rejected regression; SHORT-SPLIT-82 and stereo-tap reanalysis remain disabled. Resume with frozen authorized source/reference transfer and per-identity regression harness, not threshold tuning on reserve.

Follow-up: legacy archives without the RAW-END support-gate marker are rejected by the combiner; rerun them before combination. Marker is provenance, not an authenticity signature. 60 lightweight tests PASS.

### 2026-12-04 UTC — interrupted-turn recovery and Neon replay kit

Recovery: branch and remote were clean at `247cb06`, CI 47301978751/47301986620 PASS; Dot's documentary head `226edeb` merged safely. Dot has now supplied the exact Neon replay driver and locked dependencies, superseding the earlier missing-driver blocker. `prepare_neon_replay.py` extracts its three documented source blocks only after verifying their SHA-256, the pinned Vibez revision, demo and source lock. Prepared locally and all three hashes PASS; 61 lightweight tests PASS. Rust/Cargo 1.94.0 installed in isolated temporary directories; dependency fetch/build/render and musical evaluation are still pending. No claim of independent PCM or transcription results yet. Resume from `/tmp/fm1-neon-replay-phase` if present or recreate using the documented fetch and prepare commands.

### 2026-12-04 UTC — Neon render reproduced

PASS: two local offline renders of the transferred Neon runner match all six published PCM SHA-256 hashes; extracted original command references match all four published hashes. They are local artifacts, not committed. The initial benchmark blocker about missing Rust/driver is resolved. Pipeline now validates float WAV without changing its samples; 62 lightweight tests PASS. Next: run Basic Pitch and Dettato on the same frozen float WAV, compare against the 123 tonal command references and contrast with mir_eval, recording any quarantined ends and per-engine resource limits. The demo remains diagnostic, no independent product certification or drum-kit substitution.

### 2026-12-04 UTC — Neon Basic Pitch run

PASS: exact frozen mix/reference integrity and independently `mir_eval`-checked local Basic Pitch run; onset 88/56/35, full command-gate 30/114/93 (TP/FP/FN). Trace/pipeline agree on 144 notes, two fewer than Dot's prior run for an unresolved reason; no unsupported exact-reproduction claim. Optional evaluator checks original project, PCM and result WAV binding before scoring; 64 lightweight tests PASS. Dettato processing and hybrid comparison still running/pending; resume from `/tmp/fm1-neon-replay-phase` if retained.

### 2026-12-04 UTC — Neon engine comparison

Local Dettato matches Dot's 115/0/8 onset and 104/11/19 complete tonal counts (mir_eval). Hybrid (explicit BP baseline) has 0 proposals, 179 abstentions and 144 unchanged BP events; no musical improvement demonstrated. The user-facing tonal comparison excludes eight Dettato percussion-labeled outputs, and MIDI command gates are not acoustic endings. Basic Pitch retains the unexplained two-event difference from Dot. This is one synthetic-rendered demo with a silent drum kit; independent electronic recordings and calibrated arbitration remain pending. Next: investigate reproducible Basic Pitch version/input differences and validate against other producer recordings without tuning reserved references.

### 2026-12-04 UTC — Phase 13 MIDI tick admission

PASS synthetic Dot MIDI-TICK-COLLAPSE-84 vectors: per-event abstention at tick collapse and WAV boundary; valid notes and all original JSON/CSV rows preserved. PrettyMIDI and Mido reimports and 66 lightweight tests PASS. Next: RIFF chunk structural validation, evaluator integrity and PHASE equivalence; no correction or selection enabled.

### 2026-12-04 UTC — Phase 13 WAV structure

PASS: RIFF chunk and padding boundaries, single fmt/data, block alignment and decoded frame count validation; Dot's two malformed data-size vectors reject and five valid encodings pass. 70 lightweight tests; MIDI fix CI runs 47412880833/47412874124 SUCCESS. Ordinary RIFF scope only; next evaluate Neon archive integrity independently, then PHASE equivalence and Dettato stage tracing.

### 2026-12-04 UTC — Phase 13 evaluator integrity

PASS: independently check archive event structure/provenance, all event support before role filtering, counts and quarantines, CSV consistency and hybrid baseline. New combined archives retain quarantine files; older combinations lacking them must be regenerated. Dot's negative controls reject; 73 lightweight tests. Neon Dettato all emissions 115/8/8 onset and 104/19/19 complete; tonal-only values remain separate. This does not authenticate a forged report or independently prove engine completion. Next: PHASE strict parity, Dettato stage observer and preprocessing provenance.

### 2026-12-04 UTC — Phase 13 PHASE numeric alignment

PASS published synthetic gain controls and sample-grid center checks with unnormalized Hann projection; 74 lightweight tests. Independent held-out guitar parity not reproduced locally and activation remains BLOCKED. Next: Dettato stages and resampling provenance; no inference model thresholds changed.

### 2026-12-04 UTC — Phase 13 resampling provenance

PASS: actual Basic Pitch model-input PCM fingerprint recorded, Neon SoXR 144 and opt-in SciPy polyphase 146 reproduced with Dot's PCM hashes; 135 exact triples overlap, identical 88 onset and 30 complete matched identities. The default remains SoXR; no retrospective selection. Temporary loader hook is process-local and not thread-safe. 76 lightweight tests plus real ONNX provenance test PASS. Continue Dettato stage links and exact stock comparison.

### 2026-12-04 UTC — Phase 13 Dettato stage observer

PASS: opt-in, source-hash-pinned observer and exact stock comparison on Neon (123/123 outputs including drums, exact values/order), plus Dot's synthetic veto/insertion/group controls. RAW→REPAIR loses 4 onset identities and 11 full identities, gains 2 full; REPAIR→GROUPED loses/gains none. 6 score discards, 0 window vetoes, 0 accepted insertions and 0 grouped dedups in this run; actual decisions remain unchanged. Internal stages are not independent models or calibrated confidence. 77 lightweight tests; heavy observer test PASS. Continue independent producer validation and proposal evaluation; no global RAW replacement, score/threshold changes or selection.

### 2026-12-04 UTC — Phase 13 proposal review contract

PASS synthetic: isolated proposal records with provenance linkage, physical support and conflict abstention; baseline stays unchanged and automatic application remains disabled. No recovery rule, confidence or independent accuracy gain is asserted. 79 lightweight tests PASS. Future handoffs need source verification, per-identity regression and independent reserve before any approval.

### 2026-12-04 UTC — Phase 13 Tectonic conditional comparison

Local frozen LMMS Tectonic render and exact 190-command reference SHA; 174 selected before inference. Scoped onset/full TP/FP/FN: BP 143/19/31 and 104/58/70; Dettato 144/17/30 and 144/17/30; hybrid retains BP (0 proposals, 224 abstentions). Two Dettato events quarantined for out-of-WAV ends. This is partial tonal reference, not global FP precision; timing targets are commands, not audible ends. Local render logs contain expected empty-sample warnings and additional missing Carla/lsmod diagnostics; no Carla tags in project XML but environmental impact is not independently excluded. SoXR differs from Dot's polyphase BP run, so no direct algorithm-regression claim. Next: verify environmental warnings and independent identity evaluation with frozen producer/corpus; retain confidence null and selection disabled.

### 2026-12-04 UTC — Phase 14 MIDI overlap guard

PASS synthetic overlapping same-pitch/channel cases and 1,403 earlier boundary scenarios; affected notes abstain individually, healthy notes and JSON/CSV survive, genuine separate channels/contiguous reattacks pass. Playback uses up to 15 groups; later groups abstain to avoid channel reuse. 87 lightweight tests PASS. Next: Dettato stock/quarantine comparison, independent cross-file verification and realization manifests.

### 2026-12-04 UTC — Phase 14 Dettato stock partition

PASS: comparator reconstructs raw track rows, validates frame/rate and checks admitted events and quarantines exactly, including original indices and reasons; Dot 124/123 synthetic case and negative/zero/nonfinite cases pass, wrong quarantine index fails. Existing 123-event Neon stock replay still passes. 88 lightweight tests PASS. Next: cross-file export integrity, realization binding and proposal conflict handling.

### 2026-12-05 UTC — expanded Phase 14 comparator

PASS: compare against independently validated physical WAV hash/frame count/rate/channels; the one-frame forged-report case rejects. Previous exact Neon trace still passes 123/123. Dot source synchronized through `80ba6f8`; remaining current tasks include cross-file integrity, external realization manifests, atomic proposal review and numerical ONNX diagnostics.

### 2026-12-05 UTC — expanded Phase 14 export integrity

PASS: schema, all CSV columns, report/abstention counts and MIDI messages/PrettyMIDI reimport are checked before scoring; wrong roles, engines, instruments, missing notes, malformed MIDI and duplicate identities reject. Cross-track touching same-channel notes abstain when ordering is ambiguous. 92 lightweight tests PASS. Archived Neon re-export verifies BP 144 MIDI/0 abstentions and Dettato 115 MIDI/8 tonal abstentions; originals unchanged. Previous-generation archives require a labeled re-export/rerun. Next: frozen external realization manifest and atomic proposal review.

2026-12-05 UTC — REALIZATION-MANIFEST: verificación opcional de manifiesto fijado externamente, hashes de proyecto/referencias/WAV/bloque data y formato físico. La identidad PCM exacta exige un segundo manifiesto fijado; sin manifiesto, Tectonic informa realización desconocida. Los hashes no autentican procedencia. PASS: prueba sintética de fijación y alteración; BLOCKED: manifiestos externos de bancos privados o no transferidos.

2026-12-05 UTC — PROPOSAL-ATOMIC: se registran operaciones relacionadas replace/remove como una unidad de revisión; se abstiene ante conflictos, solapamientos, duplicados y restauración redundante. No se altera ni promociona el baseline. BLOCKED: criterios acústicos aprobados para RESTORE-RAW-END y RECOVER-RAW-IDENTITY y reserva independiente.

2026-12-05 UTC — ONNX-NUMERIC-DIAGNOSTIC: auditoría opt-in registra SHA de WAV, PCM, modelo y tensores, tamaño de lote, proveedor, versiones, silencio exacto y NaN/Inf. Requiere WAV nativo a 22.050 Hz y guarda solo estadísticas/hashes; no crea ni modifica eventos. La salida ONNX y los ataques inferidos se inspeccionan por separado. Sin selección de lote ni alteración de la ruta estable.

2026-12-05 UTC — IDENTITY-AUDIT: compara identificadores estables y asignaciones uno a uno, informa identidades conservadas, recuperadas, perdidas, reasignadas, emisiones sin pareja y cambios temporales; es diagnóstico posterior a la inferencia, no una política correctora.

2026-12-05 UTC — Contrato atómico: requiere revisión de baseline y valores anteriores exactos, permite inserción/reemplazo/eliminación únicamente en revisión, y valida restricciones del subtipo restore_end. Los 11 vectores 202 pasan con adaptador sintético; falta validación de testigos externos reales y permanece prohibida la aplicación automática. Cortes 203–205: RAW-END-DIFFERENTIAL-RELEASE rechazado; testigo scope SunVox no admitido.

2026-12-05 UTC — ONNX lote: reproducidos 7.480 no finitos del corte 199 con ORT 1.20.1 CPU intra 2/inter 1; diferencias de activación desde ONNX entre lotes 1/2/3 y cero notas para silencio. Es una delimitación por entorno, no una corrección ni una demostración de equivalencia sobre música. Tensores completos locales, hashes en ONNX-BATCH-QA-2026-12-05.json.

2026-12-05 UTC — NEON-IDENTITY: evaluación retrospectiva vinculada a WAV y salida stock; 11 identidades completas perdidas y 4 recuperadas en universo tonal con dos RAW fuera de soporte excluidos. Contraste de ataque anclado coincide en esta muestra. No se aplican correcciones. Manifiesto PCM: hashes WAV/PCM de Dot corroborados sobre audio real; falta manifiesto de realización completo independiente para la puerta de cierre.

2026-12-05 UTC — Puertas fase 14: 11 vectores PASS, discrepancia ONNX reproducida y delimitada, integridad/regresiones ligeras PASS, CI por comprobar en HEAD; manifiesto real completo de Dot BLOCKED, Jersey 181 con entradas autorizadas BLOCKED y validación musical independiente BLOCKED. Fase técnicamente ABIERTA; `confidence:null`, `BLOCKED_FOR_SELECTION`. Compatibilidad: Linux x86-64 CPU PASS diagnóstico local (modelo ONNX 230.444 bytes); Raspberry Pi ARM64, Android y navegador offline SKIPPED sin dispositivos ni ensayos físicos. RAM y tiempo por plataforma no medidos en este corte; GPU no necesaria para la prueba local, sin extrapolación a otros entornos.

2026-12-05 UTC — Sincronizados cortes de Dot 206–209. ONNX: reproducida la matriz 3×3 de hilos/lotes con cero notas; se detectó una discrepancia entre el SHA publicado y el bloque de controlador extraído. Manifiesto externo auténtico 208 de Neon validado con archivos locales, controles de alteración PASS; los otros bancos quedan pendientes. Revisión atómica cierra por defecto sin verificador externo; el testigo simulado de QA no es aceptación musical. El separador de percusión 209 queda rechazado.

2026-12-05 UTC — Actualización de puertas: manifiesto Dot 208 de Neon PASS con datos locales y controles negativos; relación PCM exacta no declarada por la API sin segundo manifiesto histórico. Jersey y demás realizaciones siguen SKIPPED por falta de entradas locales. Once vectores y nueve controles ONNX PASS diagnósticos; huella del script ONNX 206 abierta; testigos reales, edición Jersey y reserva independiente BLOCKED. Fase 14 no certificada ni cerrada musicalmente.

2026-12-05 UTC — SHA del controlador 206 resuelto: el hash publicado incluye un LF adicional al final del bloque extraído. Código equivalente; no implica que la seguridad numérica esté corregida ni validada sobre música.

2026-12-05 UTC — E2E-SYNTHETIC: seis pruebas de flujo real ONNX y ZIP estructuralmente válidas, sin certificación musical; cuatro reataques sintéticos generaron solo un evento. Ver QA-REPORT y E2E-SYNTHETIC-QA-2026-12-05.json. Ninguna regla de recuperación se activó.

2026-12-05 UTC — ONNX: 36 combinaciones de silencio, señal parcial, nivel bajo y fragmento fijado Neon; cero eventos añadidos o perdidos en las nueve configuraciones para ese fragmento, sin prueba de precisión sobre una reserva. Protección de división por cero permanece BLOCKED para activación por falta de regresión musical independiente.

2026-12-05 UTC — Preparada candidata técnica v2.78 de fuentes y pruebas sin maestro ni pesos. Diferencia perfil operativo manual de herramientas experimentales; por probar como paquete extraído y por revisar licencias en la integración privada. No es versión final ni certificación musical.

2026-12-05 UTC — Candidata: paquete extraído ejecutó 100 pruebas PASS y una optativa SKIPPED; manifest por archivo verificado. Preparación técnica de transferencia, no integración privada ni certificación de precisión. Inventario A–F en PRIVATE-TRANSFER.md. Persisten BLOCKED: cuatro realizaciones externas sin entradas locales idénticas, Jersey, calibraciones y reserva independiente.

2026-12-05 UTC — Ingeniería: candidata empaquetable y suite de extracción verificadas; instalación offline desde cero y compatibilidad con el maestro siguen BLOCKED hasta obtener dependencias autorizadas y probar una copia privada. Preparación de candidata para transferencia PASS acotado; ingeniería integral y precisión musical no certificadas. Evaluación de ONNX sobre silencio/fragmento sin modificación del decodificador documentada; pendiente reserva musical de la protección numérica.

2026-12-05 UTC — Candidata técnica de transferencia: ZIP de snapshot `9e0df32` generado y probado en extracción (100 PASS, 1 SKIPPED), SHA `c4a2ccdf4c41466faa881947cb5ddb6f71f60d98dc69292d9d9e7e0c3163d380`. No es integración al maestro ni certificación musical; el CI de esta documentación se consulta en la PR.

2026-12-05 UTC — Regresiones opt-in: 3 PASS Basic Pitch con modelo real y nota sintética; 4 PASS trazabilidad/Melodia sintéticas; 1 PASS observador Dettato simulado. No son pruebas de precisión en una reserva independiente.

2026-12-05 UTC — Fase 15: `FM1-ATOMIC-WITNESS/1` vincula explícitamente el contexto y recibe operación y digest en el callback; faltas o discrepancias se abstienen. Los 11 vectores históricos pasan con oráculo sintético. Selección automática y correctores siguen desactivados.

2026-12-05 UTC — Fase 15: instalación ONNX/QA desde 42 wheels fijados y modelo local, y seis inferencias sintéticas, PASS con red bloqueada en venv Linux x86-64/Python 3.12. `pip check` FAIL por TensorFlow declarado por Basic Pitch y ausente deliberadamente; no equivale a instalación oficial completa. Primera suite de candidata original detectó incompatibilidad Path/pretty_midi 0.2.10; corregida y suite del código actual PASS. Candidata 9e0df32 permanece inalterada; construir nueva instantánea para transferir corrección.

2026-12-05 UTC — Fase 15: artefactos CI 15931297260 (snapshot 9e0df32) y 15931656649 (snapshot corregido 83ad7f2) descargados por conector y hashes verificados; retención 30 días. Instalación limpia ONNX offline PASS acotado y `pip check` FAIL conocido por TensorFlow no instalado. Audio sintético de 651,603 s pasó paridad de 5.191 eventos y exportación/reimportación; no es canción natural ni precisión musical. ARM64, Android y navegador SKIPPED sin dispositivos. Maestro e integración privada BLOCKED.

2026-12-05 UTC — Reutilización medida en Linux x86-64: Basic Pitch y Dettato conservaron los eventos en dos pases de una nota sintética con modelos residentes y red bloqueada. Dettato alcanzó 1.601.368 KiB RSS pico en ese proceso; no se han probado Pi 5/Android/navegador. Comparación entre motores no controlada por solapamiento y distintos hilos. Cortes 213–216 sincronizados: Jersey 214 aporta receta reproducible; 216 es FAIL como separador y no se integra.

2026-12-05 UTC — Jersey 214: 6/6 proyectos/PCM completos/recortes iguales a Dot; contenedores WAV distintos. Dettato stock y observador del recorte XPMA: 98 emisiones coincidentes, 2 en cuarentena, token 70 y candidato 1/70/0 reproducidos; restauración aislada colisiona 370,777 ms y la conjunta se abstiene sin testigo. Falta referencia congelada de diez identidades para medir ganancia/pérdida propia; ningún cambio de producción.

2026-12-05 UTC — Corte actual: 104 pruebas ligeras PASS y 1 optativa SKIPPED con red bloqueada; candidata 83ad7f2 y artefacto 15931656649 conservan snapshot anterior, con 103 PASS y 1 SKIPPED. Sin certificación musical ni integración privada.

2026-12-05 UTC — Fase 15B: Raspberry Pi 4 4 GB ARM64 es objetivo, sin pruebas físicas ni emuladas. Prototipo web local con TLS obligatorio para LAN, token, cola secuencial por directorio, procesos aislados, cancelación y diagnóstico; 3 pruebas unitarias más inferencia/cancelación reales en x86-64. Instalador y systemd sin prueba ARM64; modo AP, seguridad independiente, memoria térmica real e integración privada BLOCKED. Stock y selección automática permanecen intactos.

2026-12-05 UTC — Reanudación 15B: Dot sincronizado hasta `388bb89` (corte 248); sin activar investigaciones experimentales. Backend x86-64 pasó prueba HTTP con inferencia ONNX real sobre audio sintético y autenticación, y cancelación real. Empaquetador RPi4 preparado, pendiente de artefacto CI y ensayos físicos. Pi 4 es objetivo principal; AP autónomo sigue BLOCKED.

2026-12-05 UTC — Fase 15B: ZIP experimental `0.1.0` de snapshot 8029808 en artefacto CI 15939478063, descargado y con SHA verificado. Extracto: 110 PASS, 1 SKIPPED; Chromium de escritorio x86-64 validó vista horizontal y tema, sin prueba de tablet. Raspberry Pi 4 4 GB ARM64 es objetivo, sin instalación ni ejecución ARM64 física o emulada. AP, seguridad independiente, cgroup y validación de hardware BLOCKED. No confundir prototipo descargable con instalación certificada.

### Fase 16 — punto de reanudación, 2026-12-05 UTC

Sincronizados los avances de Dot hasta `63d6ca5`. CI ARM64 genérico 47548986409 PASS con Basic Pitch ONNX real sobre audio sintético; TensorFlow declarado sigue ausente y `pip check` falla. Backend endurecido en `79a00cd`: valida exportaciones antes de publicarlas, aísla trabajos y añade información de cgroup. Instalación offline en ARM64 real, Dettato ARM64, TLS con Android y Raspberry Pi 4 física siguen BLOCKED. Continuar por instalación verificable, auditoría de seguridad independiente, empaquetado v0.2.0 y puesta en servicio física. No activar selección ni correctores.

Artefacto experimental v0.2.0 recuperado y verificado: [15944962147](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47549846158/artifacts/15944962147), snapshot `6a3d9f9`, SHA-256 ZIP interior `c6c3df505c1c8642c4d3ec63aaeaa4cce9d10ca812b8e9fbc5d470a160d6b16e`. No incluye wheelhouse ni modelos y todavía no habilita una instalación completa offline en Pi. Dot sincronizado hasta `036694d`, cortes 260–261: sin nuevos correctores activables. Siguiente actuación: wheelhouse ARM64 completo, `pip check`, TLS Android, seguridad independiente, pruebas físicas, Dettato y control efectivo de cgroup. El punto de acceso es opcional y sigue pendiente.

### Fase 16B — punto de reanudación, 2026-12-05 UTC

Dot sincronizado hasta `01b3743`, cortes 262–263: diagnóstico contextual, sin autorización para trasplantes ni correctores; DUAL-BOUNDARY permanece rechazado. CI ARM64 genérico 47551109622 pasó instalación ONNX parcial y seis inferencias sintéticas en contenedor sin red, 118 pruebas PASS y una SKIPPED. `pip check` falla por TensorFlow no instalado; no representa instalación oficial completa. Código de actualización y rollback conservador en `3eaaeac`, con pruebas sintéticas; no validado contra pérdida eléctrica ni servicio físico. Siguiente: Dettato ARM64, paridad entre arquitecturas, wheelhouse redistribuible con licencias verificadas, pruebas reales en Pi, Android y auditoría independiente. `confidence:null`, `BLOCKED_FOR_SELECTION`.

Actualización 16B: Dettato CPU pasó `pip check` y una inferencia sintética en ARM64 genérico, workflow 47551477760; no hay ejecución física ni instalación offline de Dettato. Comparación de Basic Pitch en cinco WAV idénticos: notas y tiempos coinciden, tres casos presentan pequeñas diferencias de puntuación interna (máximo 1,193e-7); sexto WAV FLOAT diferente, excluido. Actualización y rollback de paquetes reales pasaron con comprobación systemd simulada; persisten las puertas físicas, auditoría de seguridad y wheelhouse redistribuible.

Paquete v0.3.0 experimental recuperado y verificado: [artefacto 15945643822](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47551801032/artifacts/15945643822), snapshot `379de04`, SHA ZIP interior `5bd14ef17fd9af6840f0b3e1700a18ee70d923813aa61436d65a51c96a31497e`. No contiene wheelhouse ni modelos y no acredita instalación física. Ensayo posterior del backend ARM64 en workflow separado; consultar QA. Pendientes: instalación oficial Basic Pitch con `pip check` limpio, wheelhouse redistribuible, Dettato offline, Pi 4 y Android físicos, auditoría independiente y aceptación musical.

Ensayo posterior al snapshot: backend Basic Pitch ONNX real en ARM64 genérico sin red exterior [47551864794](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47551864794), PASS sobre WAV sintético con HTTP loopback, autenticación y JSON/CSV/MIDI; `pip check` sigue FAIL por TensorFlow. No acredita TLS LAN, rendimiento en Pi ni precisión musical.

### Fase 16C — 2026-12-05 UTC

Dot sincronizado hasta `8de389e`, corte 268; sin correctores activados. Instalador ONNX informa explícitamente estado parcial y protege el inventario completo de ruedas en `ca636cf`; TensorFlow ausente sigue siendo `pip check` FAIL. Prueba ARM64 de Dettato sin red y alternancia de motores en curso; no se ha validado hardware Pi, Android o precisión musical.

Ensayo ARM64 genérico `47556576001` PASS: Dettato instalado offline con pip check limpio y secuencia Basic Pitch → Dettato → Basic Pitch sin red en contenedor; Basic Pitch conserva pip check FAIL por TensorFlow ausente. El cgroup alcanzó exactamente 2,5 GiB y registró eventos de presión, sin OOM ni swap: no asumir margen para Pi real. Medición por separado del segundo ensayo con scripts y pruebas físicas siguen pendientes.

Candidata RC1 [15948655559](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47557035809/artifacts/15948655559), snapshot `49a0999`, ZIP interior SHA-256 `715ead07bad31670332c0c1284b30db7b3c737a912be38bceaac61a55dd13c4f`, recuperado y verificado; extracción: 122 PASS, 1 SKIPPED. No incluye modelos ni wheelhouse y no certifica Pi física. Instaladores separados de motores y recuperación entre renombres incluidos. Pendientes: veredicto de repetición con scripts, licencias del wheelhouse, ARM físico, systemd, Android y QA musical independiente.

La repetición con instaladores `efa36e7` pasó en CI ARM64 genérico sin red [47556870247](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47556870247): Dettato pip check PASS, BP parcial, tres trabajos secuenciales completos; el cgroup volvió a alcanzar 2,5 GiB sin OOM. Sin ruedas redistribuidas ni prueba física. Continuar con licencias de dependencias, Python/ABI de Pi real, prueba física, systemd, Android y paridad ampliada.

### Fase 16D — 2026-12-05 UTC

Dot sincronizado hasta `9a651d8` (277), métodos rechazados desactivados. `7c4057e`: carrera ESRCH del test corregida; 30/30 observaciones, control negativo y tres suites completas 123 PASS/1 SKIPPED. `f9523b3`: diagnóstico cgroup ARM64 47565622115 por etapas; caché de archivos relevante tras instalación, límite de 2,5 GiB alcanzado en etapa de inferencia directa, sin OOM. No hay optimización de memoria validada ni pruebas Pi física.

`compare_engines.py`: vista local diagnóstica del mismo WAV, sin unión ni selección; `practice_transfer.py`: contrato offline propuesto con relojes separados, sin integración PRACTICE. Se ensayaron con resultados Neon existentes; no miden mejora ni acreditan firmware. TD-3-MO solo posible fuente analógica futura, sin dependencia. Pendientes canción completa autorizada, paridad de WAV idéntico, reserva musical y recursos físicos.

RC2 experimental [15952660282](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47566135617/artifacts/15952660282), snapshot `134bb50`, ZIP interior SHA-256 `6a4341b7b6dc284df77d37e44529da69b5ed8ecf78d587a56c162483cfc28a43`; recuperada y validada, extracción 127 PASS/1 SKIPPED en x86-64. Sin wheelhouse ni modelos. Pendientes: canción completa electrónica con licencia y referencia verificables, paridad adicional x86/ARM con entrada común, optimización de memoria demostrada, ABI específica Pi OS, revisión de licencias, auditoría de seguridad y pruebas físicas cuando estén disponibles.

La versión posterior del test sincroniza el inicio de la observación con el padre, conserva identidad PID y evita la carrera previa a leer `/proc`; 30/30 y tres suites 128 PASS/1 SKIPPED. El artefacto RC2 actualizado debe fijarse al nuevo snapshot; conservar la reconstrucción anterior como histórico.

RC2 revisada [15951693648](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47566539117/artifacts/15951693648), snapshot `74fa669`, ZIP interior SHA-256 `eb485c4cacf6fa92b2a3b85d7c2ea15ed16af013732b037bc4ff532318baf259`; 128 PASS y 1 SKIPPED en extracción x86-64 con dependencias preexistentes. Corrige el inicio de la observación de PID; mantiene el artefacto anterior. No certifica hardware, rendimiento musical ni seguridad.

### Fase 16E — punto de reanudación, 2026-12-05 UTC

Referencia RC2 `74fa669` y Dot `9a651d8` congeladas; no se sincronizan investigaciones de Dot en curso. Basic Pitch stock procesó tres canciones completas autorizadas, con 1.583/781/838 emisiones y exportaciones verificadas; no hay precisión global sin referencias. Ver `FULL-TRACK-BENCHMARK-16E.md` y JSON. Dettato completo de Trilithon en ejecución al anotar; no sustituir por resultados parciales. `compare_engines.py` incluye correspondencia forzada, finales y solapamientos; `comparison_viewer.html` es vista diagnóstica local, no editor. `export_candidates.py` propone transferencia sin etiquetas, sin modificar contrato científico de Dot.

En Trilithon, BP global-memmap reprodujo los 1.583 eventos stock en tres pares de ensayos; RSS mediano observado ~4,50 % menor, pero carga concurrente y falta de exportaciones/independencia bloquean aceptar la optimización. CI 47570603952 usa WAV sintéticos idénticos x86/ARM: mismas notas/timing, diferencias en puntuación y PCM remuestreado; no es paridad universal. Paquete de integración privada fijado sin maestro ni pesos; ver `PRIVATE-INTEGRATION-TRANSFER-16E.md`. RC2 revisada permanece candidata de referencia, no se publica RC3. Faltan QA musical y física, incluyendo tres canciones con ambos motores y referencias completas, y validación de recursos.

Trilithon completo Dettato stock finalizado y verificado en x86-64: 8.536 emisiones JSON/CSV, cero cuarentenas y 1.618 abstenciones MIDI por solapamiento. Tiempo 1.106,181 s con carga compartida, RSS árbol muestreado 3.989.958.656 B; no extrapolar como medición Pi. El matching BP/Dettato y sus exclusivas son diagnósticos sin referencia global. Las otras dos pasadas Dettato se iniciaron secuencialmente; no hay resultado hasta terminar y verificar.

### Punto de reanudación urgente — 2026-12-05 21:50 UTC

Revisión previa `a9bdee3`, rama `feat/fm1-music-analizer-hybrid-engine`; PR #119 en borrador, CI ligero previo PASS. Dot permanece fijado en `9a651d8`; no se sincronizaron avances en curso. RC2 revisada sigue congelada.

Basic Pitch completó Trilithon, Caesium y Resonance; Dettato stock completó Trilithon y Caesium con ZIP verificados: respectivamente 8.536 y 2.999 eventos, con 1.618 y 632 abstenciones MIDI. No hay referencias exhaustivas ni precisión global. Ver `FULL-TRACK-BENCHMARK-16E.md` y `FULL-TRACK-BENCHMARK-RESULTS.json`. Comparador, visor, exportación de candidatos y transferencia PRACTICE están guardados. Las 139 pruebas locales dieron 138 PASS y 1 SKIPPED en el venv de QA; CI GitHub PASS. La optimización de memoria sigue sin aprobar y el maestro privado no se ha tocado.

**Resonance Dettato EN CURSO al corte:** proceso 14822, padre medidor 14821, con ~4:58 de ejecución; `/tmp/fm1-fulltrack-16e/resonance-dettato.log` vacío y todavía sin ZIP ni informe final. No es PASS ni FAIL. El proceso puede terminar después de este corte o perderse con el entorno; PID no garantiza identidad futura. Las entradas, modelos y transcripciones permanecen solo en `/tmp/fm1-fulltrack-16e`, `/tmp/fm1-dettato-weights` y `/tmp/fm1-dettato-venv`; `/tmp` es efímero y no se suben audio ni pesos. SHA WAV Resonance `94067c79c4f15e0e6457cdaed10e875b901e5867407077b2a24d33280e5775ad`; modelo manifiesto `0aaffa4a736ec77bd4085903f7fa08aad3db5b5109b84266623bcee888fd9e52`.

Para reanudar, primero comprobar `ps -eo pid,etime,cmd | grep '[p]ipeline.py /tmp/fm1-fulltrack-16e/resonance.wav'` y `ls -l /tmp/fm1-fulltrack-16e/resonance-dettato*`. Si el proceso terminó, verificar código de salida y el JSON de recursos; si existen ZIP e informe con exit_code 0, validar sin sobrescribir: `PYTHONDONTWRITEBYTECODE=1 /tmp/fm1-hybrid-venv/bin/python fm1-music-analizer/hybrid/summarize_fulltrack.py /tmp/fm1-fulltrack-16e/resonance.wav /tmp/fm1-fulltrack-16e/resonance-dettato.zip --out /tmp/fm1-fulltrack-16e/resonance-dettato-summary.json`. Si terminó con error o desapareció sin informe, registrar el resultado incompleto, conservar cualquier parcial y repetir con rutas de salida **nuevas** después de verificar WAV y modelo: `PYTHONDONTWRITEBYTECODE=1 /tmp/fm1-dettato-venv/bin/python fm1-music-analizer/hybrid/measure_full_run.py --python /tmp/fm1-dettato-venv/bin/python --wav /tmp/fm1-fulltrack-16e/resonance.wav --engine dettato --model /tmp/fm1-dettato-weights/manifest.json --sha256 0aaffa4a736ec77bd4085903f7fa08aad3db5b5109b84266623bcee888fd9e52 --out /tmp/fm1-fulltrack-16e/resonance-dettato-retry.zip --log /tmp/fm1-fulltrack-16e/resonance-dettato-retry.log --report /tmp/fm1-fulltrack-16e/resonance-dettato-retry-resource.json`. Si `/tmp` ya no existe, reconstruir fuentes y entornos según `FULL-TRACK-BENCHMARK-16E.md` y verificar hashes antes de ejecutar.

Pendientes: validar Resonance Dettato y comparador; referencias musicales exhaustivas y etapas RAW/REPAIR/GROUPED; medición por fases en cgroups independientes; comparación ARM64 con canciones completas; integración privada y pruebas físicas. `confidence:null`, `BLOCKED_FOR_SELECTION`; no activar correctores rechazados ni fusionar.

### Resonance recuperado y corte científico 302 — 2026-12-06 UTC

La salida Dettato stock completa de Resonance se recuperó y verificó: 3.488 eventos en JSON/CSV, cero cuarentenas, 2.725 notas MIDI y 763 abstenciones; código de salida 0. Comparador: 151 parejas, 687 emisiones exclusivas BP y 3.337 Dettato; no son TP/FP. Tiempo 1.063,603 s; RSS del árbol muestreado 4.217.761.792 B, no pico de cgroup ni medición Pi. SHA ZIP `64fefb52b1ea3a2d786fcb94620a4988543fe545ce259a13a991d1631aab1bd7`. Sin referencia exhaustiva no se calcula precisión global. Las tres canciones se procesaron con ambos motores stock; no se registraron separadamente RAW/REPAIR/GROUPED.

La revisión selectiva de Dot `380a2ff`, corte 302, se documenta en `REANUDACION-16E-CORTE-302.md`; no se fusionó la rama documental. Transkun y las reglas rechazadas siguen desactivados, sin selección automática ni sustitución global de GROUPED. El entorno recuperado tenía árbol limpio en `9417048`; se incorporó por avance rápido el informe remoto `985ce7e`. Se conservan RC2 y el maestro privado.
