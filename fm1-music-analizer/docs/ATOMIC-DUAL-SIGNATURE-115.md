# ATOMIC-DUAL-SIGNATURE-115: validez conjunta del cierre y del reataque

04/12/2026, Fase 14 científica. **FAIL como edición automática.** No se cambia el motor, la PR de Codex ni el maestro. `confidence:null/BLOCKED_FOR_SELECTION`.

## Hipótesis y protocolo

Cuando REPAIR prolonga una nota previa y elimina una misma altura posterior que estaba en RAW, comparar dos explicaciones: un solo sonido que evoluciona con continuidad y dos firmas que se relevan. Medir por separado la retirada de la primera firma cerca de su **propio** final RAW y la emergencia de la segunda cerca de su **propio** ataque RAW. Si falla una, ninguna de las dos operaciones se aplica. No recortar al segundo inicio ni usar referencias de evaluación en inferencia natural.

Se congeló la variante antes de inferir el banco reservado. PCM mono 16 kHz, Hann 32 ms cada 8 ms; 1–10 armónicos entre 145 y 3.600 Hz, afinación ±30 cents a pasos de 10; abstener en máximo de borde, parciales compartidos o menos de tres líneas resueltas. Extraer fase y perfil armónico en dos flancos. El rival continuo usa una trayectoria cuadrática de la firma compleja, con regularización débil de curvatura. Sus parámetros y las dos firmas constantes alternativas se ajustan solo a centros intercalados. En los centros excluidos se exige error alternativo ≤0,13 y mejora ≥0,055, además de diferencia en forma (distancia L1 ≥0,18) y fase (≥0,22 rad); ninguna subida de amplitud o salto de fase basta por sí solo. Con combinación no negativa de las dos firmas (condición ≤8), confirmar cruce de retirada a 40 % y emergencia a 28 % a ≤24 ms de cada coordenada original. Abstener en solape con una tercera identidad y en propuestas incompatibles. Mantener el inicio/campos de la primera nota y agregar la segunda solo junto al final RAW original de la primera.

## Reserva y controles

Neon es desarrollo, no reserva. Banco nuevo: [Saber, FinalStep](https://github.com/LMMS/lmms/blob/94363be152f526edba4e884264d891f1361cf54b/data/projects/demos/Saber-FinalStep.mmpz), [inventario de licencia BSD](https://github.com/LMMS/lmms/blob/94363be152f526edba4e884264d891f1361cf54b/data/projects/demos/LICENSES.TXT#L49-L51) sin versión indicada. Se aísla TripleOscillator pista 24, cuatro patrones y los efectos del bus y pista se omiten en **ambos** brazos. T preserva 52 comandos, H fusiona únicamente los 20 reataques contiguos de misma altura e igual velocidad/pan, quedando 32. No es el máster comercial ni hardware. Ambos renders PCM se repiten con hash exacto. Los WAV conservan toda la señal y las referencias de fin son comandos, no finales acústicos.

El primer cambio de PCM ocurre dentro de 5 ms de la primera frontera intervenida y todos los frames previos al primer cambio son idénticos. En las 20 fronteras, la diferencia relativa local T vs H es 0,992–1,006. La intervención **sí cambia el audio**, pero ello no certifica que las dos notas sean inferibles por cualquier método. En una segunda prueba se entregan deliberadamente las coordenadas de 20 pares y se compara con el mismo sostenido: el método admite **0/20 en T y 0/20 en H**. Es una inyección de propuestas para QA con geometría conocida, no una recuperación natural del motor.

En 72 controles analíticos: 3 grupos de desarrollo y 5 grupos nuevos. La edición admite **1/5** verdaderos pares en reserva y **1/5** reinicios de filtro/fase que en realidad conservaban un solo comando; además admite el par de PCM exactamente idéntico con otra atribución latente. Fallo: una envolvente/forma cambiante sigue pudiendo simular el relevo de dos firmas. No certificar comandos cuando el PCM es indistinguible.

| Banco, Dettato GROUPED | Pares naturales revisados | Ediciones | Inicio TP/FP/FN antes → después | Completa TP/FP/FN antes → después |
|---|---:|---:|---|---|
| Neon desarrollo | 6 | 0 | 115/0/8 → 115/0/8 | 104/11/19 → 104/11/19 |
| Saber T reataques | 0 | 0 | 52/0/0 → 52/0/0 | 32/20/20 → 32/20/20 |
| Saber H sostenido | 0 | 0 | 32/0/0 → 32/0/0 | 13/19/19 → 13/19/19 |

Métrica exacta de altura y emparejamiento uno a uno, inicio ±50 ms y fin ±máx.(50 ms, 20 % del comando), cotejada con mir_eval. En Neon, seis parejas de origen RAW descartado y nota ya extendida: cuatro afinaciones al límite y dos con líneas compartidas/insuficientes. Sin cambios. En Saber T sí aparecen 52 ataques correctos, sin bajas de nota por puntuación, pero queda una oportunidad de **final**: RAW 43/9/9 completa → REPAIR/GROUPED 32/20/20. Con traza por ID, de los 20 finales tardíos con ataque correcto, 9 ya estaban tardíos en RAW y **11 se pierden al reparar**. El brazo H sin esos reataques también pierde 12 finales al reparar (25/7/7 → 13/19/19); no se puede atribuir el problema únicamente a notas contiguas. No usar esos once casos retroactivamente para ajustar la variante y certificarla con Saber.

## BP-SHORT-NUCLEUS-116: desacuerdo de final en notas cortas

Regla separada y congelada: mínimo stock 11 frames intacto. Para un pico original ≥0,65 rechazado por duración (4–11 frames, recorrido primario), exigir una sola detección independiente de Dettato en altura exacta, inicio a ≤35 ms y fin a ≤48 ms, sin conflicto con el inventario stock. Entonces comprobar continuidad compleja de al menos dos parciales en tres ventanas del cuerpo, al menos cinco periodos y ausencia de soporte fuerte en ambos bordes. No equivale a unión de motores. Consenso de ataque **no equivale** a consentimiento sobre el final o sobre la nota completa.

| Banco | Rechazos primarios | Picos examinados | Propuestas | Inicio TP/FP/FN antes → después | Completa TP/FP/FN antes → después |
|---|---:|---:|---:|---|---|
| Saber T | 112 | 51 | 0 | 43/9/9 → 43/9/9 | 42/10/10 → 42/10/10 |
| Saber H | 78 | 44 | 0 | 24/1/8 → 24/1/8 | 22/3/10 → 22/3/10 |


En T, **9 de los 9 ataques omitidos** tienen un candidato de rechazo bien alineado en la traza y un ataque próximo de Dettato. Ninguno tiene final coincidente con Dettato dentro de 48 ms. La condición de final impide llegar a la prueba acústica para esos ataques; no concluir que la fase los haya falsado. Conservar evidencia de inicio como pista de investigación, no convertirla en nota completa. En H sí llega un candidato a la prueba acústica, pero falla la coherencia del cuerpo. H procede del mismo productor y no es una segunda reserva independiente. Resultado: no hubo cambio de ninguna salida ni identidades perdidas por los proponentes, pero tampoco mejora aceptable.

[Manifiesto sanitizado](./ATOMIC-DUAL-SIGNATURE-115.json), SHA `30979b6ff72f0db8e60a71c49f196eccbe6c61dca1e3abf0f3ef7578bc5aef29`. Python 3.12, NumPy 2.2.6, SciPy 1.17.0, mir_eval 0.8.2, Torch 2.7.1 CPU, Dettato 2.0.1 local con el observador auditado y Basic Pitch 0.4.0/ORT 1.20.1. El manifiesto incluye tiempos, memoria y hashes. No publicar audio/proyecto/pesos ni habilitar restauración, fusión inversa o selección. Próximo diseño: separar explícitamente evidencia de ataque de evidencia de final, y probar oportunidades cortas con otro productor antes de proponer un contrato de activación.
