# FM1-EMITTED-CANDIDATE-DATASET/0 · Contrato de candidatos emitidos

**Fase 16D · Auditoría 032 · 5 de diciembre de 2026.** Piloto de datos y QA. Aprendizaje y selección `BLOCKED_FOR_SELECTION`, `confidence:null`. Sustituye la estrategia de muestreo artificial de 269, no su evidencia negativa. No modifica Basic Pitch, Dettato, el maestro, la PR o PRACTICE.

## Cierre, particiones y procedencia

1. Antes de inferencia, congelar origen legítimo y versión de licencia, revisión, transformación, alcance temporal/tonal/instrumental, SHA256 de PCM (tipo, canales, frecuencia y número de muestras explícitos), SHA256 de la referencia y rango de evaluación. Un hash de WAV no sustituye al de PCM. Mantener grabación real, proyecto renderizado, derivado y contrafactual como tipos distintos. Guardar la justificación de admisión o exclusión.
2. Ejecutar motores stock con revisión, pesos, preprocesamiento, umbrales, hilos, backend y tiempos fijados. Pasar su propio preprocesamiento desde el mismo PCM original. Censar **todas** las emisiones, incluidas las duplicadas, percusivas, no finitas o fuera del intervalo. Conservar alternativas por etapa, no se suman como notas independientes. Para un motor con etapas, diferenciar RAW, REPAIR y GROUPED. No convertir una salida en una nota añadida al baseline.
3. Sellar recuento y SHA por motor/etapa antes de abrir etiquetas. Mantener la referencia fuera del ejecutor de inferencia. Candidatos ausentes en todos los motores tienen registro de omisión evaluativa, no una fila artificial de entrenamiento. Toda emisión tiene identificador estable en el espacio de nombres realización/motor/etapa/posición, más los vínculos a etapas verificables cuando existan.
4. Vincular productor, composición, cadena de síntesis, derivados, variantes y parejas de PCM idéntico. Construir grupos conexos por esas relaciones antes de partir el banco. Nunca dividir una pista ni separar emisores de la misma realización entre entrenamiento y reserva. Desconocimiento de procedencia impide alegar independencia. No usar datasets de entrenamiento de un motor como reserva de generalización sin registrar solapamiento.
5. Predeclarar clase objetivo y ámbito. Para el piloto, mínimo de tres grupos disjuntos, al menos dos de desarrollo y uno de reserva independiente, con ≥30 positivos y ≥30 negativos difíciles inequívocos por grupo en el objetivo. Es un umbral de viabilidad del piloto, no certificación, garantía estadística ni permiso para entrenar si faltan clases. La reserva final no se usa para escoger modelos u optimizar umbrales. Nada de reajuste en bancos ya expuestos (por ejemplo Tectonic).

## Contrato de tres mesas privadas

| Mesa | Datos | Regla de acceso |
|---|---|---|
| Realización | Identidad/síntesis/autor/obra, artefactos, licencia, perímetro, geometría, partición, enlaces de derivación y alias. | El evaluador admite; no se transforma la información de dominio privilegiada en características. |
| Emisiones | ID, motor, etapa, pitch, inicio, fin, puntuación cruda, etiqueta GM, conflicto, vínculo a otra etapa y validez estructural. Datos derivados solo del PCM original y motores stock. | Se sella antes de etiquetar. Ninguna referencia, stem verdadero, contrafactual ni decisión de anotador en inferencia. No publicar filas de obras. |
| Evaluación | ID de emisión y/o referencia omitida, alcance de verdad, estado por altura/ataque/final, evidencia de atribución, ambigüedad y decisión de inclusión. | No se lee al construir features. Hash y versiones separados. Publicar solo agregados, metodología o vectores propios. |

Por atributo: `confirmed`, `contradicted_in_scope`, `ambiguous`, `unknown`, `not_applicable`. Por reloj, separar comando MIDI, inicio/fin de soporte acústico operativo, release y efecto posterior. El estado `unmatched_annotated_scope_not_semantic_negative` no permite afirmar que no existe otro evento acústico. En referencia parcial, lo no emparejado queda `unknown_partial_scope`, nunca falso positivo confirmado. Para eco/reataque sonoramente idénticos: `ambiguous`, grupo compartido y prueba de abstención, nunca etiquetas opuestas usadas como ejemplos inequívocos. Para familias/roles, fuente, tipo de síntesis, GM y desconocido son campos distintos. Una etiqueta GM no corrobora una percusión, aun si el PCM contiene un transitorio.

## Evaluación y transferencia

Emparejar independientemente por atributo, uno a uno. Para el piloto, altura MIDI exacta cuando corroborada, inicio ≤50 ms y fin ≤máx(50 ms, 20 % de duración de referencia), redondeando distancias a cuatro decimales. Aplicar [QA de identidad 277](MATCH-IDENTITY-ROBUSTNESS-277.md); parejas que dependen del desempate no se admiten como verdad fuerte. Conservar TP, FP y FN solo en el ámbito en que están definidos, matrices por clase, identidades ganadas/perdidas, cobertura, abstención, tiempo, RAM y tamaño de modelo. Mantener categorías desconocidas separadas y publicar recuentos de exclusión. Las referencias de eliminación individual se usan solo como testigo de evaluación y solo cuando las intervenciones no contaminan el intervalo; [276](PROPOSAL-CAUSAL-READBACK-276.md) demuestra que la dependencia del detector no es la verdad semántica.

Cuando el banco cumpla admisión: comparar baseline sin aprendizaje, logística, árbol, boosting y MLP pequeño con decisiones congeladas y abstención; priorizar precisión y sensibilidad de altura/ataque y nota completa por separado, sin pérdidas no resueltas de identidades. Nunca calibrar confianza desde la salida cruda. Si no alcanza el umbral, `BLOCKED`, conservar los censos y adquirir fuentes, sin modelo entrenado. Rollback: no hay selector ni cambio operativo que revertir.

### Fase 16D · Candidatos emitidos y evidencia especializada

[Índice 16D](PHASE16D-SCIENCE-TRANSFER-INDEX.md) y [contrato de datos](FM1-EMITTED-CANDIDATE-DATA-CONTRACT.md). [Corte 278](EMITTED-CANDIDATE-CENSUS-278.md): 146 filas de Basic Pitch y Dettato por etapa en cuatro realizaciones derivadas reproducibles. Dos referencias nuevas de altura y soporte en LB302; no hay reserva independiente ni negativos reales inequívocos suficientes: entrenamiento **BLOCKED**. Los desconocidos no son falsos positivos confirmados. [Corte 279](PYIN-EMITTED-PITCH-WITNESS-279.md): la periodicidad confirma 7/8 parejas de ataque admitidas, pero también emisiones sin verdad fuerte. Pasan un armónico espurio y los cuatro ecos indistinguibles de reproducciones deliberadas; no distingue un evento nuevo. No usar como selector ni sustituir motores. `confidence:null` / `BLOCKED_FOR_SELECTION`.

### Cortes 280–281 · Admisión de otras cadenas

[280](NEW-CHAIN-RENDER-ADMISSION-280.md): dos nuevos productores, render seco Namitryus/ZynAddSubFX con 352.800 tramas idénticas; Thaledric/VibedStrings excluido por geometría y PCM no repetible. [281](NAMITRYUS-CAUSAL-READBACK-281.md): 12 supresiones individuales de Namitryus alteraron el PCM hasta el borde; cero soportes atribuibles con la regla fijada. No se usaron transcriptores sobre entradas sin referencia admitida. Falta referencia independiente; entrenamiento sigue BLOCKED. La [RC2 revisada](RPI4-V040RC2-INDEPENDENT-QA-16D.md#revisión-posterior-de-la-rc2-snapshot-74fa669) se reconstruyó byte a byte; los cambios entre paquetes no alteran motores.

### Admisión de stems publicados y censos técnicos (284)

[Caesium](CAESIUM-STEM-CLOCK-284.md): identidad del maestro confirmada independientemente, pero no se acreditó su eje temporal común con los stems publicados. Registrar `reference_scope: null` para esos candidatos en el maestro; el nombre de pista y la coincidencia entre motores no son etiqueta. La [exportación de Codex](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/4604f7226339bc020f954541ec4fe933c119447e/fm1-music-analizer/hybrid/CANDIDATE-EXPORT-HANDOFF-16E.md) es un censo técnico separado: conserva cuarentenas, `stage=unknown_stock_output` donde corresponda y una identidad local al ZIP. No fusionar por ID de archivo ni usar la puntuación cruda como verdad. Sin nuevas filas de entrenamiento admitidas.

### Cortes 287–289 · Trayectoria de bajo 808 y regresión de pitch bend

- **287, [testigo nativo Nullsample](NULLSAMPLE-NATIVE-TRAJECTORY-287.md):** 5.027.210 muestras exactas con observador pasivo; en 20/20 ventanas el pico concuerda con la trayectoria real y en 6/20 con el objetivo MIDI. Testigo de un stem y una cadena; conservar comandos separados, sin reabrir el criterio fallido del 286.
- **288–289, [Basic Pitch y bend](NULLSAMPLE-PITCH-CLOCK-BP-288-289.md):** 34/60 instantes difieren en altura de comando y de trayectoria. El bend stock conserva los 621 eventos, pero gana 11 y pierde ocho apoyos de trayectoria en bajo aislado; en mezcla gana dos y pierde dos. Rechazado como corrector. No exportar una trayectoria no validada como identidad musical ni nota completa.

Sin nueva reserva natural ni datos suficientes para entrenar. Fase 16D abierta, `confidence:null` / `BLOCKED_FOR_SELECTION`.

### Cortes 290–291 · SYN-SE1 analógico

[Informe](SYN-SE1-NATIVE-ADMISSION-290-291.md). WaivOps/SE1, una cadena: 1.000 correspondencias únicas WAV/JSON y PCM exacto entre lecturas; 992 PCM16 y 8 PCM24, todos estéreo a 44,1 kHz. El testigo de altura estacionaria no alcanzó el mínimo (5/40 y 8/40; control +5 semitonos 0/40 en ambos). No incorpora detecciones, no acredita ataques o finales y no aumenta los grupos aptos del corpus. QA de geometría reproducible; entrenamiento y selección siguen bloqueados.

### Cortes 292–293 · First Light (LoopCraft)

[Informe y receta](LOOPCRAFT-FIRST-LIGHT-292-293.md). Nueva cadena y composición electrónica autorizada, WAV/PCM, siete insertos y MIDI repetidos de forma exacta, 635 comandos, testigo limitado de altura del bajo 12/12. En 24 comandos de bajo, Basic Pitch emparejó altura/inicio 15 en el inserto y 13 en mezcla; completos de comando 4 y 3. No se atribuyen las otras emisiones ni se mide precisión global. **Reproducir** como banco de comandos. **Bloqueado** para entrenamiento (una cadena), finales acústicos y selección. Siguiente paso: verificar ataques y finales por intervención causal, sin reusar supresiones como entradas de inferencia.

### Corte 294 · Reloj causal del bajo de First Light

[Informe](LOOPCRAFT-BASS-CAUSAL-CLOCK-294.md). Guardado y recarga conservan la mezcla, MIDI e inserto; seis supresiones de patrón confirman el arranque a +4–5 muestras. El residuo se prolonga 375–495 ms respecto del Note Off de comando y sobrepasa el siguiente ataque en 6/6 casos en ambos buses. **No se admite un final acústico local**; evidencia contextual, no etiqueta o selector. Continúan bloqueados el aprendizaje y la selección.

### Corte 295 · Respuesta al gate y estado de inserto

[Informe](LOOPCRAFT-GATE-RELEASE-295.md). Acortar 48→24 ticks con ataques intactos: seis efectos coinciden a −1 muestra del Note Off acortado en los cuatro buses. Quitar el conjunto de efectos de Bass, tras retirar el limitador de máster, adelanta el último residuo medido 247–364 ms; aun así sobrepasa el siguiente ataque en 6/6. No atribuir el residuo a una cola audible ni a un efecto individual. **Reproducir** como QA causal de un solo proyecto; **no usar** como referencia local de duración, entrada de inferencia ni selector. Entrenamiento BLOCKED.

## Estado operativo: DEFERRED_INSUFFICIENT_REFERENCES

Se conserva íntegramente el contrato y el censo. No es requisito para cerrar 16D ni prioridad de 16F; reanudar solo con banco suficiente.
