# OPL2-ISOLATED-GATE-WITNESS-130 | Un rechazo corto con ataque corroborado

**PASS para QA de esta voz seca emulada. Ninguna regla de recuperación aprobada.** Esta ficha no valida música comercial, el FM-1 físico, un corrector de octava o la activación del consenso. `confidence:null` / `BLOCKED_FOR_SELECTION`.

## Hipótesis y protocolo

Tras el problema de repetición de [FUMIX 129](FUMIX-ARP-GATE-BANK-129.md), se conserva su patch OpulenZ seco en modo FM y se sustituye el arreglo por notas directas controladas. Una pareja corta/larga puede probar si una diferencia de comando tiene un efecto verificable en el WAV y permitir corroborar un candidato corto descartado. El método no usa las referencias en inferencia ni adjudica el gate de un arpegiador real desde el piano roll. Los nuevos eventos son sintéticos; no representan una secuencia atribuible a mpxvm.

- [Proyecto original FUMIX 313 de mpxvm, ficha CC BY sin variante declarada](https://lmms.io/lsp/24078). Usar el instrumento de la pista seca T2 según 129, plantilla SHA-256 `9c2725dfa72cca62a6a980a154bfbdb9d27bf8410bcd4aa1cf297b7fa21e5de4`. Conservar operadores, `fm=1`, base, enrutado seco; apagar arpegiador y sustituir arreglo por una nota por render. No distribuir patch, MMP ni audio.
- 110 BPM a 48 ticks/negra, inicio tick96, gate de 5 o 18 ticks (56,818 o 204,545 ms), velocidad del evento LMMS 100, cuatro valores de altura esperada bajo el modelo de base del instrumento 43,52,64,76. Piano roll: altura esperada +24; exigir corroboración acústica independiente en vez de transponer la salida. Ocho clips, dos procesos por clip. Mismo comando LMMS 1.2.2 que 129, oversampling 1, 44,1 kHz float32 estéreo. Fallar si cualquier réplica completa difiere o hay saturación.
- Hipótesis causal: si aparece una diferencia corta/larga antes de fin corto −15 ms, no usarla como testigo temporal. Extraer la primera diferencia binaria y diferencial RMS en bloques de 220 muestras ≥1e−4 FS. No interpretarlos como Note Off. Definir inicio/fin **operacionales** por primer/último bloque RMS ≥ máx(5e−5 FS, 1% del pico RMS de 5 ms dentro del comando); fin en borde posterior de bloque. No equivale al fin perceptual.
- Corroborar el período en 36 ms comunes a ambos gates (centro +29 ms desde comando): FFT Hann, picos ±3%, pico relativo ≥0,28 del máximo 27–8000 Hz, autocorrelación normalizada ≥0,70 al lag interpolado. Probar solo referencias esperada y ±12 por protocolo; bloquear la etiqueta acústica si no hay exactamente un candidato. No usarlo para arreglar la altura detectada.
- Recortar cada render a 0,8–1,9 s sin desplazarlo; concatenar en orden altura creciente y corto antes de largo, añadiendo 0,9 s de silencio digital a cada clip. Congelar PCM y referencias antes de inferir. Comparación uno a uno comprobada con mir_eval: inicio ±50 ms, fin ±máx(50 ms, 20% de la duración), y coincidencia de altura exacta en cada eje. El motor propio se ejecutó en modo melódico, no exportación/drums.

## Resultados

Ocho entradas repitieron PCM íntegro. Se corroboró en las ocho un período único una octava por debajo de la altura calculada para el despacho, dentro de los tres candidatos prefijados. Los dos multiplicadores 0 del patch son coherentes con relación 0,5 en [el código de OpulenZ v1.2.2](https://github.com/LMMS/lmms/blob/v1.2.2/plugins/opl2/opl2instrument.cpp), pero no se varió un operador aisladamente ni se inspeccionó el registro de despacho en vivo. No identificar la causa únicamente por esa concordancia; no generalizar la octava.

Las cuatro primeras diferencias de PCM aparecieron en frame nativo 50.432, **−4,145 ms** respecto al fin corto ideal; el inicio del bloque diferencial RMS fue −5,324 ms. El fin operacional del clip corto fue **+9,642 ms** respecto a su comando, y el del largo **+11,575 ms**; diferencia corta/larga del fin operacional +149,660 ms. No confundir la primera diferencia, el final de comando ni la envolvente. [131](OPL2-BUFFER-GATE-DISPATCH-131.md) prueba que no es un offset fijo dentro de la propia cadena.

| Motor, ocho identidades de período corroborado | Inicio TP/FP/FN · F1 | Completa TP/FP/FN · F1 |
|---|---|---|
| Dettato RAW/REPAIR/GROUPED (cada etapa) | 8/0/0 · 100% | 8/0/0 · 100% |
| Basic Pitch 0.4.0 ONNX | 7/2/1 · 82,35% | 1/8/7 · 11,76% |
| v2.77 melódico | 4/11/4 · 34,78% | 4/11/4 · 34,78% |

Mismos conteos contra el final del comando o el fin RMS en esta tolerancia, no equivalencia de endpoints. Precisión/sensibilidad: Dettato 100%/100% en este control; Basic Pitch 77,78%/87,50% (inicio) y 11,11%/12,50% (completa); v2.77 26,67%/50% en ambos. No se observaron pérdidas ni ganancias de identidad entre etapas Dettato; observador dejó salidas stock intactas. En las siete notas de Basic Pitch con ataque válido, las colas superaron el final RMS entre **26,04 y 281,18 ms**: tocar la duración mínima global o añadir ataques no soluciona esos finales. Con altura nominal del piano roll o expectativa antes del multiplicador, ninguno de los tres motores casa eventos; no es una licencia para transponer otros bancos.

**Caso de QA para recuperadores cortos:** gate directo 56,818 ms con período MIDI 64. Único rechazo primario del lote: nueve tramas, con inicio **+3,53 ms** respecto al inicio operativo y final candidato **+38,18 ms** respecto al fin RMS; no se emite en Basic Pitch stock y tiene una detección válida de Dettato. Su pareja larga sí se emite. No se insertó la nota, no se ajustó el mínimo ni se transfirió una regla entrenada en este ejemplo. La puntuación de activación no se interpreta como probabilidad.

## Ejecución y huellas

- Dettato 2.0.1/Torch 2.7.1 CPU: 77,54 s y 1.584,6 MiB; Basic Pitch ONNX Runtime 1.20.1 CPU: 0,464 s y 254,6 MiB tras cargar sesión; v2.77 stock en PCM estéreo16k con BPM fijo: 3,204 s y 430,6 MiB. Comparación de calidad acotada; los tiempos son de estos ejecutores.
- Plan `f4297f4e3611a06587333c8e2794bf89c0937dce3a9def9c8a67081e310badcd`; congelación `c52e25bd088efc0c0bed0fd66f03c6907dc83a11c07b9f75ba79396805a7510d`; referencias `2c4bda17d0ffad6d9135c6526e6f1ff36c91ba43917a4b748d881b227e04917e`; WAV `c1e67a0f8d7c1a631a7e19e7036ec2f59184c8202bfbf5a9f3360b409ee79d27`; PCM `0b9ef80d152dcd1afa9995fbe0d6f479bd71006ee6094985cd4619340fa0b318`.
- Entrada BP mono polifásica 22,05 kHz `27b28681b0d7403a4765b71f631f2b143e5961edee0ca2e76c3901a31813bc01`, modelo ONNX `2c3c1d144bfa61ad236e92e169c13535c880469a12a047d4e73451f2c059a0ec`; entrada v2.77 `0a443f447bee7b27c3e7136db5d1e542e5a08f561405525964f46544c73c8e31`; métrica `1e3ae81c21fa27884b7418dcb8eb0fcdd2962a36d49b87406928dc6acacb0e6a`.
- Python, NumPy, SciPy y mir_eval; LMMS GPL-2.0-or-later, Basic Pitch Apache-2.0, se conserva Dettato bajo los términos de su revisión auditada y sin redistribuir pesos. Maestro privado y rama de Codex sin modificaciones.
