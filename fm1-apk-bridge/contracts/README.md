# FAB contracts v1 — borrador

Todos los contratos distinguen: `schema`, `run_id`, `session_id` y `source`. Versionado cerrado, rechazar unknown schema y capacidades no admitidas. La API del emulador FM1 sigue siendo autoridad; este formato **no sustituye** el contrato `lab_contract.py`.

### FAB_TRACE_V1 — ejemplo sintético, NO prueba
```json
{"schema":"FAB_TRACE_V1","run_id":"example-local","seq":1,"session_id":"example-session","device_id":"fm1-A","port":0,"direction":"TX","mono_ns":1000000000,"bytes_hex":"903c64","source":"SYNTHETIC"}
```
Debe preservarse el orden, la identidad y los bytes crudos. `mono_ns` únicamente comparable dentro de mismo origen de reloj, nunca inferir latencia Android-host. `source`: `REAL_APK_QA`, `REAL_USB`, `SYNTHETIC`; no elevar clases sintéticas a reales.

### FAB_CAPS_V1 — ejemplo conservador
```json
{"schema":"FAB_CAPS_V1","profile_id":"pending","admitted":false,"midi_tx":false,"midi_rx":false,"usb_class":false,"audio_capture":false,"lcd_capture":false,"live_clock":false,"evidence":[]}
```
Los campos booleanos quedan en false hasta obtener evidencia específica y admisión por consumidor. Los datos no admitidos se rechazan con reason code verificable.

### FAB_RECEIPT_V1 — semántica
`status` ∈ `PASS`, `FAIL`, `BLOCKED`, `NOT_EXECUTED`; `PASS` obliga a prueba realmente ejecutada, identidades hashes y receipt del motor cuando se reclame E2E. `SYNTHETIC` no certifica E2E. `BLOCKED` identifica dependencia real faltante.

### Comportamiento
- Contratos son diseños, **no herramientas en ejecución**.
- Reject by default y sin transmisión a hardware real.
- Aislar dispositivos; cada sesión mantiene propio estado y cuota.
- Evitar perder eventos sin notificación; error overflow y stream MIDI malformado.
- CC, SysEx, clock y PANIC no se reinterpretan como Note On/Off.

## Nota ADR-002
El V1 implementado no contempla captura de APK original vía TYPE_VIRTUAL. Antes de integrar Network MIDI se aprobará una extensión versionada con procedencia específica; no usar REAL_USB ni REAL_APK_QA para falsificar esta clase. Los validadores V1 actuales se conservan. Mobile MCP es control UI, no fuente de eventos MIDI.
