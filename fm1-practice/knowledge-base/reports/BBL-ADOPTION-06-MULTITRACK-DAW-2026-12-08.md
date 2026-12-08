# Guion maestro específico 06 — Audio multipista y DAW
Fecha local 2026-12-08. [PR #148](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/148). Diseño y prototipo offline ensayado; integración y compatibilidad física NO ACREDITADAS. Alcance BBL-11/12. Head de entrada 20153eadd30437e572472d3a61ff3f56ee8e4f36. [Synchronizer](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/48030559441) y [Catalogue](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/48030559306) completed/success comprobados por API. No fusionar, modificar productos, protocolos, permisos, firmware, hardware ni reactivar módulos.

## 0. Fuentes recuperadas
| Documento | Blob |
|---|---|
| [Fase 6 multipista](BBL-RESEARCH-PHASE-06-MULTITRACK-2026-12-08.md) | e67e2f2f93b14cce5e8afc73d225baf562cfba21 |
| [Seguimiento](BBL-RESEARCH-FOLLOWUP-CI-AND-VALIDATION-2026-12-08.md) | ad1676b706c8bf5596410147601bd9db0438647f |
| [STEPPA guion v1.0 fijado](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/0cdf1cc254ad404196c5c61da0f7295bcab306b0/fm1-practice/knowledge-base/reports/STEPPA-GUION-MAESTRO-v1.0.md) | 390aa549cb6058bcf4e0a038559a983f7c9e8e08 |
| [FM1 UNIVERSE](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/main/FM1-UNIVERSE.json), v1.2.0 descriptivo | b6d6725b664b1be718f849f243c8d8e5f50 |
| [MUSIC ANALIZER README](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/docs/fm1-music-analizer/fm1-music-analizer/README.md) | b55823a2e4099408a4abfa5059a9d6b404facd6b |
| [CONNECTION LAB ficha](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/main/docs/module-coordination/connection-lab.md) | 9fe3fbcfa3c171f5697af312c62d7e2f22409ce3 |

SHA de blobs del contenido leído, no commits. El guion STEPPA v1.0 es baseline de alcance, no un informe de estado de sus agentes; no se auditaron sus entregas posteriores. No repetir pruebas fase6, no ejecutar plugins, DAW o capturas reales en esta revisión. No nueva búsqueda de BBL; bloqueo previo de fuente conserva vigencia no revalidada aquí.

## 1. Separación de perfiles
| Familia | Evidencia | Canales y límite |
|---|---|---|
| STEPPA JAM | Guion STEPPA S07/S08 | 10 documentados: 1/2 mix, 3/4 drums, 5/6 bass1, 7/8 bass2, 9/10 synth; sin FX independiente acreditado |
| BBL | Prompt portabilidad fase6 | 18 anunciados: 6 pares pista, delay, reverb, master; orden físico desconocido |
| Plugin BBL vídeo | evidencia visual fase6 | 10 selectores numéricos + DLY/REV/MST, no equivale a pares físicos |
| Runtime BBL leído | main.rs y adaptadores fase6 | CDC+MIDI; PCM A estéreo terminal, no fuente UAC18 localizada |
| Mutable Dreams 2.3 | notas autor, seguimiento | 8 canales USB en ensayo acotado del autor, mapa no inspeccionado |
| SLOOP 2.8.5 | manual, seguimiento | máster PCM16 estéreo USB 44.1/48k; no prueba de hardware propia |

No autodetectar familia por número de canales o nombre; fijar firmware/build, descriptor, interfaz, formato y mapa observado. N del runtime no enumera stems según código de fase6. No enviar N ni extender QueryGate. No confundir USB Audio con MIDI o CDC. No afirmar compatibilidad de audio BBL en STEPPA; no cambiar su mapa de diez canales. La iniciativa STEPPA INTEGRATION no es nodo autónomo y conserva su guion/centro de control, fases y responsables; este documento no abre una fase STEPPA ni asigna Codex/Dot. No incorporar nuevas aristas/targets.

## 2. Objetivo de aprovechamiento
Ingestión offline de grabaciones multipista con perfiles explícitos, metadatos de procedencia, integridad, canales originales y derivados; detección de errores de mapeo, continuidad y alineación. Reutilizar almacenamiento guion03 y corpus de evaluación STEPPA cuando sus responsables lo acepten, no duplicarlo. ANALIZER dueño de compatibilidad; MUSIC ANALYZER usa referencias aisladas para evaluar separación/transcripción, no para inferencia sobre reserva; no sustituir motor MSI Windows/CUDA ni reabrir T06; mantener confidence:null / BLOCKED_FOR_SELECTION. CONNECTION LAB documenta rutas y capacidades verificadas sin asumir adquisición o conexión de mezcladora; LINK solo interés de sincronización separado, no se activa. PRACTICE puede presentar mezcla didáctica; no nueva GUI ni ruta operativa. 

Manifest privado propuesto: session_id, origen synthetic/emulated/captured, source_revision, device_identity, descriptor_hash cuando exista, driver/backend, sample_rate, bit_depth, channel_count, channel_order, roles y nivel de evidencia por canal, clock_id, offsets, gaps/discontinuidades y timestamp original si existe, hashes WAV/PCM, duración y referencia de evaluación. Ningún metadato documental autoriza TX. No inventar reloj común entre dos FM-1 y mezcladora. Los pares sin evidencia son unknown, no nombres automáticos. Conservar archivo original y canal/orden/frames; derivados por par con hash y manifest. No usar la pista mix junto con stems para reconstruir sin intención; puede duplicar señal, procesamiento no lineal y latencia impiden suma exacta. Residual solo prueba consistencia del fixture lineal, no demuestra identidad ni equivalencia de sonido. Registrar latencia medida vs calculada; offset 64 frames a 44100 equivale 1.451ms, ejemplo de fase6 y no medida propia. Drift relativo de 100ppm durante180s equivale 793.8 frames a44100, ilustración, no tolerancia fijada.

## 3. Fases propuestas
D0 — Reconciliar maestros y guion STEPPA existente, S04–S06 y S07–S08. Revisar evidencia, compatibilidad, licencias, formatos y corpus congelado; no repetir trabajo de agentes. Maestro MUSIC ANALYZER privado no inspeccionado aquí. No asumir estados de sus entregas.
D1 — BBL-11: perfiles explícitos, importación de WAV/PCM offline y fixture de 10/18/2 canales por separado. BBL18 hipotético, no certificado. Revisar WAV extensible, RF64, canal/bit depth y límites, metadatos de reloj; formato del PoC no es estándar completo de DAW. Bloquear incompatibles y mapa desconocido. 
D2 — Validación de canales: usar señales de referencia independientes con marcas por canal; detectar permutación, L/R, canales ausentes/silenciosos, truncamiento, gaps, solapamiento, clipping, drift y latencia. Un canal silencioso puede ser música intencional; solo declarar ausente contra referencia conocida. Gap detection requiere índices o testigo, no detectar toda pérdida por PCM. Sin descriptor real no acreditar mapeo. No confundir mapa lógico BBL con físico.
D3 — BBL-12: separación por pares y exportación DAW conservando tiempo/orden/hashes, master como referencia separada. Examinar procesamiento de dry/wet y sincronía; validación en DAW real pendiente. No incluir retornos FX independientes cuando perfil STEPPA no los acredita. Preservar original.
D4 — MUSIC ANALYZER: usar stems etiquetados solo como verdad de referencia independiente, congelar tolerancias antes de comparar, medir pitch, onset, duración, precision/recall/F1 según guion STEPPA; no entrenar sobre reserva ni usar stems como entrada de inferencia para simular una mejora. No modificar backend o métrica por este guion. 
D5 — Compatibilidad e integración futura: recuperar fuente real BBL multitrack/plugin y descriptor de revisión exacta antes de cualquier prueba BBL18. ANALIZER registra evidencia por revisión, CONNECTION LAB y PRACTICE consumen documentación aprobada. Pruebas físicas y DAW únicamente con autorización posterior, por dispositivo y ruta; no instalar ni conectar. Validar Windows MSI, drivers/DAW, sincronización, discontinuidades y recursos, sin asumir parámetros. No modificar STEPPA, LINK, QueryGate, SCREEN ni productos desde PR documental. No publicación de audio privado.

## 4. Prototipo ejecutado
28/28 unittest Python PASS, 0 FAIL, 0.050s. Código independiente, señales sintéticas PCM16LE 44100, BytesIO wave. No ejecución de firmware, emulador, driver, DAW, hardware o código de producto. SHA256 test_multitrack_admission.py c6c02b748198cd19f47239dd120064223b320fafd3f85408746107990e615f7e; results.txt a928a040f5a245b16a64179b116f716ac9f68c341eb491201dada028ed1e9c3a. Archivos locales para propietario, no publicados en repo. 
Fixture N=1024, n=2*pares, todos ceros excepto canal i en frame16+13*i con valor (1000+100*i)*(-1 si i impar, +1 si par). Master fixture independiente, no suma de pistas ni reproducción de motor real. Perfiles: steppa-jam-doc (mix,drums,bass1,bass2,synth); bbl-hypothesis (track1..6,delay,reverb,mix, orden elegido SOLO para fixture); stereo-master (mix). read exige PCM16 y recuento de bytes exacto según wave; no certifica WAV extensible/RF64 o integridad universal. 
| Grupo | N | Casos |
|---|---:|---|
| WAV | 4 | steppa_roundtrip 10, bbl_roundtrip 18, stereo_roundtrip 2, truncated_wav rechazado |
| División y conservación | 7 | split_names, split_roundtrip bytes idénticos, no_original_mutation hash igual, duplicate_role, missing_role, misaligned_length, bad_channel_count rechazados |
| Identificación | 3 | pair_swap, lr_swap, silent_channel contra patrón conocido |
| Admisión | 7 | fixture_only, bbl_not_steppa, 8_not_10, unverified_real bloqueado, verified_map_candidate solo revisión, unknown_profile, wrong_rate |
| Continuidad | 4 | contiguous, gap, overlap, partial_frame |
| Cálculos | 3 | lookahead64, drift794 frames redondeados, data_budget 5715360000 B/h a18ch/16bit/44100 |

Método: split pares por índices declarados y combine en orden explícito; valida número de columnas, roles únicos, conjunto y longitudes antes de recombinar. markers registra pares índice/valor no cero por canal para fixture. admit requiere perfil conocido, n=2*roles, rate44100; synthetic=>fixture-only; captured sin verified_map=>blocked; captured con flag=>candidate-review, no certificado; flag es supuesto de modelo, no verifica descriptor. El rechazo 48000 es política de fixture, no limitación universal de firmware. check_chunks exige start igual a acumulado y longitud múltiplo 2*n no vacía, sin medir tiempo real ni detectar pérdidas no marcadas. WAV en BytesIO no prueba durabilidad o driver. No tests de mezcla nonlinear en esta ronda (fase6 ya los modeló). Sin saturación real, carga larga, resampling, reloj independiente, driver o DAW. Los 28 casos son adicionales de diseño, no nuevas funciones físicas.

## 5. Cierre del programa de aprovechamiento
| Guion | Funciones | Ensayos de diseño | Estado |
|---|---|---:|---|
| [01](BBL-ADOPTION-01-PRACTICE-CONTEXTUAL-LEARNING-2026-12-08.md) | EDU-01..05 | 24 | diseño; maestro PRACTICE pendiente |
| [02](BBL-ADOPTION-02-ANALIZER-OFFLINE-COMMUNICATIONS-2026-12-08.md) | BBL-13..17 | 29 | diseño; Kotlin y capturas pendientes |
| [03](BBL-ADOPTION-03-SESSION-PERSISTENCE-2026-12-08.md) | BBL-04..06 | 24 | prototipo host; integración pendiente |
| [04](BBL-ADOPTION-04-SAMPLING-MULTISAMPLING-2026-12-08.md) | BBL-07..10 | 26 | planificación; autosampler VST y maestros pendientes |
| [05](BBL-ADOPTION-05-EXTERNAL-EXECUTION-2026-12-08.md) | BBL-01/02/03/18/19 | 31 | diseño; ZERO W y MULTIBOOT aplazados, NO-GO físico |
| 06 | BBL-11/12 | 28 | prototipo de admisión; fuente BBL18 y DAW pendientes |
| Total | 24 | 162 | 6/6 guiones preparados |

241 comprobaciones históricas investigación +162 de diseño =403 heterogéneas; no cobertura de producto ni certificación física. Ningún producto implementado en esta campaña, ninguna validación física propia. CI documental previo PASS; nuevo CI por SHA propio. Revisión CHOA y autorización de propietario pendientes; no fusionar PR. Propuesta de próxima decisión: seleccionar una funcionalidad offline con fuente y maestro reales; revisar entregas de responsables y duplicidades antes de guion de implementación. Priorizar reutilización, no activar trabajo nuevo en módulos aplazados. Solo informe añadido a KB. 
