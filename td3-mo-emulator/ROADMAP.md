# Guion maestro v0.1 — TD-3-MO EMULATOR LAB
Cada fase se cierra con fuente/revisión, comandos, evidencia PASS/FAIL/SKIPPED, límites y artefactos identificados. No contar investigación como prueba ejecutada.
| Fase | Entrega | Puerta de aceptación | Estado inicial |
|---|---|---|---|
| F00 | Infraestructura, contrato, inventario | Rama, documentos, pruebas de contrato y lectura posterior | Preparada |
| F01 | Auditoría de fuentes y licencias | Fijar SHA, licencia por archivo/dependencia, builds reproducibles; seleccionar backend por evidencia | Pendiente |
| F02 | Motor analógico headless | Render WAV mono offline, determinismo por semilla, VCO/VCF/VCA, estabilidad y medidas | Pendiente |
| F03 | Extensiones MO | Caracterizar suboscilador, FM, ataque, decays, tracking, sweep, accent y muffler; mapear controles verificados | Pendiente |
| F04 | Secuenciador | Reloj, pitch, duración, rest, accent, slide, patrones y tracks; fixtures y pruebas de transiciones | Pendiente |
| F05 | MIDI/SysEx/USB lógico | Mensajes documentados, roundtrip de patrones, canales, clock/start/stop; USB virtual separado de hardware | Pendiente |
| F06 | CV/Gate/Sync | Eventos con unidad, polaridad y tiempo; límites de voltaje solo tras medición/documentación; sin puente físico | Pendiente |
| F07 | Calibración física | Capturas autorizadas, misma secuencia y posiciones; comparar afinación, envolventes, espectro y tiempos; tolerancias predefinidas | Pendiente |
| F08 | Integración FM1 | Adaptadores de contrato para QA, CONNECTION, LINK, PRACTICE; pruebas de intercambio y permisos independientes | Pendiente |
| F09 | QA musical y regresiones | Corpus propio, WAV/JSON con hashes, pruebas de casos límite, informe reproducible | Pendiente |
| F10 | Consolidación | Licencias, manual CLI, cobertura y limitaciones, revisión CHOA por vías existentes | Pendiente |
Prioridad: F01 -> F02/F04 -> F03/F05 -> F06 -> F07 -> F08/F09 -> F10. JC-303 es candidato comparativo, Acid-303 candidato analógico, TD-3 Commander candidato digital. Selección no definitiva. No importar binarios ni código hasta F01. Sin cambios físicos ni envío MIDI real sin autorización.
