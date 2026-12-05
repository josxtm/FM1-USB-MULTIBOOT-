# LOCALIZED-HARMONIC-FLUX-261 | Flujo local a dos resoluciones

05/12/2026 · Fase 16 · RECOVER-MISSING-RAW. **FAIL como testigo de ataque.** No corrobora ninguno de los nueve ataques de bajo en las mezclas MilkyGoose ni en el bajo aislado. En controles sintéticos marca modulación de amplitud y eco como si fueran ataques nuevos. No incorporar ni reajustar sus umbrales sobre este banco.

## Hipótesis y protocolo

Comparar cambios locales en dos resoluciones, antes y después del ataque propuesto por Basic Pitch en la mezcla original, sin utilizar la duración entera ni el corchete de energía sostenida de [250](PHASE15D-TECTONIC-PRE-RAW-250-253.md). Comprobar si la aparición de varios parciales aporta evidencia nueva frente a la mera presencia de la frecuencia fundamental.

Entradas: ataques stock de Basic Pitch 0.4.0, ONNX Runtime 1.20.1, PCM estéreo plegado a mono y remuestreado 44,1→22,05 kHz polifásico, .5/.3/mín.11 y pesos fijados. La puerta toma PCM y candidato, no necesita stems ni referencias. Segmentos Hann de 48 ms y 110 ms centrados a −55 ms y +45 ms respecto al ataque. Proyección sinusoidal tras restar DC ponderada para f0 y cuatro múltiplos, con bandas vecinas de ±1 semitono. Nota candidata MIDI 28–55, duración ≥93 ms y ventana íntegra. Requiere f0 y al menos dos parciales con subida ≥5 dB en la ventana corta y ≥2,5 dB en la larga, potencia posterior a 110 ms ≥1,2 veces la de cada vecino y nivel fundamental posterior de la corta ≥0,001 FS RMS. La salida es solo una marca acústica, no una nota. No se llegó al comparador de colisiones con GROUPED: la prueba de puerta previa ya falla. No se calculó F1 de mezcla ni se produjo una edición.

Realización derivada fija [MilkyGoose 245](MILKYGOOSE-ADDITIVE-RENDER-245.md), licencia CC BY no especificada en la ficha. Las nueve referencias históricas de bajo [246](MILKYGOOSE-CAUSAL-CONSENSUS-246-247.md) solo se abrieron para evaluación después de sellar resultados de la puerta. Éxito necesario: corroborar al menos un ataque real omitido en PCM original y no aceptar AM o ecos como nuevos ataques en negativos. Bancos MilkyGoose de desarrollo, no reserva independiente. Sintéticos nuevos: seis alturas bajo FM/armónica por cada familia, candidatos inyectados para evaluar la puerta, no inferencias de éxitos de Basic Pitch. Eco y fuente que reproduce la misma onda se construyeron PCM idénticos.

| Brazo | Eventos stock Basic Pitch | Pasan la puerta | Coincidencias en el ámbito de bajo antes → después |
|---|---:|---:|---:|
| B, bajo aislado | 12 | 0 | 9 → 0 |
| B_RMS, solo amplificación | 12 | 0 | 9 → 0 |
| B+PAD | 20 | 0 | 9 → 0 |
| B+melodía | 58 | 11 | 9 → 0 |
| B+PAD+melodía | 53 | 5 | 9 → 0 |
| Solo melodía | 24 | 10 | 0 → 0 |
| Solo PAD | 3 | 0 | 1 → 0 |
| PAD+melodía | 30 | 4 | 1 → 0 |

Las coincidencias sin bajo son controles de fuente, no aciertos. Las demás emisiones no se convierten en falsos positivos globales: la referencia es parcial. En sintéticos, la puerta pasa **4/6** positivos, **4/6** AM, **4/6** ecos/copias idénticas y **0/6** bombos resonantes. Una subida coherente de varios parciales no identifica un evento independiente ni a su instrumento. La ausencia de señal aquí tampoco significa que no haya reataque. No se aceptaron, descartaron ni cambiaron notas del motor; rollback: no emitir la marca.

[Evidencia agregada y hashes](LOCALIZED-HARMONIC-FLUX-EVIDENCE-261.json), SHA-256 `a65970a4fb3706a131fe3752da7cc617bf7cc0e3b100902bd562b06a08d77d06`. Plan `7c7e6222face1b112c7c7608529e0c7a6d1cbff14b5d4d5d25d6a1dcbb827a35`, controlador `541eff7053898d66d5df7fc87b367346dccdf748bb87034512dea60c1d8901b1`. Ejecución offline con pesos locales, x86-64, NumPy 2.2.6, SciPy 1.17.0, Basic Pitch código Apache-2.0 y ONNX Runtime 1.20.1; ≈2,0 s/316,3 MiB durante el lote ya cargado. No es rendimiento ARM64. `confidence:null` y `BLOCKED_FOR_SELECTION`. Codex, maestro y audio privado intactos.
