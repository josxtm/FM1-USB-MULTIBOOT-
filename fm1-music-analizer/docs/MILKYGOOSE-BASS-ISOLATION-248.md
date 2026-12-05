# MilkyGoose: contraste causal de bajo aislado frente a mezcla · 248

**Diagnóstico reproducible, no corrector.** Hipótesis congelada: al retirar los otros dos buses, sin aumentar la ganancia del bajo, reaparece en RAW una parte de los ataques perdidos en [247](MILKYGOOSE-CAUSAL-CONSENSUS-246-247.md). No se proporciona este contrafactual al proponente ni se translada su salida a la mezcla.

Mantener el WAV [245](MILKYGOOSE-ADDITIVE-RENDER-245.md) intacto. Como segundo brazo, recortar `[0,496125)` del stem 2, multiplicar por `0.25` en float64 y convertir una vez a float32 little-endian. WAV estéreo 44,1 kHz, mismos tiempos y ganancia del bajo. Los otros dos buses, su interacción con el motor y el nivel total cambian juntos; no permite atribuir el efecto a una pista concreta o a una banda. Plan SHA-256 `9c5a0fa2ff93ec0c220c3ab5562f817b00fabc658247732396055c9a79ad6464`. Reejecutar las mismas versiones, pesos, preprocesamiento y tolerancias de 247 sobre el nuevo WAV, manteniendo las mismas nueve identidades de bajo corroboradas. Optar por abstención en atribución cruzada de una coincidencia de octava. No consultar referencias durante inferencia.

| Motor / salida | Ataques aislado → mezcla | Completas operativas aislado → mezcla |
|---|---:|---:|
| Basic Pitch | 9/9 → 9/9 | 9/9 → 6/9 |
| Dettato RAW | 8/9 → 0/9 | 8/9 → 0/9 |
| Dettato REPAIR y GROUPED | 8/9 → 0/9 | 8/9 → 0/9 |

En siete de los nueve ataques del bajo hubo en RAW una emisión a +12 semitonos y ±50 ms en mezcla, ninguna en aislado. Es una **coincidencia** en un proyecto con capas de octava: no demuestra que esas detecciones pertenezcan al bajo ni autoriza transposición. La inferencia aislada de Dettato produjo seis emisiones de percusión aunque el stem no contiene instrumento de percusión, frente a cero sobre la mezcla tonal. Conservar estas emisiones en la auditoría; investigar el transitorio tonal, no suprimir por etiqueta GM o proximidad a nota. No hubo descartes por puntuación en ninguno de los brazos. Es otra causa que 232 no cubre, no una recuperación desplegable.

En x86-64, aislado: Basic Pitch 0,54 s / 244,4 MiB RSS, Dettato 69,76 s / 1.575,7 MiB. No constituye prueba ARM64. Las métricas se limitan a un subconjunto positivo. Se informa mediana de errores de final condicionada a ataque acertado en el JSON; no comparar medianas de subconjuntos distintos como si fueran una métrica global. No se estimó FP exhaustivo ni F1 de mezcla. [Agregado](MILKYGOOSE-BASS-ISOLATION-EVIDENCE-248.json), SHA-256 `fba0fc8c613c08f5190c0910e74cee13fc8f39ae9590e48d2509754736d0f48d`. Licencias y dependencias en 245–247. Rollback: no hay ediciones, conservar la detección stock. `confidence:null/BLOCKED_FOR_SELECTION`.
