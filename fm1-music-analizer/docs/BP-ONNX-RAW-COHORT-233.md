# BP-ONNX-RAW-COHORT-233: diferencia antes de unir ventanas

**PASS causal de localización parcial; BLOCKED para equivalencia de procedencia.** La diferencia de ataques Neon detectada en [231](BP-ONNX-MICROBATCH-231.md) aparece ya en la matriz cruda de ORT, sin ejecutar concatenación, inferencia de ataques ni decodificador. No se identificó un operador responsable ni se propone parche a ONNX.

Mismo PCM de Neon y misma ventana fijada: índice 2, base cero, `[1,43844,1]` f32, SHA `0717c333739cfc1de3477ca0b6326e21fb11f5ed569d62345cb12d463e4d3e43`. ORT 1.20.1 CPU, intra/inter 2/1 y modelo de 231. De 19 ventanas, al ejecutar una a una, solo la 2 cambió en este WAV. Sesiones con optimización del grafo activada y desactivada, sin reajustar el foco. En cada sesión, repetir el lote original como control de igualdad y comparar los tensores crudos con el foco en su posición correspondiente.

| Intervención, manteniendo las muestras del foco | Cambio máximo en ataques crudos frente al lote original, optimización activada |
| --- | ---: |
| Repetir el lote | 0 exacto |
| Cambiar el contenido de las otras 18 ventanas por cero o copias del foco, mismo tamaño y posición del foco | 0 exacto |
| Invertir el orden de las otras ventanas, foco inmóvil | 0 exacto |
| Cambiar de posición 2 a 1 manteniendo 19 ventanas | 0,140105 |
| Invertir todo el lote, foco en su nueva posición | 0,208934 |
| Ejecutar el foco solo | 0,140105 |
| Pareja con copia, vecino, vecino invertido o cero | 0,140105 |

Se repitieron exactamente los primeros controles en otra ejecución. Deshabilitar optimización mantiene ambos órdenes de magnitud (0,140105 y 0,208934). Demuestra dependencia de **geometría/posición de ejecución** en este caso, no de contenido vecino con foco fijo en los controles citados. No excluye causas distintas en otros casos o equipos ni demuestra fallo de un operador concreto. El repertorio emitido no cambió en el 231 bajo los tres tamaños, pero este 233 no evalúa permutar producción ni permite usar las matrices intercambiablemente. El 206 de silencio es otro mecanismo, en posprocesamiento.

Plan `16451baf77d48e288d3b8aeb535ab5e9a3c9532c9f97252163ebf4c2a73daf0b`; controlador inicial `370e6b70c506c6d72c37c64fd824b3f05796a1472c2c4ec1f397b50fc87acc70`, ampliación de controles `9269f8a5ab0f58422b3e2aa6d481d49f4bf70d530798b1180f5b77968f2e3298`. [Agregado](BP-ONNX-RAW-COHORT-EVIDENCE-233.json) SHA `f709ca5b63b85fe586cc288909a2801819458d1e33396039bfb270abe315d95c`. Solo se comparten diferencias agregadas, hashes y receta, no PCM o pesos. Para QA ARM64: fija versión, proveedor, hilos, tamaño, orden de ventanas y posición; valida separado repertorio e identidad de matrices. No activar lote distinto para un algoritmo que requiera la procedencia de ataques stock. Rollback: mantener geometría stock. `confidence:null/BLOCKED_FOR_SELECTION`.
