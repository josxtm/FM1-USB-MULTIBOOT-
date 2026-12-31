# FM1 APK BRIDGE — FAB-001

**Estado (2026-12-15):** infraestructura reorganizada v1.1, reuse-first; no hay runner Android ejecutado ni E2E acreditada. **Rama aislada:** `feat/fm1-apk-bridge-foundation` desde main `11d3ecb6d285c854a27979e99fe929cd6a28c0ad`.

## Misión
Módulo transversal, headless y reutilizable que conecta APK Android reales con laboratorios instrumentales existentes. No emula firmware, no reemplaza motores, no activa hardware ni reescribe APK de producción.

## Fuentes de autoridad y dependencias
- Arquitectura del universo: `FM1-UNIVERSE.md`, `FM1-UNIVERSE.json` y `AGENTS.md` del main auditado.
- Plan heredado: [SEQTIK VIRTUAL LAB congelado](https://github.com/josxtm/SEQTIK-ANDROID/blob/665483843c1cd7abf7d0205f33b26eb18aa6add6/docs/virtual-lab/MASTER-PLAN.md).
- FM1 EMULATOR LAB: [candidato #233](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/233) (5 perfiles nativos/4 WASM, **sin merge**). Acceso y capacidad por consumidor requieren admisión. No habilitar envío de eventos invocando E06 de otro módulo.
- TD-3-MO: [candidato #253](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/253), 121 PASS/11 SKIP según informe PR; ejecución nativa completa pendiente.
- SEQTIK es consumidor opcional y no dependencia del bridge.

## Niveles de evidencia
1. UI black-box de APK exacta en Android AVD: instalar por SHA256, cert/package/version, UI Automator/ADB, screenshot, logcat.
2. MIDI funcional: capturar datos realmente emitidos (APK de QA instrumentada claramente distinguible, o dispositivo admitido), traducir sin pérdidas a contrato existente, recoger receipt del motor central.
3. Paridad de transporte producción: APK exacta detecta dispositivo USB/BLE admitido. `TYPE_VIRTUAL` no equivale a `TYPE_USB`; no PASS sin dispositivo/driver/acceso demostrados.
4. Capturas LCD/audio: solo capacidades respaldadas por perfil y acceso, sin afirmar render o fidelidad física indiscriminadamente.

## Arquitectura
`APK real -> AVD existente/Android SDK -> automation adapter (Mobile MCP candidato / ADB fallback) -> transport adapter (Network MIDI candidato / QA trace / USB experimental) -> host bridge (Python stdlib, JSONL y validación) -> [FM1 LAB dispatcher | TD3 LAB adapter] -> receipt + evidence`

La interfaz de herramientas puede publicarse posteriormente como servidor MCP local (tools/resources/prompts), pero el protocolo de datos no dependerá de MCP. Separar control-plane (instalar, lanzar, acciones), data-plane (trazas/replay autorizados) y evidence-plane (artefactos inmutables, hashes).

## Capas previstas
- `contracts/`: esquemas FAB_SESSION_V1, FAB_TRACE_V1, FAB_CAPS_V1 y FAB_RECEIPT_V1.
- `adapters/android/`: Mobile MCP candidato, AVD/ADB/UIAutomator base y fallback.
- `adapters/transports/midi/`: Network MIDI Virtual Device candidato prioritario.
- `adapters/transports/usb/`: USB Gadget/Raw Gadget/QBridge, ruta experimental independiente.
- `adapters/instruments/`: delegación a central existente por perfil y admisión, nunca motor alternativo.
- `bridge/`: validación, session routing, backpressure, rechazos, oráculo.
- `tests/`: esquemas, fixtures, negativas, replay, UI y E2E segregados.
- `evidence/`: manifests por ejecución; no subir APK privadas ni firmwares a repositorio público.
- `docs/`: plan, riesgos, asignación de agentes y puertas.

## Reglas de seguridad y reproducibilidad
No permisos de host ni root por defecto. ADB import/export local por defecto; red loopback solo autorizada y autenticada. Puertos físicos TX denegados por defecto. Limitar payload, cuota, sesiones, tiempos, origen y capacidad. No usar eventos MIDI sintéticos para acreditar capturas reales. Parar ante overflow, hash distinto, capacidad ausente, pérdida o error de firmware. Estado en fallos: `FAIL`, `BLOCKED`, `NOT_EXECUTED`, nunca `PASS` por expectativa.

## Primeros pasos
1. Preflight de ADB/SDK/AVD/KVM/runner GitHub; identidad APK y disponibilidad de binarios.
2. Tests contractuales offline sin tocar máquinas externas.
3. UI black-box con APK original por SHA.
4. Auditar Mobile MCP y Network MIDI; comprobar UI y MIDI virtual real, o QA identificada si no compatible. USB avanzado no bloquea MVP.
5. Primera nota C4 hacia perfil FM1 autorizado con receipt auténtico.
6. TD-3-MO sólo tras su gate nativo.

No se han realizado pruebas de ejecución en esta fase. Ver `docs/MASTER-PLAN.md` y `contracts/README.md`.

## Reorganización v1.1
Ver [registro de reutilización](docs/REUSE-REGISTER.md), [encargos revisados](docs/AGENT-HANDOFF.md) y [guion maestro](docs/MASTER-PLAN.md). La selección es condicional: no hay dependencias externas instaladas ni validadas. No se crean motores nuevos. ADB sigue disponible si falla Mobile MCP. No confundir MIDI virtual con USB. La procedencia de MIDI virtual original necesita extensión explícita del contrato antes de su uso.
