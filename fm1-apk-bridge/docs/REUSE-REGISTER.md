# FAB-ADR-002 — Registro de reutilización v1.1
2026-12-15. Decisión de arquitectura, no aceptación de componentes. Ningún código externo importado, instalado ni ejecutado en esta revisión.
| Componente | Fuente | Función | Puerta de adopción |
|---|---|---|---|
| Mobile MCP | https://github.com/mobile-next/mobile-mcp | Control UI por agentes | Pin, licencia, AVD real, captura y acción repetible; limitar tools |
| Network MIDI Virtual Device | https://github.com/oscaracena/net-midi-vd | Servicio MIDI Android hacia host | Pin/licencia (GPL-3.0 indicada en investigación previa, confirmar), compilación, enumeración TYPE_VIRTUAL y bytes ida/vuelta |
| USB Gadget | https://github.com/surban/usb-gadget | Periférico USB Linux | Pin/licencia (Apache-2.0 indicada previamente, confirmar), UDC, permisos, enumeración en Android |
| Raw Gadget | https://github.com/xairy/raw-gadget | Alternativa USB experimental | Kernel/UDC, privilegios y compatibilidad QEMU demostrados |
| QBridge | https://github.com/maasir554/qbridge | Alternativa USB/IP | Auditoría de código, licencia y conexión real QEMU |
| ADB/UI Automator | https://developer.android.com/training/testing/other-components/ui-automator | Base y fallback | SDK, dispositivo AVD exclusivo, logs |
| Android Emulator Runner | https://github.com/ReactiveCircus/android-emulator-runner | Runner CI opcional | Reutilizar infraestructura existente; cuotas y KVM antes de ejecutar |
| Maestro | https://github.com/mobile-dev-inc/Maestro | Fallback declarativo | Solo si aporta cobertura no disponible |
| Mido/RtMidi | https://github.com/mido/mido | MIDI host opcional | Sin puertos físicos y sin sustituir el transporte Android |
| FM1 LAB | https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/233 | Backend central | Pin vigente, admisión y receipt real |
| TD3 LAB | https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/253 | Backend central | Gate nativo, contrato y admisión |

Cada dependencia tendrá URL, commit inmutable, licencia SPDX comprobada, hash de artefacto, coste, dependencias transitivas, comandos, resultado y evidencia. Estado inicial CANDIDATE_UNVALIDATED; no fijar versiones inventadas. GPL: preferir ejecución separada y revisar obligaciones de redistribución, no copiar código al núcleo sin revisión. No asumir que separación de procesos resuelve todas las obligaciones. No añadir servicios de pago. Sin permisos root nuevos por defecto.

## Límites técnicos
Mobile MCP controla UI, no transporta MIDI. Network MIDI requiere app compatible con TYPE_VIRTUAL: si filtro USB/BLE, usar QA identificada o bloquear, no modificar producción. USB Gadget necesita UDC real/virtual compatible y ruta hasta guest Android; gadget aislado no demuestra passthrough. USB/IP no garantiza integración AVD. Audio/LCD son resultados de backend únicamente según capacidad acreditada. No asumir streaming por replay.
