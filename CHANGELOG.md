# Cambios

## 0.1.0 · 2026-12-31

Primera revisión local. Lector FMX adaptado, DSP Wasmi, API estéreo, CLI offline y siete pruebas. La primera batería de cinco se amplió con estéreo intercalado y entradas inválidas.

## 0.2.0 · 2026-12-31

Validación del sintetizador original con el DSP intacto. Nuevo adaptador Rust/C, banco espectral y temporal, aplicación Java ARM64 con importación por huella y 30 controles. Se incluyen registros de medición y APK de prueba firmada. Entrega independiente sin integración de producto.

## 0.3.0 · 2026-12-31 · FM1-FLOW-LAB-002

Se incorpora WAMR AOT con verificación de huella, selector Wasmi/WAMR, mezcla de 1, 2, 4 y 8 instancias, Oboe, colas nativas y telemetría copiable. El nuevo test mantiene 16 notas por pista durante 46.060 bloques. Se conserva el instrumento sin cambios y se separa la carga del archivo privado del paquete público.

## 0.4.0 · FM1-FLOW-LAB-003
- Rack de 32 pistas; trabajadores persistentes con instancia y exec_env propios, barrera por bloque y mezcla determinista. Secuencial sigue disponible.
- Optimiza solo suma del bloque cero de pista sin gates; mantiene render DSP y colas de efectos.
- TEST SILENCIOSO silencia al final del callback, no detiene Oboe ni el productor.
- Telemetría gates aceptados, p99, ventanas, frames, latencia estimada Oboe, FIFO y térmica.
- Identidad experimental separada para preservar 0.3.0. Pines FMX/AOT y dependencias sin cambios en versiones.

## 0.4.1 — FM1-FLOW-LAB-004
Auto Benchmark WAMR AOT silencioso, matriz compatible CPU, duración, enfriamiento/guards, checkpoint local por campaña, reanudación/reintento no destructivos, progreso global y ZIP local con CSV/JSON/HTML/metadatos. Motor nativo de 0.4.0 byte idéntico. 47 controles JVM y MIDI PASS; Android físico pendiente.

## 0.5.0 — FM1-FLOW-LAB-005
Perfiles referencia/productor participante/afinidad optativa, propiedad fija en franjas equilibradas, AUTO workers por carga/evidencia local, telemetría de scheduler y lanes, campaña focalizada y evaluación RT explícita. Preserva DSP/pines, WAMR/Wasmi/Oboe, benchmark local. 512000 valores A/B exactos; 61 JVM + MIDI, compilación ARM64. Físico pendiente.

## 0.6.0 — FM1-FLOW-LAB-006
Ciclos A/B referencia 0.5/candidato, esperas acotadas y telemetría en slack, STOP adelantado en candidato, trazas FLC6 por productor/callback, profundidad con offset, gap epochs, contabilización fase stop, secuencias originales 16/32, guardado/exportación y decoder local. 854016 valores comparados exactos, 70 JVM + MIDI, prueba FIFO y correlación sintética. Android físico pendiente.

## 0.7.0 — FM1-FLOW-LAB-007
Ruta 8/2 stress fuente exacta 0.5.0, 16/2 SCORE-006 ciclo 0.6, campaña final dos ensayos, evaluación comparabilidad y trazas, escucha voluntaria acotada y registro separado. Adaptador experimental versionado y ejemplo 16 pistas/520 eventos/32 overrides, host A/B 466944 valores exactos. 81 JVM + MIDI, compilación ARM64. No SEQTIK.
