# MIDI transport
Network MIDI Virtual Device candidato prioritario; evaluar protocolo real antes de elegir adaptador host. Servicio separado, conexión loopback aislada, autenticación/allowlist y cuotas; no red pública ni salida a hardware. Comprobar enumeración Android TYPE_VIRTUAL, puertos, TX/RX y bytes exactos con fixture controlado. Si la APK no admite dispositivo virtual, declarar BLOCKED o utilizar APK QA explícitamente identificada. No confundir loopback sintético con E2E. Extender contrato de procedencia versionado antes de registrar capturas virtuales reales de APK original (el V1 actual solo admite REAL_APK_QA/REAL_USB/SYNTHETIC); no etiquetar como USB. Estado NOT_EXECUTED.

## FAB-DJ-003
NetUMP y BEBSDK fijados: compilación reproducida y sesión bidireccional UDP real entre dos extremos de laboratorio. [Informe, hashes y reproducción](../../../evidence/FAB-DJ-003/README.md). Este resultado se limita al host; no acredita Android, USB, APK ni el emulador central.

## Integración en FAB
El contrato FAB_TRACE_V2 ya incorpora REAL_APK_VIRTUAL; sigue siendo validación estructural y no autenticación. El arnés FAB-DJ-003 se conserva como prueba host-only, no como servicio Android. La conexión de un endpoint Android requiere una puerta separada.
