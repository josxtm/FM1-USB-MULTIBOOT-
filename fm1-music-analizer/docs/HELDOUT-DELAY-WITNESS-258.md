# HELDOUT-DELAY-WITNESS-258 | Un retardo global no identifica un evento local

05/12/2026 · Fase 15D. **PASS como diagnóstico de laboratorio; FAIL como veto de consenso.** Un modelo ajustado fuera del candidato halló el retardo exacto de Settel, pero solo explicó **2,22 %** de la variación local. No bloquea de forma fiable la falsa nota del corte 257. Se mantiene `confidence:null` y `BLOCKED_FOR_SELECTION`.

## Hipótesis y protocolo

En vez de ajustar una copia distinta a cada ataque, como en 113, se estimó un único operador causal sobre el prefijo y se aplicó sin reajuste en tramos y alturas posteriores. Una coincidencia indica compatibilidad con una contribución retardada, no identifica el origen de la onda ni demuestra que deba borrarse una nota. El testigo se calcula con el PCM y la coordenada del candidato; no requiere stems, Note Off o partitura durante la inferencia.

- PCM estéreo a 8 kHz, remuestreo polifásico en Settel, primera diferencia por canal para moderar el dominio de componentes lentas. Buscar un retardo entero de 720 a 2.800 muestras. Probar paso directo y Butterworth causal pasa bajo de orden 2 a 450/750/1.200 Hz, canales directos o cruzados. Ajustar un escalar común por mínimos cuadrados, limitado a 0,15–0,85. 
- Ajuste en las muestras [2.800, ⌊0,47·N⌋). Congelar retardo, filtro, ruta y ganancia que maximicen la reducción de error cuadrático contra cero. Probar en [⌊0,47·N⌋+2.800, N), incluyendo los primeros 55 ms desde el candidato. Exigir reducción ≥0,02 tanto en ajuste como en validación y ≥0,65 en la región candidata. Si no hay energía o soporte temporal, abstenerse. La proporción explicada es una métrica de señal, no una probabilidad.
- Control congelado: 3 cadenas sintéticas de portadoras con parciales, modulación FM, posiciones y alturas variables, más versiones secas, rearticuladas, con cambio de mecanismo tardío y con reproducción explícita de la misma onda. Se exige señalar ≥2 retardos sintéticos, no atribuir los reataques independientes al retardo y no resolver los pares PCM idénticos. Añadir Settel L/E, dos WAV históricos de [InnerRecreation](RESTORE-RAW-END-COHERENT-112.md) (Artistic 2.0), como QA conocido del [fallo 257](DUAL-BOUNDARY-ARCHIVED-257.md), **no reserva independiente**. Se mantuvo fijos el algoritmo y la coordenada temporal de esa propuesta; no se evaluó una búsqueda sobre todas las notas.

## Resultados

| Control | Testigo compatible | Qué comprueba |
|---|---:|---|
| Retardos sintéticos, filtrados y con rutas distintas | 3/3 | Retardos exactos de 1.089 / 1.896 / 2.467 muestras; 97,73–98,40 % de la variación local explicada |
| Solo señal seca | 0/3 | No se generó evidencia de eco |
| Reataques independientes y reataques tardíos tras eco temprano | 0/6 | Una estimación temprana válida no basta para etiquetar el candidato tardío |
| Reproducción como fuente nueva, PCM idéntico al retardo | 3/3 | Misma evidencia que el eco: fuente/efecto no identificables |
| Settel L, seco, misma coordenada | No | 0,47 % explicado en prefijo y −0,96 % en candidato |
| Settel E, eco filtrado, candidato falso de 257 | **No** | Retardo exacto de 237 ms, 5,94 % en prefijo y 8,53 % en validación, pero solo **2,22 %** local |

En Settel E, el modelo general identifica una contribución retardada **sin identificar la composición de una zona donde se solapan otras notas**. Reducir el umbral local para hacer pasar ese candidato no aportaría separación. También hay pares acústicamente idénticos con origen distinto: aceptar un testigo positivo como prueba de causalidad descartaría notas legítimas de una reproducción explícita. No usarlo para suprimir, recuperar o corregir notas. Ediciones aplicadas: **cero**; no hay métrica de mejora en transcripción.

## Reproducción y alcance

Dos ejecuciones con resultados numéricos idénticos en los 17 brazos. NumPy 2.3.5, SciPy 1.17.0, x86-64 CPU, 1 hilo de BLAS/OpenMP, 0,70 s y 94,1 MiB RSS para generación + análisis del lote; no es una medición ARM64. Plan SHA-256 `7327a7a7d569ec9c446f8f1f2e515c65f403a8471d074d71f26f267c3e9cb3c3`, controlador `b1c2b4b0c04c1f201100670c8e98c0b878f4d9eba3ec05a830b3591162a054b5`. El primer intento se detuvo por una errata al copiar el SHA del WAV seco; se corrigió el literal con el manifiesto 257 antes de producir resultados, sin tocar datos ni parámetros.

[Evidencia agregada, SHA-256 `a0f187543c887818f04f9d01d042c603b506d22949c4289bc5908ce086b60cf8`](HELDOUT-DELAY-EVIDENCE-258.json). No se incluyen audio privado, una regla activada ni eventos de referencia. Para Codex: conservar como QA negativo de causalidad en mezcla; rollback descarta el diagnóstico y devuelve todas las emisiones stock. PR #119 sin cambios, sigue en borrador. Maestro privado intacto.
