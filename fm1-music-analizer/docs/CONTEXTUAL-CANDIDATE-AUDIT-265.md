# CONTEXTUAL-CANDIDATE-AUDIT-265 | Auditoría de contexto con el PCM original

05/12/2026 · Fase 16B · **B · Experimental; sin emisiones ni corrector**. Esta prueba admite **solo** el PCM original y dos inferencias, nunca estados del bajo aislado. Busca si un pico cambia al retirar contexto anterior o posterior, **no** si un modelo puede identificar por sí mismo el origen de una nota.

## Hipótesis y protocolo

Los cortes [260](DETTATO-NEURAL-BRANCHES-260.md), [262](CONTEXT-DELTA-262.md) y [264](CONTEXT-OPERATOR-SPLIT-264.md) usaron donantes no disponibles en producción. Aquí el bajo no se separa de la mezcla. Tras inferir Basic Pitch stock sobre cada WAV, se escogen por orden temporal hasta tres candidatos MIDI 28–42 con ataque entre 1,10 y 7,10 s, soporte íntegro y al menos 90 ms. No se buscan candidatos por referencia, afinación post hoc ni mejor respuesta neuronal.

Se ejecuta Dettato 2.0.1 sobre el lote de dos ventanas stock (0 y 2 s), retune 1,0. Se observan las seis cabezas en la primera ventana; sin tocar la segunda, se atenúa el contexto anterior, el posterior o ambos en la primera, manteniendo **bit a bit** su PCM en [inicio−0,45 s, máx(inicio+0,45 s, fin candidato+0,20 s)]. Transición cosenoidal de 0,45 s hacia cero; no se normaliza ni reamplifica. Ventanas, modelo y umbrales permanecen fijos. Se mide pico de ataque del mismo semitono dentro de ±50 ms, además de picos globales para observar cambios colaterales. Identidad: repetir el lote nativo y comparar las seis cabezas; nunca convertir una diferencia en probabilidad. El recorte es una intervención causal de sensibilidad y **no** una restauración de la pista fuente.

Desarrollo: MilkyGoose B+melodía, mezcla tonal B+PAD+melodía y controles sin bajo PAD+melodía y melodía sola, en los WAV congelados de 245. Los posibles eventos de otras voces en controles sin bajo no son falsos positivos globales. Referencia de bajo parcial abierta tras sellar la salida, sin inferir duración, instrumento o nota completa a partir de una coincidencia. El control de imposibilidad codifica el mismo PCM como eco y como reproducción deliberada de una nueva fuente: para este observador deben ser indistinguibles. No certifica una reserva independiente.

## Resultados

| Mezcla | Eventos BP | Elegibles | Auditados | Objetivos de bajo corroborados entre auditados | Nuevos picos ligados al candidato |
|---|---:|---:|---:|---:|---:|
| Bajo+melodía | 58 | 14 | 3 | 0 | 0 |
| Bajo+PAD+melodía | 53 | 15 | 3 | 0 | 0 |
| PAD+melodía (sin bajo) | 30 | 8 | 3 | No aplica | 0 |
| Melodía (sin bajo) | 24 | 5 | 3 | No aplica | 0 |

**No hubo exposición a un positivo corroborado de bajo.** El cribado cronológico por criterios fijados no eligió ninguno de los nueve objetivos, aunque estuvieran en la transcripción BP original. Por tanto **no se estima sensibilidad de recuperación**: cero picos entre candidatos no equivale a cero recuperaciones posibles de bajo. No se escogieron retrospectivamente otros candidatos para compensarlo.

La intervención sí modifica las activaciones y los picos del resto del mapa. Por ejemplo, en la mezcla completa con bajo, el máximo local mediano del primer carril pasó de 0,000095 a 0,001191 al atenuar ambos lados, mientras el total mediano de picos del mapa bajó de 21 a 7. Las cifras no son probabilidades ni una matriz de TP/FP del WAV. 

En el control semántico, eco y repetición deliberada tienen **PCM idéntico** y los mismos tres resultados, con un pico sobre umbral en las tres vistas. Por tanto esos picos no separan evento nuevo de eco, incluso con tres observaciones concordantes. Se rechaza usar el cambio de contexto como validador automático de identidad. Para una próxima prueba útil, recorrer **todos** los candidatos de una ventana congelada pequeña y medir a posteriori la exposición, sin filtrar por identidad de referencia. Hacen falta una reserva independiente y evidencia distinta de este cambio de contexto.

## Evidencia que aporta y abstención

1. **Energía:** la zona de PCM se conserva; no se prueba qué fuente la produjo.
2. **Altura:** se consulta la banda de un candidato BP existente; no se añade una corroboración de altura independiente.
3. **Ataque:** un cambio de pico comprueba sensibilidad del modelo a contexto externo a la zona conservada, no añade un ataque físico.
4. **Duración:** no evaluada como identidad musical ni definida por los bordes de la vista.
5. **Fuente:** desconocida, en particular con armónicos, capas al unísono y efectos.
6. **Evento nuevo:** imposible distinguir semánticamente en los pares PCM equivalentes sin entradas adicionales. Abstención respecto a crear, suprimir o editar notas.

Rollback: descartar la auditoría y conservar la salida stock. No combinar estas vistas por unión ni elegir a posteriori la que más se parezca a las referencias. No equivale al 95 % ni a una medición en Pi 4.

[Evidencia agregada, SHA-256 `5c1bd6f1bb506c3675711c4c95217d86724f91fbee33f4c5138365d67d2be390`](CONTEXTUAL-CANDIDATE-AUDIT-EVIDENCE-265.json). Plan `57661e7762880bf604171d8327c3f9e1374adef591df6bad3cb38906f37132f2`, controlador `5599a05cd6ea8d32405698590c47c674ef60cc011342a9df54918fcb8c7f4f96`. Basic Pitch 0.4.0 Apache-2.0 y ONNX Runtime 1.20.1, Dettato 2.0.1 Apache-2.0 con pesos locales, Torch 2.7.1+cpu, NumPy 2.2.6. CPU x86-64: ≈815 s para todos los lotes repetidos y 1.397 MiB RSS, no ARM64 físico. Codex, maestro, hardware y PRACTICE intactos. `confidence:null/BLOCKED_FOR_SELECTION`.


### Censo retrospectivo de exposición, sin reejecutar Dettato

Se sellaron las listas stock BP completas antes de abrir las referencias. En ambos brazos con bajo: **9 → 9 → 5 → 5 → 0** coincidencias al pasar por salida BP, filtro de altura, ventana temporal, soporte/duración y tope cronológico de tres. Así, la ventana dejó cinco objetivos elegibles por brazo, pero el tope descartó los cinco. Eliminar este sesgo en un ensayo futuro requiere un censo completo o muestreo predefinido **sin etiquetas**, no escoger de forma retrospectiva los cinco aciertos. La abstención del control sin bajo no valida sensibilidad. [Evidencia del censo](CONTEXTUAL-CANDIDATE-AUDIT-EXPOSURE-265.json), SHA-256 `a97c0a2c0d4c374c28b0d8bafd4a887e2355fdd4c574418d61eeda82693b8f89`.
