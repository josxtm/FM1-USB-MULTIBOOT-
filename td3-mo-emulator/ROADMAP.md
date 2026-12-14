# Guion maestro v0.1 — TD-3-MO EMULATOR LAB
Cada fase se cierra con fuente/revisión, comandos, evidencia PASS/FAIL/SKIPPED, límites y artefactos identificados. No contar investigación como prueba ejecutada.
| Fase | Entrega | Puerta de aceptación | Estado inicial |
|---|---|---|---|
| F00 | Infraestructura, contrato, inventario | Rama, documentos, pruebas de contrato y lectura posterior | Validada localmente |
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

## Avance comprobado 2026-12-14
- F01 auditoría inicial de 5 repositorios; revisión de dependencias completa pendiente.
- F02 referencia DSP ejecutada; Acid-303 bloqueado en checkout, no compilado.
- F03 suboscilador y controles de referencia parciales; control MO real no calibrado.
- F04 secuenciador normalizado y memoria sintética probados; tracks y timing real pendientes.
- F05 0x77/0x78 y trazas MIDI virtuales probadas; códec original copiado, adaptador sin ejecución; USB real y virtual de sistema pendientes.
- F06 gate lógico por muestras; CV/Sync eléctrico y transportes pendientes.
- F07 sin prueba física.
- F08 capacidades JSON y propuestas documentales; adaptación universal no ejecutada.
- F09 12 pruebas locales PASS, 2 pruebas de códec preparadas no ejecutadas; QA físico pendiente.
- F10 no cierre integral.

## Avance adicional — 2026-12-14
F02/F03: native C++ adapter and Python request validation prepared; 20 controls mapped to upstream symbols, not calibrated MO controls. Stub-only smoke PASS; real native compile remains blocked. F05/F06: 24 PPQ MIDI clock and Start/Stop, 2/24/48 PPQ logical pulse traces, pitch in octaves and gate/accent/slide; 6 tests PASS. F09: 3 additional native contract tests PASS; 2 stub checks PASS, not DSP validation. F07/F08/F10 remain open.

## Nueva evidencia conjunta — 2026-12-14
F04/F05: códec MIT original recuperado localmente y blob exacto verificado; 2 pruebas pendientes superadas, más flujo sintético banco -> SysEx -> audio/trazas. F08: interfaz de sesión propia lista para ensayos, no integración efectiva con FM1. F09: 30/30 tests en una única ejecución. F02/F03: Acid-303 aún sin compilar; reconstrucción exacta de fuente extensa pendiente. F07 y F10 abiertos.

## TD3-CJ-001 · 2026-12-14

- F01 y F02 avanzan con checkout limpio, nueve blobs cotejados, dos compilaciones y render nativo reproducible. Sigue pendiente cualquier redistribución del ejecutable.
- F03 y F09 cuentan con [resultados medidos](evidence/TD3-CJ-001/README.md) de 20 controles, afinación, estrés, recorte, determinismo y equivalencia entre pasos y SysEx sintético.
- Pendientes de F03/F07 quedan las curvas físicas de los controles y tolerancias frente a capturas autorizadas. F08 y F10 siguen abiertos.

## TD3-CJ-002 · 2026-12-14

F08 y F09 cuentan con la [regresión conjunta y la verificación de recibos nativos](evidence/TD3-CJ-002/README.md). F10 dispone de v0.1.0-RC1 y procedimiento Linux reproducible para revisión. Siguen pendientes un perfil FM1 compatible y la validación física autorizada. No se publica una versión estable.

## Estado vigente RC1 — 2026-12-15
Referencia funcional ensayada: 39652299480b777ae4f434782d6b01502ee2d37d. [Aceptación virtual](RC1-ACCEPTANCE.md), [validación original](evidence/TD3-CJ-003/README.md).
| Fase | Estado vigente y criterio restante |
|---|---|
| F00 | Infraestructura y contrato local probados. Alta descriptiva #244 separada. |
| F01 | Acid-303 y Commander fijados, licencias AGPL-3.0/MIT y nueve blobs comprobados; no redistribución de binarios. |
| F02 | Motor Acid-303 compilado y probado; WAV mono, determinismo, 44.1/48/96 kHz. |
| F03 | 20 controles con pruebas software; curvas y equivalencia MO física pendientes. |
| F04 | Secuenciador, banco 64 slots, panel y pistas experimentales probados. Formato Track original no emulado. |
| F05 | MIDI/SysEx virtual probados; USB de sistema operativo y puerto físico no implementados. |
| F06 | CV relativo, Gate, Sync lógico probados; niveles eléctricos y entradas analógicas no acreditados. |
| F07 | Pendiente calibración física autorizada. |
| F08 | Propuesta offline y LINK exacto probados; dos FM1 planificados, no ejecutados; alta FM1 v1, servicio compartido y adopción consumidores pendientes. |
| F09 | 132/132 pruebas por modo, 0 omisiones; render nativo de pistas y estrés. Corpus/calibración física separados. |
| F10 | RC1 virtual aceptada; difusión documental y respaldo sujetos a protocolo, no release estable. |
No se modifica el objetivo histórico ni se afirma cierre de F07/F08 físico/operativo. La siguiente fase requiere autorización y criterios independientes.
