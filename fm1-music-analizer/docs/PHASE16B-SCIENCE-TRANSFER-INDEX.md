# FM1 MUSIC ANALIZER · Índice de transferencia científica · Fase 16B

05/12/2026 · Auditoría 030. `confidence:null` / `BLOCKED_FOR_SELECTION`. Objetivo ≥95 % de precisión y sensibilidad en dominio validado, no demostrado. Sin cambios de pesos, correctores o salidas de producción.

## Cierre formal: DUAL-BOUNDARY-232

**C · Rechazado como selector automático.** Se congela [el contrato original](DETTATO-DUAL-BOUNDARY-232.md), con +8/−0 en el ámbito de desarrollo de Tectonic y el acierto parcial de Bass House. Se mantiene el [negativo Settel 257](DUAL-BOUNDARY-ARCHIVED-257.md): el eco pasó todas las guardas y añadió un falso positivo (32/0/0 → 32/1/0). El [testigo de retardo 258](HELDOUT-DELAY-WITNESS-258.md) encontró el retardo global sin explicar el evento local. No recalibrar 232 con esos datos. Las primeras salidas, contratos, QA, trazas y negativo se conservan; una futura alternativa necesita evidencia distinta.

## Continuación

- [260](DETTATO-NEURAL-BRANCHES-260.md) y [262](CONTEXT-DELTA-262.md): **A · Diagnóstico neuronal**; donantes fuera de inferencia real. Interpretar por separado convolución y mezcla de alturas en 0–4.
- **CONTEXTUAL-CANDIDATE-AUDIT · B, línea experimental**: contrastar hipótesis con PCM original, candidatos Basic Pitch y activaciones Dettato sin emitir notas. Existencia de energía, altura, ataque, duración, fuente y evento nuevo son seis afirmaciones distintas. Si la evidencia no las permite separar, abstenerse.
- [263](CODEX-ARM64-NATIVE-QA-263.md): **A/E, QA técnico acotado**, no certificación física. [CI ligera del head Codex `2124696`](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47550927262): 113 pruebas superadas y una omitida. v0.2.0 experimental publicada y reproducible; no consta paquete v0.3.0 ni Dettato ARM64 validado en ese head. PR #119 permanece en borrador. No duplicar backend ni tocar rama, maestro, PRACTICE, firmware o hardware.

**Leyenda:** A diagnóstico · B experimental · C rechazado · D validado independientemente · E transferible. Un pase de instrumentación o QA no habilita un corrector.


### Fase 16B · Cierre 232 y diagnóstico por operador

[Índice de fase 16B](PHASE16B-SCIENCE-TRANSFER-INDEX.md). DUAL-BOUNDARY-232 queda **rechazado como selector automático** y congelado con el control Settel 257. [264](CONTEXT-OPERATOR-SPLIT-264.md) verifica paridad y distingue convolución temporal y mezcla de alturas en 0–4: trasladar solo la segunda rescata los picos del bajo en laboratorio, sin reproducir la pérdida inversa y con numerosos cambios colaterales; la interacción coherente D→P reproduce el contraste bidireccional. No usar donantes ni desactivar capas. CONTEXTUAL-CANDIDATE-AUDIT queda experimental, sin selección ni cambios sobre el motor. `confidence:null/BLOCKED_FOR_SELECTION`.

**Adaptación a FM1: cohorte pendiente.** La [base central](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/docs/fm1-practice/fm1-practice/knowledge-base/README.md) enumera 15 pistas documentales, no una lista canónica de 15 firmwares acordados. La [clasificación](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/docs/fm1-practice/fm1-practice/knowledge-base/knowledge/CLASSIFICATION.md) ayuda a verificar capacidades por versión. No certificar la matriz ni confundir reproducir notas/patrones con aproximar timbre o automatización hasta fijar la cohorte y fuentes. Sin cambios en PRACTICE.


### Auditoría posterior · v0.3.0 experimental publicada

[Informe independiente de v0.3.0](RPI4-V030-INDEPENDENT-QA-16B.md): [artefacto 15945643822](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47551801032/artifacts/15945643822), reconstrucción exacta desde `379de04`, SHA interior `5bd14ef1…497e`, 132 archivos verificados, 119 PASS y 1 omitida sobre la extracción x86-64. No incluye modelos ni wheelhouse y no acredita instalación en Raspberry Pi 4. En CI separado, Dettato ejecutó un sintético en Ubuntu ARM64 y Basic Pitch ONNX parcial pasó sin red en contenedor ARM64.


### 265 · Auditoría de contexto original, sin donantes

[CONTEXTUAL-CANDIDATE-AUDIT-265](CONTEXTUAL-CANDIDATE-AUDIT-265.md), **A · diagnóstico; C como validador automático**. Atenuar contexto remoto preservó el PCM local y cambió mapas, pero no creó picos ligados en los 12 auditados; el tope cronológico no expuso ningún objetivo corroborado de bajo. El censo posterior mostró cinco objetivos elegibles por brazo y cero tras el tope. Eco y reproducción deliberada idénticos dieron el mismo pico en las tres vistas. Ninguna identidad recuperada ni F1 válido: conservar como QA, no preferir solo vistas favorables. Nueva prueba requiere diseño de exposición ciego y evidencia diferente.


### Admisión de una cadena adicional

**BLOCKED antes de inferencia.** Se probó un derivado seco del arpegio de [EsoXLB-CPU](https://github.com/LMMS/lmms/blob/94363be152f526edba4e884264d891f1361cf54b/data/projects/demos/EsoXLB-CPU.mmpz), [Artistic 2.0 según LMMS](https://github.com/LMMS/lmms/blob/94363be152f526edba4e884264d891f1361cf54b/data/projects/demos/LICENSES.TXT). Copia aislada ZynAddSubFX, primeros cuatro patrones por posición y un compás de prerroll. En dos renders a 44,1 kHz estéreo float32, discreparon 30.717 de los primeros 440.000 frames (pico de diferencia 0,041256 FS). Plan SHA `4e277d14810bd3f791135c808280c57c415afd1e6af4f032a8395287bfd1e85b`. No se eligió una réplica ni se admitió como reserva; sin audio, proyecto o referencias privadas publicados.


### 266 · Contraste por carril y bloque

[PITCHMIX-LOCALITY-266](PITCHMIX-LOCALITY-266.md), **A · diagnóstico**. Los vecinos ±1/±2 de los primeros cinco bloques, trasplantados juntos, devuelven 6/6 y 8/8 picos en B→BM; los armónicos seleccionados no. No ocurre al aplicar un solo bloque en ambas ventanas ni se reproduce la pérdida en sentido inverso. La intervención cambia el mapa global y usa donantes aislados; no recuperar automáticamente, no silenciar carriles. Próxima prueba: evidencia de separación local a partir del PCM original, con fuentes próximas confundibles, exposición ciega suficiente y reserva independiente.


### 267 · Ajuste conjunto de octava y falsación de fuente

[OCTAVE-COMPETING-FIT-267](OCTAVE-COMPETING-FIT-267.md), **A · diagnóstico; C · rechazado como selector**. Censo ciego en PCM Tectonic exacto: 9 candidatas BP con RAW a +12/+24, 7 abstenciones y 0 altas; Dettato conserva 144/16/30, cero recuperaciones. Los parciales impares exclusivos reconstruyen una contribución grave, pero también **12/12 intermodulaciones y 12/12 ecos largos** sin nueva fuente. Gemelos de PCM idéntico no distinguen eco y disparo. Conservar vectores y salidas stock, no integrar ni repetir con otros umbrales. Próxima hipótesis debe aportar evidencia separada de novedad temporal o un reloj de referencia acústica admisible.


### 268 · Dos bancos secos, referencia de duración congelada

[DRY-GATE-RESERVE-PREFLIGHT-268](DRY-GATE-RESERVE-PREFLIGHT-268.md), **A · diagnóstico; PASS de admisión técnica**. Dos productores, mismo motor TripleOscillator; doble render con PCM idéntico y 26/26 testigos por supresión individual sin fuga. El soporte operativo termina medianamente +120,49 ms respecto al comando en Stanley y −123,25 ms en Xcalibur. No son correcciones: evaluar reloj de comando y apoyo acústico por separado. Sin inferencia en este corte; los contrafactuales son solo referencia. Congelar receta, SHA y controles; si se usan para ajustar no son reserva. Nada que incorporar a producción.


### Fase 16C · Aprendiz de candidatos y transferencia de contexto

[Índice 16C](PHASE16C-SCIENCE-TRANSFER-INDEX.md) y [contrato 269–270](FM1-CANDIDATE-LEARNER-DATA-CONTRACT.md). 264/266 se conservan como diagnóstico; 265 queda cerrado como selector. El aprendiz PCM (320 bytes de coeficientes+escala en float64) redujo FP en sintéticos, pero perdió positivos y aceptó copias no identificables. En Tectonic auditó 27 candidatos efectivos de Basic Pitch: nueve oportunidades retrospectivas completas, **cero altas con la logística**; la regla simple genera nuevos FP. Rechazado como selector, no reajustar en los mismos datos. La [cohorte funcional provisional de 15](FM1-PRACTICE-COHORT-16C.md) distingue importaciones y capacidades, sin modificar PRACTICE. Codex `85b0745` incorporó documentación hasta 268, CI 119 PASS+1 omitida; RC1 aún sin publicar en la revisión. Pi 4 física pendiente.
