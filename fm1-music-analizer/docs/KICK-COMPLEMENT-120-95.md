# KICK-COMPLEMENT-120-95

04/12/2026 · External Intelligence Fase 11 · duración de notas y enmascaramiento por percusión.

**PASS para reproducir el diagnóstico. BLOCKED para integración.** La parte grave del bombo no explica por sí sola el fallo de Basic Pitch. En Momo64, a igual RMS del componente añadido, el grave aislado dejó 26 notas completas correctas y su complemento, 2. En otro arreglo y con otro sintetizador, la diferencia fue 7 frente a 6. Esto no identifica por sí solo si la causa es un transitorio, un armónico o una interacción en el modelo; tampoco justifica un filtro global.

## Protocolo reproducible

1. Reutilizar A y K de [Momo64, corte 94](MOMO-DOUBLE-BASS-KICK-94.md), con PCM de las vías verificado. K es el mismo bombo en todas las variantes, A es el bajo sin cambios. Los 46 comandos de dos tramos se conservan; no son una reserva nueva.
2. En cada canal estéreo a 44,1 kHz usar `scipy.signal.firwin(4097, 120, fs=44100, window="hann")`. Convolución centrada `fftconvolve(K, h[:,None], mode="same", axes=0)`. L es el resultado; H = K−L. Reconstrucción L+H con error máximo 5,56e−17 en float64 para ambos tramos. El FIR es no causal, con soporte de ±46,44 ms y posible preoscilación; H no es una banda ideal. Guardar sumas PCM float32 una sola vez; no aplicar el filtro a A.
3. Condiciones: A seca; AK=A+K; AL=A+L; AH=A+H; AE=A+L×RMS(H)/RMS(L) (factor 0,537066, sin amplificar); AR=A−K; AS=A+K con solo K retrasado 4.793 muestras (108,68 ms), sin recortar energía al final. AR conserva espectro y RMS individuales de K, no la interferencia de fase en la suma.
4. Contraste de transferencia: *Tectonic* de Farbro ([fuente y licencia](https://lmms.io/lsp/index.php?action=show&file=1327)), pista 8 base cero de la misma versión LMMS, TripleOscillator. Usar las primeras 306.688 muestras del tramo congelado a partir del compás 8, y puntuar inicios dentro de `[0.5, 306688/44100−0.5)`, tanto de detecciones como de las referencias (28 comandos). Usar K del segundo fragmento de Momo64 y ajustar K por RMS relativo al bajo para igualar la razón usada en ese fragmento; todas las variantes Farbro, incluida A, usan la misma atenuación anticlipping 0,191762. No es un conjunto de bombos independiente ni una nueva composición en la historia del proyecto; sí son mezclas nuevas con otro bajo y autor.
5. Basic Pitch Python 0.4.0/ONNX Runtime 1.20.1 CPU, pesos fijados en el corte 94; mismo decodificador y umbrales, con 11 frames mínimos, ON 0,5/frame 0,3. Tolerancias de 50 ms de inicio y máx(50 ms, 20 % del gate) al final, altura exacta, asignación uno a uno comprobada con mir_eval. Se puntúa el final de comando, no la cola audible. En Momo64, A/AK reproducen exactamente cada evento del corte 94. No se repitió Dettato ni se retocó v2.77.

## Resultado

Cada celda: TP/FP/FN de inicio · TP/FP/FN de nota completa.

| Condición | Momo64 (46) | Farbro (28) |
|---|---|---|
| A | 37/37/9 · 31/43/15 | 20/0/8 · 17/3/11 |
| AK | 8/18/38 · 0/26/46 | 7/4/21 · 4/7/24 |
| AL | 31/22/15 · 20/33/26 | 14/4/14 · 5/13/23 |
| AH | 16/25/30 · 2/39/44 | 9/5/19 · 6/8/22 |
| AE | 33/27/13 · 26/34/20 | 13/4/15 · 7/10/21 |
| AR | 10/24/36 · 2/32/44 | 6/4/22 · 4/6/24 |
| AS | 19/10/27 · 14/15/32 | 8/4/20 · 7/5/21 |

- En Momo64, AE frente al bajo seco conserva 21 finales válidos, pierde 10 y gana 5; en Farbro conserva 6, pierde 11 y gana 1. AH pierde 30 y 12 identidades de nota completa respectivamente. AS reduce los falsos positivos frente a algunas condiciones, pero pierde 22 notas completas originales de Momo64 y 10 de Farbro. No es una corrección.
- Antes de decodificar, referencias con al menos un pico real de onset ≥0,5 dentro de 50 ms y misma altura: Momo64 A 45/46, AK 17/46, AE 41/46, AH 27/46; Farbro A 20/28, AK 5/28, AE 12/28, AH 10/28. Estos máximos solo se usan para diagnóstico: la caída de actividad previa descarta que todo el efecto se origine al aplicar las máscaras del decodificador. No son probabilidades ni demuestran que todos los errores restantes se deban al decodificador.
- Reataques completos en Momo64 (19 comandos consecutivos de igual altura): A 12, AK 0, AL 6, AH 2, AE 12, AR 0, AS 7. El tramo Farbro no aporta controles de gate contiguo bajo esa definición.
- No medir transferencia como comparación de métricas entre dos productores mezclados: el detector recibe dos registros, dos ganancias comunes y dos cadenas distintos. **Abstenerse** de autoecualizar, restar percusión o corregir final en una mezcla desconocida. Dejar `confidence:null` y `BLOCKED_FOR_SELECTION`.

### Integridad y custodia

SHA-256: plan original `5c5634e0df580b43450fd70927a1bd7942935cc46919f1c5ee72e255e879cbda`; lock original `1fcf5f677c580f696bcfdca34c8f1beb20dcbdf1b30bb3fb4e011458a0cdfbae`; resultados originales `c814b3c26954aa321a14822a56303d0e1bb549dcdf2c9e1b93095f4a1206c87e`; lock ampliado `7d6952f9b7329339a1b7e4578086713f4fd77e527ebd4c8fb6be63fc3c0df7ac`; resultados ampliados `68b79958549e8437af7d6199b2207035ed6f45f24030dd5f97bd4d21cc5a64ff`; WAV de pista 8 Farbro `9cd061c25b88590c4019a925e895dc6da0bc4ff68541ee2a492fa357c3fd1191`; referencias Farbro `84c2c7a60ed73e096b4d1545a1f16e2b2e6a0f2834264a4a81f9acc957b76386`. Las matrices, eventos y WAV no se publican. No cambia el maestro ni la rama de Codex.
