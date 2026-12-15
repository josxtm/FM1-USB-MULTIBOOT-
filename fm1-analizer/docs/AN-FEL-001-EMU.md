# AN-FEL-001 — adopción EMULATOR LAB

Referencia fija #233 ec7ea14f3c18e4c8ec4b75cd1da2f06454b3bbee; #234 EMU-NOTICE-001 pendiente integración. Recepción documental, no ejecución propia. Contrato fm1.emulator.test/v1.

FEL-A: felucca-wasm HOST_WASM APP_WASM motor/sujeto b6918fca8fa30bb70bb2038f6aeed3f586f74e169f0a8b49c4dd0467a8d2a5c2; kit 73f9b1ed91a4ce65b159c7293562f3332fbc28563c0a5d28fb17c362737879f1. Capturar lcd.rgb565.native, panel.input; no USB ni SysEx. Verificar procedencia exacta del WASM antes de afirmar equivalencia v1.8.4.

FEL-B: native-felucca-184 FULL_SYSTEM FWSC fdc33af18a8af69a5c4a490afe94e116a5b486608ebb0a17ecb6e539ee3c4ebe, motor dcd6016abb2c8166e919ff9b4742543f04b1df916c568b5fe80afdf1774302b6. Capturar lcd.ppm y usb.sysex.read (sonda ED_DESC fija, no INFO/DUMP arbitrarios). Solicitar ampliación de sondas offline al dueño del laboratorio si necesaria; no modificar dispatcher ni permisos.

Usar lab_contract.py example/plan y lab_dispatch.py en worker autorizado con entradas verificadas. Relectura --verify-only no equivale a nueva ejecución. Guardar recibo, solicitud, SHA y evidencia. Estado NOT_EXECUTED para ambas pruebas propias hasta acceso real. No crear motor paralelo, no TX físico, no reset, no GUI SCREEN. Diferenciar framebuffer nativo WASM de RGB565 derivado del sistema completo. Sin sincronización física certificada.
