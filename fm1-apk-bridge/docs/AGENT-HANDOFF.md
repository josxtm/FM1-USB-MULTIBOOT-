# FAB-SYNC-002 — Encargos revisados
2026-12-15. Disponibilidad y acuse NO comprobados; no ejecutar trabajo concurrente sobre mismas rutas. Leer AGENTS.md y MASTER-PLAN primero.
## CODEXJOS FAB-CJ-002
Rama propia desde head revisado de #254. Alcance adapters/android/ y adapters/transports/midi/ únicamente. Inventario AVD/SDK/KVM/ADB, auditoría Mobile MCP y Network MIDI (pin/licencia/protocolo), preflight no destructivo, comparación ADB vs Mobile MCP y prueba virtual MIDI real si entorno autorizado. APK exacta identificada; no cambiar producción. Entregar comandos, evidencia y bloqueos, no activar CI ni fusionar.
## DOTJOS FAB-DJ-002
Rama propia, alcance docs/reviews/ y adapters/transports/usb/ exclusivamente. Auditoría independiente licencias/pines y viabilidad USB Gadget/Raw Gadget/QBridge, UDC, QEMU, guest Android, seguridad; sin elevar privilegios. Matriz de aceptación y revisión de procedencia; pruebas no privilegiadas cuando posibles. No duplicar CODEXJOS ni cambiar contratos.
## Dirección
Contratos, adaptadores instrumentales, sesión, revisión independiente y evidencia. Resolver versión de procedencia para MIDI virtual original antes de integración. Solicitar admisión central; no invocar otro consumidor. No merge ni cambios main.
