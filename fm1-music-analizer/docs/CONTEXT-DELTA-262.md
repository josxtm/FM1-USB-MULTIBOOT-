# CONTEXT-DELTA-262 | Contraste por tramos de la vía contextual

05/12/2026 · Fase 16 · RECOVER-MISSING-RAW. **Diagnóstico causal de laboratorio**, no selector ni validación de una recuperación musical.

## Hipótesis y protocolo

En [260](DETTATO-NEURAL-BRANCHES-260.md), el efecto siguió a la vía contextual de 40 ms en la fusión. Aquí se examina si **la diferencia que acumula un tramo** de esa vía cambia por sí sola el mapa de ataque, con el estado anterior del receptor intacto. Copiar el tensor entero de un punto temprano no localiza el efecto: reemplazaría también todo lo que llegó de capas anteriores.

Mismo Dettato 2.0.1, mismos WAV MilkyGoose B (bajo) y BM (bajo+melodía) del [derivado tonal 245](MILKYGOOSE-ADDITIVE-RENDER-245.md), mismo lote stock de dos ventanas y retune 1,0. Plan congelado antes de las inferencias. Se probaron secciones 0–4, 5–7, 8–12, 13–15, 16–20, 21–23 del índice cero de `model.layers`; las tres primeras secciones de cinco bloques son convolución/mezcla de carriles, las otras reúnen atención en altura, atención en tiempo y GRU bidireccional. En la última sección se prueban además 21, 22 y 23 de forma individual, en ese orden.

Para cada sección, conservar del receptor todo lo anterior a ella; sustituir su incremento de estado por el incremento del donante, y ejecutar las capas posteriores y la rama directa del receptor sin tocar. Con `a,b` estados del receptor después/antes, `c,d` del donante, se evalúa `float32(float64(a) + (float64(c)-float64(d)) - (float64(a)-float64(b)))`. Dos direcciones predefinidas B→BM y BM→B. Controles de identidad: con hooks contra stock sin hooks; reejecución del sufijo desde tres fronteras sin transporte; transporte completo de contexto debe reproducir el resultado de 260 en ambos sentidos.

No se sustituyó ni reentrenó ningún peso. La selección de tramos no usa tiempos de referencia; se puntúan solo mapas ya producidos. Pico local en ±50 ms e igual semitono con el umbral stock. Excluir objetivos dentro de 50 ms de los bordes: 6 referencias en la ventana 0–8 s y 8 en 2–10 s. Las ventanas se solapan y **no** son 14 identidades independientes. Celdas globales del mapa para mostrar cambios colaterales, no FP sin partitura exhaustiva.

## Resultados

Pasaron los controles: las seis cabezas se reprodujeron exactamente con/sin hooks y al reejecutar desde las tres fronteras sin transporte. También se reprodujo el contraste de rama completa de 260. Stock: B=6/6 y 8/8; BM=0/6 y 0/8 en el primer carril de ataque.

| Tramo | B → BM: picos sobre umbral | BM → B: picos sobre umbral |
|---|---:|---:|
| 0-4 · Convolución/mezcla inicial | 6/6 y 8/8 | 1/6 y 0/8 |
| 5-7 · Primer conjunto atención+GRU | 0/6 y 0/8 | 6/6 y 8/8 |
| 8-12 · Convolución/mezcla intermedia | 6/6 y 8/8 | 6/6 y 8/8 |
| 13-15 · Segundo conjunto atención+GRU | 4/6 y 4/8 | 6/6 y 8/8 |
| 16-20 · Convolución/mezcla final | 6/6 y 8/8 | 6/6 y 8/8 |
| 21-23 · Último conjunto atención+GRU | 6/6 y 8/8 | 0/6 y 0/8 |
| 21-21 · Atención de altura final | 6/6 y 8/8 | 0/6 y 0/8 |
| 22-22 · Atención temporal final | 6/6 y 8/8 | 0/6 y 0/8 |
| 23-23 · GRU final | 0/6 y 0/8 | 6/6 y 8/8 |

**El primer tramo 0–4 ya tiene efecto bidireccional** antes de la primera atención o GRU. La última atención de altura y la última atención temporal también lo tienen por separado. Trasplantar solo la **última GRU** no rescata picos ni reproduce la pérdida. Los dos tramos de convolución posteriores 8–12 y 16–20 rescatan en un sentido sin reproducir la pérdida en el otro. Esto distingue palancas de intervención; no prueba que una sola capa origine el fallo ni que toda GRU sea irrelevante.

El transplante completo de la atención temporal final hace bajar el total de picos del primer carril de **14 a 8** en la segunda ventana mientras reaparecen ocho picos objetivo. La atención de altura final eleva ese mismo total de **14 a 27**. Por tanto **no conservan intacto el resto del mapa**. Sin referencia completa no se pueden clasificar los cambios como notas reales o falsas ni acreditar preservación de identidades. No se decodificó un roll completo ni se activó ninguna modificación.

## Alcance y transferencia

El cambio de un tramo se prueba fuera de la distribución operativa y con tensores obtenidos del bajo aislado. La prueba no aísla un mecanismo fisiológico del modelo, no suma efectos como si fueran lineales, ni autoriza retirar atención o GRU. Una activación positiva no es evidencia de una identidad o probabilidad calibrada. Los medios originales aislados no estarían disponibles en una inferencia ordinaria. Usar los contrastes como QA para formular una hipótesis disponible en la mezcla original, sin desplegar. Rollback: no transportar estados; devolver la salida stock.

[Evidencia agregada, SHA-256 `02ab8101234550a7b0a015e566e0f61fe8712a30ce407c6eb91932ea565fec27`](CONTEXT-DELTA-EVIDENCE-262.json). Plan `2a233b833fbd8c0cabd211ed16454e686f6a15f849160c9a0c4ceccbbcec338c`, controlador `53e6447f08dc5b08a65f1929680216f11884db345f681fe385224ad87281d8a9`. Se corrigió un nombre de variable que impedía iniciar los controles de identidad tras ambas inferencias; no cambió el plan ni se observaron resultados de transporte antes de corregirlo. Torch `2.7.1+cpu`, NumPy `2.2.6`, CPU x86-64, ≈215 s y 2.254 MiB RSS para todas las intervenciones y controles, laboratorio sin medición Pi 4. Codex, maestro privado, hardware y PRACTICE intactos. `confidence:null` / `BLOCKED_FOR_SELECTION`.
