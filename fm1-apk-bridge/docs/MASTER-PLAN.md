# FAB-MASTER-001 — Guion maestro y viabilidad v1.1

Fecha: 2026-12-15. **Estado: REORGANIZACIÓN REUSE-FIRST + CONTRATOS PROPUESTOS; SIN QA RUNTIME ACREDITADA**.

## Viabilidad resumida
- **Alta (condicional):** arrancar APK real en AVD; inspección/UI con ADB/UI Automator; traza local y oráculo offline.
- **Media (condicional):** MIDI extremo a extremo desde APK QA o transporte expuesto y admitido; depende de APK, perfil, dispatcher y permisos.
- **No demostrada:** USB device class emulado para APK original que filtre `TYPE_USB`; protocolo audio/LCD bidireccional FM1/TD-3 y precisión de tiempo real.
- **Bloqueante:** acceso a APK byte-identificada, runner disponible, admisión perfil, evidencia real de bytes y receipt. No simular.
- **MCP:** arquitectura MCP-like viable con CLI local estricta; servidor MCP opcional después de validar modelo de seguridad, no requisito MVP.

## Investigación y fuentes
- [Android MidiDeviceService](https://developer.android.com/reference/android/media/midi/MidiDeviceService): permite dispositivo virtual, no convierte `TYPE_VIRTUAL` en USB.
- [Android UI Automator](https://developer.android.com/training/testing/other-components/ui-automator): controles y observación.
- [ReactiveCircus android-emulator-runner](https://github.com/ReactiveCircus/android-emulator-runner): CI/AVD; comprobar capacidad runner y cuotas antes de lanzamiento.
- [Maestro](https://github.com/mobile-dev-inc/Maestro): flujo declarativo UI opcional, evaluar licencias y versiones; no instalar por defecto.
- [Android Emulator releases](https://developer.android.com/studio/releases/emulator): passthrough USB condicionado a host/versión; passthrough no equivale a USB gadget de instrumento virtual.
- [Android emulator USB issue 343011446](https://issuetracker.google.com/issues/343011446): contexto de passthrough; sin garantía de simulación FM1.
- [Mido](https://github.com/mido/mido), [python-rtmidi](https://github.com/SpotlightKid/python-rtmidi): opcionales, no puente mágico USB.
- [Model Context Protocol](https://modelcontextprotocol.io/specification): interfaz de herramientas, separada del formato de trazas.
- [Guion SEQTIK original](https://github.com/josxtm/SEQTIK-ANDROID/blob/665483843c1cd7abf7d0205f33b26eb18aa6add6/docs/virtual-lab/MASTER-PLAN.md): detalles de QA, MIDI, límites y separación de APK original vs QA.
- Reddit: observaciones comunitarias solo como hipótesis; no criterio QA.

## Arquitectura y contratos
`FAB_SESSION_V1`: run_id, APK hash/paquete/firma, Android API/fingerprint, prueba y orígenes, perfiles y capacidades autorizadas. `FAB_TRACE_V1`: un mensaje JSONL por evento: schema, run_id, seq ascendente, session_id, device_id, port, direction, mono_ns, bytes_hex exactos, source REAL_APK_QA/REAL_USB/SYNTHETIC. `FAB_CAPS_V1`: modo y soporte por perfil `midi_tx, midi_rx, usb_class, audio_capture, lcd_capture, live_clock`; todo `false` hasta evidencia. `FAB_RECEIPT_V1`: resultado, identidad/pines, request/receipt del backend, archivos SHA256 y razones de no ejecución. Esquemas iniciales en contracts.

No transformar CC/SysEx/clock/PANIC a notas ni cortar silenciosamente mensajes MIDI. El bridge solo convierte eventos representables y expresamente autorizados por contrato central. Validar ventanas de 100–10000 ms y <=64 eventos **para perfil FM1 contrato v1 si sigue vigente tras inspección**, nunca extrapolar al TD-3. Timestamps monotónicos y origen Android vs host identificados; no declarar jitter de sesión a partir de replay por lotes. Mantener aislamiento de sessions/dispositivos/firmware. No enviar a hardware real.

## Fases y puertas
| Fase | Entrega | Criterio |
| --- | --- | --- |
| FAB-00 | Inventario y auditoría upstream | Commit, licencia, APK SHA/cert, Android SDK/AVD, KVM, backends, permisos, capacidades: GO/BLOCKED |
| FAB-01 | Contratos/esquemas/tests | Rechazo de campos inválidos, cuotas, capacidades y separación real/synthetic, sin claims E2E |
| FAB-02 | Android black-box / Mobile MCP | ADB baseline, Mobile MCP candidato; instalar APK exacta, lanzar, navegar, reabrir/rotar; screenshots + logcat con identidad |
| FAB-03 | Network MIDI / captura/replay | enumerar TYPE_VIRTUAL y probar TX/RX real; QA identificada si filtro USB; bytes exactos y tests negativos |
| FAB-04 | FM1 E2E | acto UI C4 on/off -> traza real -> dispatcher central autorizado -> receipt auténtico -> audio/LCD sólo si capacidad |
| FAB-05 | Multiinstrumento | dos identidades FM1, sesiones aisladas, límites de cola, desconexión y cierre seguro |
| FAB-06 | TD-3-MO | adaptar contrato validado del candidato nativo, no suponer API/síntesis completa |
| FAB-07 | USB producción (paralela, no bloquea MVP) | USB Gadget/Raw Gadget/QBridge; UDC y guest AVD acreditados, enumeración TYPE_USB y APK exacta |
| FAB-08 | QA unificada | harness un comando, evidencias hashes, matriz por APK/perfil/Android, CI bajo control |
| FAB-09 | Entrega | revisión independientes + PR + ausencia de regresiones, limitaciones físicas expresas |

## Asignación por límites de archivos y agentes
Encargos FAB-CJ-002 / FAB-DJ-002 sustituyen los borradores anteriores. Ver [AGENT-HANDOFF](AGENT-HANDOFF.md). Dirección conserva contratos y adaptadores instrumentales. Acuses pendientes.

## Evidencia por cada ejecución
`manifest.json`, `apk.sha256`, `screenshots/`, `logcat.txt`, `trace.jsonl`, `request.json`, `receipt.json`, `SHA256SUMS`, `report.md`. Registrar archivos realmente generados y ausencia de otros. `PASS` solo prueba ejecutada y comprobada, `BLOCKED` si falta acceso/admisión, `NOT_EXECUTED` si no lanzada. No publicar secretos, firmware ni APK privada, no alterar main.

## Decisión inicial
Autorizar únicamente infraestructura documental y tests contractuales aislados. No activar hardware/USB host, no generar APK QA ni lanzar CI; estas operaciones necesitarán entorno real y revisión de gates. SEQTIK consumer futuro opcional.

## ADR-002 — estrategia de reutilización (vigente)
[REUSE-REGISTER](REUSE-REGISTER.md) establece candidatos y puertas. Mobile MCP para control, Network MIDI para transporte virtual, USB Gadget como investigación avanzada. Separar control y datos. ADB/QA son fallback, no equivalencia USB. No importar código ni declarar licencia válida sin pin y revisión. El contrato V1 de traza permanece intacto hasta definir procedencia explícita para captura de APK original por MIDI virtual. No bajar gates de FM1 ni TD3. El MVP no depende de USB avanzado ni del TD3. 
