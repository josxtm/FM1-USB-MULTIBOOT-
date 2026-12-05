# MOMO-EARLY-END-CAUSAL-227: el final prematuro ya aparece en RAW

**PASS causal para una identidad; BLOCKED como corrección.** El único fallo completo común del [226](MOMO-ALTERNATE-DURATION-226.md) en los brazos 1-AB y 1-ABK no nace en REPAIR. El mismo p52 de la vía B se detecta a tiempo, pero la salida RAW termina a +219,42 y +222,41 ms del inicio de comando. REPAIR/GROUPED lo acorta solamente otros 5,7 ms. El gate de referencia es 434,78 ms: recuperar RAW por defecto no resolvería este caso.

## Intervención y medición

Usar los WAV y controlador exactos del [224](MOMO-PCM-REPRODUCTION-224.md), pista 1-B. Sobre copias de ese proyecto aislado: A original, O quita solo la nota con `pos=144,key=52,len=48`, H reduce solo su gate de 48 a 24 ticks. Se renderizó cada control en dos procesos con HOME limpio; PCM exacto dentro de cada par. Las vías A y K históricas no se modificaron; sumar `vía A + vía B del brazo + vía K` en float64 y almacenar float32 recrea el PCM 1-ABK exacto cuando la vía B no se altera. H y O son contrafactuales de control, nunca entradas disponibles al desplegar.

Plan previo SHA `1706cd7481ce59363e0ae2faff2666919346a1a60ade1e39a9cb090a6ae4661a`. Medición con NumPy 2.3.5 y SciPy 1.17.0: ventana Hann de 40 ms, centrar en +90/+180/+270/+340/+390 ms respecto al comando p52 (1,304347826 s), ajustar componente continua y senos/cosenos de sus primeros cuatro parciales al promedio de canales. `R²` ponderada y norma de coeficientes sin DC; no confundir energía física, evidencia de fuente o confianza neuronal. Se exigió `R²≥0,65` y amplitud ≥0,002 FS en dos ventanas tardías; prefijos sin diferencia más allá de 10⁻⁵ FS. A–O y H–O no difieren antes de −20 ms; A–H es idéntico antes de +120 ms. Residuo de aditividad en mezcla antes del fin <6×10⁻⁸ FS.

| Ventana tras inicio | A−O tono p52, R² / amplitud FS | H−O tono p52, R² / amplitud FS | Mezcla A observada, R² |
|---|---:|---:|---:|
| +270 ms | 0,967 / 0,04544 | 0,353 / 0,000814 | 0,571 |
| +340 ms | 0,978 / 0,04735 | — / 0 | 0,613 |
| +390 ms | 0,995 / 0,08023 | — / 0 | 0,739 |

El p52 tardío sí tiene soporte tonal en las tres ventanas causales. Reducir el gate borra el soporte tardío, y el contraste de mezcla conserva el mismo resultado. El audio observado solo es ambiguo en las dos primeras ventanas, y tampoco se midió un Note Off exacto a partir del PCM. **No se amplía ninguna nota** ni se cambia la puntuación del banco. Para proponer una extensión desde la mezcla original hace falta un método que conserve la identidad en presencia de armónicos, reataques y perturbaciones de timbre, validado en otros productores.

[Huella de entradas, ajustes y controles](MOMO-EARLY-END-CAUSAL-EVIDENCE-227.json), SHA-256 `acc411fe379a54959c2096467ceea190928069c518f5a651b10b9dd4892a7a86`. 306.688 tramas por brazo del ensayo; licencias upstream según 224. No se distribuye proyecto alterado ni audio. Rollback: retirar O/H y conservar el baseline. `confidence:null/BLOCKED_FOR_SELECTION`.
