# Fase 16D · Precisión musical y aprendizaje sobre candidatos reales

**Auditoría 032 · 5 de diciembre de 2026.** Rama documental, no correctores en producción. `confidence:null` / `BLOCKED_FOR_SELECTION`. Objetivo de ≥95 % de precisión y sensibilidad para ataque y nota completa en dominio validado, todavía no demostrado.

## Consolidación y decisiones

| Cortes | Informe y decisión |
|---|---|
| 264, 266 | [PitchMix por carriles vecinos](PITCHMIX-LOCALITY-266.md): diagnóstico causal acotado. Las intervenciones con donantes devuelven picos, no prueban notas recuperadas. Sin cambios en pesos ni arquitectura. |
| 267 | [Ajuste de octava](OCTAVE-COMPETING-FIT-267.md): rechazado. No reajustar ni corregir octavas globalmente. |
| 268, 271 | [Dos proyectos secos](DRY-GATE-RESERVE-PREFLIGHT-268.md) reproducibles y [dos relojes](DUAL-CLOCK-STOCK-271.md). Dos productores con el mismo TripleOscillator; 26 referencias causales. Comando, soporte y release se conservan separados. |
| 269, 270 | [Primer aprendiz](FM1-CANDIDATE-LEARNER-DATA-CONTRACT.md): F1 38,30 % sintético de reserva, cero recuperaciones entre 27 candidatos Tectonic con nueve oportunidades completas retrospectivas. Rechazado como selector. No retocar Tectonic. |
| 272, 273 | [pYIN seco](PYIN-SUB-VOICE-272.md): 19/1/1 de ataque y 16/4/4 de nota completa de soporte, 3/17/17 por comando. [Transferencia IDMT](PYIN-IDMT-TRANSFER-273.md): 14 completas exclusivas, 39 identidades correctas de Basic Pitch perdidas; no reemplazar ni unir. Solo investigar testigo de una propiedad por separado. |
| 274 | [FM dinámico](FM-DYNAMIC-SURROGATE-274.md): MSFA 0,020700 estacionario, 0,002439 dinámico, 0,005186 comparador temporal. Rechazado por dos regresiones individuales y un negativo con eco admitido. FMP2/FVS1 sin cambios. |
| 275, 276, 277 | [Fin y eco](PROFILED-RELEASE-CENSOR-275.md), [dependencia causal del detector](PROPOSAL-CAUSAL-READBACK-276.md) y [QA de identidad](MATCH-IDENTITY-ROBUSTNESS-277.md). No convertir datos contrafactuales, apoyos periódicos o desempates en etiquetas fuertes. |

Conservar cerrados DUAL-BOUNDARY-232, BRACKET-250, LOCALIZED-HARMONIC-FLUX-261 y validador 265. Para el aprendizaje, pasar del candidato artificial al [contrato de emisiones stock](FM1-EMITTED-CANDIDATE-DATA-CONTRACT.md). No entrenar si faltan grupos disjuntos o etiquetas cualificadas. La siguiente mejora deberá ganar identidades y conservar el baseline tras reserva independiente.

## Operativa y hardware

- [Cohorte PRACTICE](FM1-PRACTICE-COHORT-16C.md) provisional y ligada a versiones documentadas; `FM1-PRACTICE-TRANSFER/0` conserva intervención manual y promesas de importación por defecto ausentes. No editar PRACTICE.
- [TD-3-MO](TD3MO-ANALOG-REFERENCE-FUTURE.md): `DEFERRED_USER_HARDWARE`, planificación únicamente. No se piden pruebas ni grabaciones.
- Verificado [head Codex 2a13019](https://github.com/josxtm/FM1-USB-MULTIBOOT-/commit/2a13019e23b901a90edc29258a02e945811441bd), [CI 47557336277](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47557336277) correcto, [PR #119](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/119) abierta y en borrador, sin fusión. [RC1](RPI4-V040RC1-INDEPENDENT-QA-16C.md) reconstruida previamente, carrera ESRCH no resuelta en el head verificado. RC2 pendiente de publicación y de auditoría independiente; no duplicar Codex.
- Investigación x86-64 y ARM64 genérico. El [doble offline genérico](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47556870247) no acredita la Pi 4 física, ni ARM64 genérico es Android físico. Seguir sin depender del hardware del usuario.

## Resultados de arranque y siguiente adquisición

- **278 · [Censo](EMITTED-CANDIDATE-CENSUS-278.md).** 146 filas selladas; dos realizaciones nuevas LB302 reproducibles, dos referencias nuevas de altura y soporte. Entrenamiento BLOCKED: cuatro realizaciones forman un solo grupo conservador y no contienen un banco suficiente de negativos inequívocos. [QA de partición](EMITTED-CANDIDATE-PARTITION-QA-278.json) transferible como preparación de datos, no como selector.
- **279 · [pYIN como testigo](PYIN-EMITTED-PITCH-WITNESS-279.md).** Confirma periodicidad en 7/8 parejas de ataque admitidas pero no separa armónicos espurios ni eco/reataque en PCM idéntico. [Cruce posterior](PYIN-EMITTED-PITCH-POSTSCORE-279.json) con las etiquetas congeladas. No se toca el baseline.
- Siguiente adquisición: proyectos legítimos de otros productores con sintetizadores/cadenas distintos y rótulos incrustados o verificados. Censar negativos difíciles con oportunidad real y medir por identidad. No reutilizar Tectonic, ni los derivados de Xcalibur, como reserva para remodelar el método. Si aparecen grabaciones comerciales privadas autorizadas, fijar por adelantado alcance y segmentos, tras congelar versión y PCM. Solo anotar atributos observables con corroboración independiente; sin inventar MIDI, preset o instrumento, y sin publicar audio, fragmentos ni secuencias. Una referencia de altura/ataque no implica verificación de toda una canción.

### RC2 · Auditoría independiente posterior

[RPI4-V040RC2-INDEPENDENT-QA-16D](RPI4-V040RC2-INDEPENDENT-QA-16D.md) sustituye el estado anterior «pendiente de publicación»: [artefacto 15952660282](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47566135617/artifacts/15952660282) descargado, reconstrucción byte idéntica (snapshot `134bb50`), 127 PASS y 1 omitida, 12/12 repeticiones de terminación y control de proceso vivo, mutación negativa detectada. RC1→RC2 y rollback conservaron los datos de prueba con ZIP reales y servicio simulado. Docker ARM64 genérico alcanzó 2,5 GiB y no hubo OOM, pero no se mide margen físico. Pi 4 y Android físicos, systemd, instalación plenamente offline con ruedas redistribuibles, paridad musical y precisión ≥95 % siguen pendientes. Sin selección automática.

### Cortes 280–281 · Admisión de otras cadenas

[280](NEW-CHAIN-RENDER-ADMISSION-280.md): dos nuevos productores, render seco Namitryus/ZynAddSubFX con 352.800 tramas idénticas; Thaledric/VibedStrings excluido por geometría y PCM no repetible. [281](NAMITRYUS-CAUSAL-READBACK-281.md): 12 supresiones individuales de Namitryus alteraron el PCM hasta el borde; cero soportes atribuibles con la regla fijada. No se usaron transcriptores sobre entradas sin referencia admitida. Falta referencia independiente; entrenamiento sigue BLOCKED. La [RC2 revisada](RPI4-V040RC2-INDEPENDENT-QA-16D.md#revisión-posterior-de-la-rc2-snapshot-74fa669) se reconstruyó byte a byte; los cambios entre paquetes no alteran motores.

### Corte 282 · Entrada nueva de VCV Rack

[Interphase, Multivibrator](INTERPHASE-RACK-ADMISSION-282.md): licencia y ZIP verificados, 709 comandos serializados en cinco pistas, 43 módulos/92 cables. Rack Free 2.6.6 y TwinSlide exacto cargados en Linux; faltan ocho paquetes del grafo y no hay PCM sincronizado ni reserva admitida. MonoSlide tiene pitch y gate conectados, pero no slide. El siguiente paso es comparar repetibilidad del grafo completo y verificar comandos con instrumentos pasivos, no entrenar desde comandos no oídos.

### Corte 283 · Cribado paralelo de pares NeuralAcid

[NeuralAcid](NEURALACID-PAIRED-ENTRY-283.md), tres WAV fijados, piano rolls y JSONL originales: seis celdas ocupadas sin ventana dentro del audio en la rejilla nominal de 120 BPM; no se puede asumir alineación ni Note Off. Un solo sintetizador y generador sintético, no reserva de productores. Sin inferencia, ajuste de reloj retrospectivo ni entrenamiento. Interphase continúa como fuente independiente en preparación.

### Corte 284 · Caesium: mezcla publicada frente a stems

[Informe](CAESIUM-STEM-CLOCK-284.md). Maestro con PCM exacto al de Codex; 16 stems con dos decodificaciones repetibles pero con distinta duración respecto del maestro. Cero de 22 ventanas de la suma acreditan reloj compartido bajo el protocolo fijado; controles maestro/maestro y retardo controlado correctos. No transferir etiquetas temporales ni entrenar sobre estas parejas. El nuevo exportador de Codex sirve para censar emisiones, no para obtener etiquetas; no duplicar la inferencia de canciones completas.

### Cortes 285–286 · Atribución causal y discrepancia de altura 808

- **285, QA causal [Caesium](CAESIUM-KICK-INTERVENTION-285.md):** en un derivado de dos stems, los tres testigos acústicos de bombo siguen su reloj al moverlo 250 ms; Dettato emite seis notas 36 de kit sin stem de bombo en el brazo de sintetizador aislado. No filtrar por GM. Contrato de evaluación, no selector ni banco del máster.
- **286, [Nullsample](NULLSAMPLE-PAIRED-ENTRY-286.md):** 174/174 notas de comando concuerdan JSON/MIDI dentro de 3 ms y PCM repetible; solo 6/20 sondas aisladas de bajo confirman altura bajo el criterio fijado, negativo 0/20. Mantener como comando de un generador, no reserva musical. Próxima evidencia: inferir la trayectoria del render lossless con reloj de síntesis, sin retocar la regla de admisión por pico.

La Fase 16D permanece abierta: no hay datos independientes suficientes para entrenar ni activar clasificación. `confidence:null` / `BLOCKED_FOR_SELECTION`.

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

## Estado final: PARTIAL_COMPLETED_WITH_BLOCKERS

Véase el [cierre administrativo](PHASE16D-CLOSURE.md). Los estados «abierta» en el historial describen la revisión en ese momento; no se reabre la fase.
