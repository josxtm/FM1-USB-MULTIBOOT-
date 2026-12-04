# RESTORE-RAW-END-SPATIAL-118 — prueba causal estéreo

**Fecha:** 2026-12-04. **Fase:** 14 científica. **Estado:** FAIL como corrector. **Reserva musical con etiquetas:** BLOCKED. Sin cambio de motor, maestro, PR ni configuración. `confidence:null` · `BLOCKED_FOR_SELECTION`.

## Hipótesis y protocolo

¿Puede una pista estéreo distinguir el final del componente tonal original aunque persistan parciales de otra fuente? Se estudió el cambio de **dirección espacial** de los parciales complejos, no una caída de amplitud o un salto de fase. Neon Skyline solo es desarrollo, Saber T/H solo diagnóstico anterior, y los fragmentos de Oestmann son un censo sin referencias leídas. No se usaron notas de referencia para producir propuestas.

Entrada: PCM estéreo físico y relación única Dettato v2.0.1 RAW → REPAIR → GROUPED. Considerar solo una extensión de 145–450 ms, duración RAW ≥115 ms, diferencia de inicio ≤25 ms, fundamental 90–450 Hz, tratamiento individual sin conflicto de la misma altura (solapamiento >8 ms en la zona desde 10 ms antes del final RAW hasta final GROUPED). En datos insuficientes, mono, conflicto, incompatibilidad geométrica o poca identificabilidad: abstenerse. Salida de prueba: final RAW original o conservar GROUPED intacto, sin tocar altura, ataque, clasificación u otros eventos.

1. Proyectar los seis primeros parciales en Hann de 52 ms, centros −82/−67/−52/−37 y +37/+52/+67/+82 ms respecto al borde. Dos sondas a ±0,39×f0 miden fuga. Admitir un parcial si supera 8×la mayor fuga, 1,2 % del parcial dominante y potencia absoluta 1e−7 (PCM normalizado a escala completa, no como criterio suficiente).
2. Con ≥3 parciales, estimar el eje estéreo por SVD de vectores complejos normalizados del lado previo. Exigir ≥95 % de energía singular en el primer eje. Comparar medianas por parcial paralelo (A) y ortogonal (O).
3. Exigir en ≥3 y ≥75 % de los parciales: A_post≤0,10 A_pre, O_post≥0,20 A_pre, O_post≥2 A_post y A_pre≥9 O_pre. No hay selecciones de umbral por reserva. Base evaluación de comando: emparejamiento uno a uno altura exacta, inicio ≤50 ms y final dentro de máx(50 ms, 20 % de duración). El final de comando no se equipara al audible.

## Resultados

| Conjunto y alcance | Eventos GROUPED | Pasa geometría sin conflicto | Propuestas | Inicio TP/FP/FN, antes = después | Nota completa TP/FP/FN, antes = después |
|---|---:|---:|---:|---:|---:|
| Neon, tonal, desarrollo | 115 | 0 | 0 | 115/0/8 | 104/11/19 |
| Saber T, render de diagnóstico | 52 | 2 | 0 | 52/0/0 | 32/20/20 |
| Saber H, control pareado | 32 | 0 | 0 | 32/0/0 | 13/19/19 |
| airstream_crater, ciego | 121 | 2 | 0 | No medido | No medido |
| DDA02, ciego, mismo autor | 67 | 0 | 0 | No medido | No medido |

Cero identidades ganadas/perdidas en todos los conjuntos **puntuados**. Las siete prolongaciones conocidas de Neon (205–272 ms) no prueban rechazo acústico: su registro MIDI era 24–33, por debajo del mínimo de 90 Hz. Los cuatro candidatos naturales evaluados de Saber T y airstream_crater no alcanzaron tres parciales resueltos. Los T/H de Saber no son dos reservas ni hubo etiquetas de Oestmann. Coste del proponente por fragmento real en la ejecución (incluye lectura de PCM/traza, no inferencia): 0,009–0,030 s CPU.

Se ejecutaron 30 controles sintéticos congelados: aumentos/reducciones de ganancia local, tono continuo, dos fuentes, señal común a dos canales, desaparición, contaminante no armónico, paneo y conflicto. Ninguno produjo propuesta. El positivo no pasó con separación de paneo moderada. Un contraste posterior, sin cambiar la regla, construyó tres pares de PCM idénticos: relevo de dos fuentes de igual altura entre canales frente a una sola fuente continua con paneo automatizado. Los seis parciales de los tres pares superan la prueba espacial y **las dos explicaciones reciben la misma propuesta**. Esto verifica funcionamiento interno del proponente pero revela tres falsas intervenciones sobre tres negativos con PCM indistinguible. No es calibración ni un recuento de falsos de producción; demuestra por qué el paneo por sí mismo no puede resolver el final de una identidad en una mezcla desconocida.

## Reproducción y decisión

- Plan previo SHA-256 `48266b3004ce6a2c4e9f8eda0c8ab97769805c062f6bf7f7684ed094ae5675bd`. Regla `25908a5425ca5af1384eb811e0e5b1552b2fb2bd6fc64df78f22736db7238c58`. Ensayo `b921ba88ca1c3331d21d874f0f39009f8412454893d7dd7ef8f52040c5dc2552`. Contraste posterior `f4f8538dd2e36235e9142a4dd28303f49a84652fc7367acb1b5da8e463910062`. NumPy 2.3.5, SciPy 1.17.0, BLAS de un hilo, sin red ni nueva inferencia.
- Vector de par indistinguible: 48 kHz, MIDI 48/56/63, (u=sum_{h=1}^6(0,45/h)sin(2pi h f_0 t+0,21h(1+p/100))), (x=operatorname{clip}((t-0,45)/0,024,0,1)). PCM ([(1-x)u,xu]). Entrada RAW 0,05–0,45 s, GROUPED 0,05–0,70 s. Los hashes f32le de los tres vectores sintéticos están en el manifiesto.
- Fuentes y licencias: [Neon Skyline](NEON-SKYLINE-RENDER-REPRODUCTION.md); [Saber T/H](ATOMIC-DUAL-SIGNATURE-115.md), inventario BSD sin versión; [Oestmann A/D](BASELINE-OPPORTUNITY-CENSUS-117.md), CC0 según su autor. Sin medios, notas privadas, código ni pesos en esta transferencia.
- No integrar ni relajar el dominio del proponente para recuperar el resultado. La evidencia espacial puede servir para localizar conflictos cuando hay pistas aisladas o procedencia de enrutamiento verificable, pero no para certificar por sí sola el final RAW, el final de comando, una fuente nueva o una nota breve. Un nuevo enfoque de mezcla necesitaría evidencia independiente del paneo y validación de bajos reales. Conservar como negativo reproducible.
