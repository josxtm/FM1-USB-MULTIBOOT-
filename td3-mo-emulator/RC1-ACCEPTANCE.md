# TD-3-MO EMULATOR LAB — Aceptación RC1
Estado: ACCEPTED_OFFLINE_RC1. Fecha: 2026-12-15. Candidata de fuentes headless Linux, no release estable.
## Evidencias y decisión del director
- Revisión funcional ensayada por CODEXJOS: 39652299480b777ae4f434782d6b01502ee2d37d. Entrega documental y evidencias: eded69e5e45350ac6a0d95bc0c2bceb461f31feb, PR #255.
- Registros normal y optimizado: 132 pruebas distintas, 132 PASS, 0 FAIL/ERROR/SKIP en cada modo. El director cotejó los nombres con INT-005 (132 exactos; las 11 omisiones anteriores pasan).
- Director: recalculadas independientemente las 16 huellas SHA256 del manifiesto TD3-CJ-003/SHA256SUMS, 16/16 coinciden. Verificado el alcance de los cambios: documentación y evidencias, ningún cambio a motor, tests o puerta de aceptación. No se repitió la compilación nativa en el entorno director; WAV/F32/ejecutable de la nueva pista no están publicados como archivos y sus huellas se acreditan por registros de CODEXJOS.
- Build Acid-303 original a4b6d227000abaac707228fcf0f5f448b2519a92, nueve blobs y SHA256 histórico del ejecutable 25e4c3f2ebcf6bd4cfb7e9f4c215e1f5f61612bb22b7efc77e51f68b782bebd0, según validación CJ-003.
- Banco->panel->pista->motor nativo: 22000 muestras a 48000 Hz, 0 recortes, pico PCM16 4323, WAV SHA256 acbaa8c04a9f2ddb9e11cdc67e9a4e4ed7e0c0c4ec66791881a3f66b6ea16c11. Banco 64 slots y persistencia 7872 bytes SysEx verificados. Normal/-O e interno/USB lógico reproducibles. Ensayo de 120 s: protección de exportación de sesión reduce 1150053 muestras recortadas a cero, conservando F32. No es limitador de pistas ni elimina saturación del circuito.
- PR #255 fusionada únicamente en feat/td3-mo-rc1-consolidated, merge 05505a062568ce54f2e50a4e29eb3a966b2fcf94; árbol igual al de la entrega antes de actualizar la guía documental. PR #253 conserva la trazabilidad de integración, sin cambios a main ni consumidores.
## Catálogo de uso por otros módulos
| Función | Alcance aceptado |
|---|---|
| Audio | Acid-303 headless, 20 controles, WAV mono; sesión y pistas offline. No calibrado físicamente. |
| Banco / SysEx | 64 slots sintéticos, lectura/escritura, snapshot y panel bidireccional; sin puerto real ni firmware. |
| Secuenciador | Patrones, repeticiones, Track experimental, Accent/Slide/Tie/Rest; formato de pista propio, no Track Mode original. |
| Panel | Cuatro estados semánticos, Gate y cursor; no gestos exactos ni persistencia de pista. |
| Transporte | DIN/USB lógico, reloj 24 PPQ, Start/Stop/Continue del modelo experimental. No USB de SO. |
| CV/Gate/Sync | Eventos lógicos, objetivo relativo en octavas, sin tensiones ni circuitos externos. |
| Interop | Verificador de recibos, pines externos; escenario universal offline con LINK exacto y dos planes FM1. No ejecución simultánea de los motores FM1 ni alta en v1. |
| Puertos de filtro | No implementados como entradas/salidas eléctricas o de audio externo. |
## Uso reproducible
Rama canónica: feat/td3-mo-rc1-consolidated. Ver [guía Linux](docs/LINUX-RC1.md) y [evidencias originales](evidence/TD3-CJ-003/README.md).
```sh
cd td3-mo-emulator
sh tools/validate_rc.sh output/rc1-final
```
El entorno necesita el ejecutable compilado y las dependencias fijadas. No se ha instalado un servicio MCP, no hay endpoint remoto ni ejecución automática desde otros chats. Mantener el contrato central FM1 v1 intacto. Los cambios futuros de producto, calibración y admisión al laboratorio central son fases independientes de esta aceptación.
