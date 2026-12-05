# CONTEXT-OPERATOR-SPLIT-264 | Qué hace la mezcla entre alturas

05/12/2026 · Fase 16B · RECOVER-MISSING-RAW. **A · Diagnóstico neuronal experimental**, no recuperación musical desplegable.

## Hipótesis y protocolo

[262](CONTEXT-DELTA-262.md) detectó un efecto bidireccional al intercambiar el incremento de los primeros cinco bloques contextuales. Este corte separa **las dos entradas reales a la suma del bloque**, no elimina atención ni altera pesos.

En cada bloque 0–4, (D=mathrm{dw_t}(h)) es una convolución temporal por canal de kernel 7, dilataciones 1, 2, 4, 8, 1 sobre la rejilla de 40 ms. (P=mathrm{PitchMix}(D)) mezcla carriles a los desplazamientos de semitono fijados en [260](DETTATO-NEURAL-BRANCHES-260.md). **P depende de D**: para distinguir sus contribuciones se probó también D con P receptor congelado. La suma `D+P` pasa a BatchNorm, convoluciones 1×1 con GELU, escala aprendida y residual `h+y·gamma`. Antes de 0 hay otra convolución temporal con stride 2. Se observaron stem, reducción, D, P, suma, salida de BatchNorm, activación GELU en una muestra fija sin modificar el forward, proyección y salida residual de cada bloque.

Mismos ocho WAV del [derivado tonal MilkyGoose](MILKYGOOSE-ADDITIVE-RENDER-245.md), licencia CC BY no especificada en la ficha. Retune 1,0 y segundo lote nativo de dos ventanas stock; tramos [0,8) y [2,10) s. Observaciones pasivas comparan **prefijo 0–4 y stem** exactos en B, B_RMS, BP, BM, BPM, P, M y PM. Paridad de seis cabezas se comprueba por separado en B y BM contra el forward completo stock, incluido el sufijo.

Intervención congelada, en ambos sentidos B↔BM: reproducir en **los cinco** bloques encadenados (1) D del donante con P receptor congelado, (2) solo P donante con D que recalcula el receptor, (3) D donante y P que vuelve a calcularse sobre ese D, o (4) ambos componentes donantes. El residual directo, los parámetros de normalización y el sufijo siguen siendo del receptor. Los donantes son estados completos de las dos realizaciones; no son información disponible en producción. La reproducción D+P del **mismo** brazo tiene que ser bit a bit exacta en ambos sentidos de control. Medida de picos stock del primer y segundo carril ±50 ms e igual semitono; evaluador excluye objetivos a ≤50 ms del borde. Ventanas solapadas, seis y ocho objetivos respectivamente; no son 14 identidades independientes. Celdas globales del mapa para mostrar cambios colaterales, no TP/FP de todas las notas.

## Resultados

**Paridad exacta** del prefijo en 8/8 brazos, de las seis cabezas en B y BM, y de ambos controles propios D+P. Las ocho huellas del lote coinciden con 260. Los conteos de picos objetivo y globales para D+P coinciden con el contraste de grupo 0–4 de 262; no se exige identidad de tensores entre dos formulaciones distintas.

| Intervención en 0–4 | B→BM: picos objetivo | BM→B: picos objetivo | B→BM: picos globales de ataque 1 |
|---|---:|---:|---:|
| Stock del receptor | 0/6 y 0/8 | 6/6 y 8/8 | 9 y 14 |
| D trasladada; P receptor congelada | 0/6 y 0/8 | 6/6 y 8/8 | 33 y 30 |
| Solo P trasladada | **6/6 y 8/8** | 6/6 y 8/8 | **42 y 43** |
| D trasladada; P recalculada sobre D | **6/6 y 8/8** | **1/6 y 0/8** | 15 y 16 |
| D+P trasladadas juntas | **6/6 y 8/8** | **1/6 y 0/8** | 15 y 16 |

La **mezcla entre alturas basta para rescatar picos en B→BM en este contraste**, no para reproducir la pérdida al invertirlo. El efecto recíproco aparece al conservar la pareja D→P coherente. No demuestra que P sea por sí sola el origen de la omisión ni refuta la contribución temporal. Restaurar P sola multiplica las celdas que cruzan el detector de picos: de 14 a 43 en la segunda ventana, sin referencia completa para atribuirlas. No se midió una recuperación de notas ni se habilitó un corrector. Queda por distinguir qué bloque individual, carriles vecinos frente a armónicos y qué causa acústica se generaliza.

## Alcance y transferencia

No atribuir una diferencia de tensor a una identidad musical ni sumar los efectos como si fueran independientes o lineales. La intervención mantiene los pesos pero puede crear estados fuera de distribución, también al ser fijada toda una secuencia D o P. No habilitar correcciones, quitar capas ni desplegar el donante. Para trasladar el hallazgo probar observables del PCM original y una reserva de cadenas/productores distintos, con preservación de identidades. Rollback: no intervenir y devolver stock.

[Evidencia agregada, SHA-256 `ee649f82360f250a857839d1440dbea31e58ea12b0a0e9ab58a28917a347001c`](CONTEXT-OPERATOR-SPLIT-EVIDENCE-264.json), plan `c25d7da9495b6265b262b5372f4ab430648207ceee775d8bdceab559555ea6b8` y controlador `41c2e57cb0a4435126fc8b4030f9ddb60336727cbbd9fa0d03f39aa5eab9299c`. Dettato 2.0.1 Apache-2.0 con pesos locales fijados por SHA, Torch 2.7.1+cpu, NumPy 2.2.6. CPU x86-64, ≈279,5 s y 2.982 MiB RSS para todo el laboratorio, no ARM64 físico; la caché supera el presupuesto inicial previsto para análisis operativo. Codex, maestro, hardware y PRACTICE intactos; `confidence:null/BLOCKED_FOR_SELECTION`.
