# FM1 MUSIC ANALIZER · Punto de reanudación Codex, fases 15B–15C

Auditoría 027, 05/12/2026. **No reconstruir ni sustituir trabajo inédito de Codex**. Primero recuperar su sesión y revisar sus cambios locales. Rama de ingeniería `feat/fm1-music-analizer-hybrid-engine` y [PR #119](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/119), borrador sin cambios desde Dot. Último commit Codex verificado: `fd277576994a212f47f33a9acd083369a7db5d1a`; [CI 47518439964](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47518439964) SUCCESS, no prueba de hardware. Los 76 commits eran el desfase informado en la auditoría con Dot `d74f449`, **no el recuento actual**. Último commit Dot anterior a este traspaso: `00ad6ddbb3a85d479925a53f16914e04f4bda06d`; cortes científicos hasta 242. El commit de este documento y los posteriores no forman parte del snapshot.

Siempre `confidence:null` / `BLOCKED_FOR_SELECTION`. Versión candidata v2.78 **técnica**, no precisión certificada ni sustituto del maestro privado. Mantener el stock íntegro, sin selección retrospectiva, unión global ni cambios de duración mínima. El catálogo no es orden para activar experimentos.

## A. Implementar o verificar únicamente infraestructura

1. **Tras recuperar el estado local**, comprobar qué guardas ya están implementadas. Integrar solo regresiones técnicas aún ausentes: integridad WAV/PCM, procedencia de lote/ventana e identidad exacta de operación. Los [15 vectores 239](DUAL-BOUNDARY-STRUCTURAL-VECTORS-239.json) sirven para cotejar negativa y positivamente enlace evento/token, veto, reciprocidad, soporte, colisión y duplicado. Son QA sintético de geometría, **no** prueba de que el cargador Codex pase ni permiso para materializar propuestas.
2. Mantener `confidence:null` y separar en el manifiesto **notas iguales / activaciones iguales / procedencia igual**. Geometría, posición, tamaño, orden del lote, padding, modelo SHA, ORT, proveedor e hilos forman parte de la identidad de un testigo. Contratos y rollback en [239–242](PHASE15C-CONSENSUS-QA-239-242.md) y [231/233](BP-ONNX-MICROBATCH-231.md).
3. Pi 4 Model B, 4 GB, Raspberry Pi OS Lite 64 bits, Cortex-A72. Android por red local, análisis offline y motores pesados **secuenciales**. Presupuesto inicial orientativo de procesamiento 2,5 GiB, **no certificación física**. [Matriz de hardware](RPI4-SCIENCE-MATRIX-15B.md). Medir pico, latencia, cachés/carga, almacenamiento temporal y ausencia de red en una instalación limpia; si el perfil no cabe, abstenerse/derivar a laboratorio en vez de cambiar parámetros musicales silenciosamente. No duplicar instalador.

## B. Reproducir, en este orden

| Cortes | Qué recupera Codex | Estado |
|---|---|---|
| [223](TECTONIC-HISTORICAL-RECLIP-223.md), [230](TECTONIC-COMMON-230.md) | Recorte Tectonic con PCM exacto si dispone de la realización histórica admisible; comparación por identidad y guardas. | PASS técnico del recorte, no de render desde cero ni fidelidad global. |
| [224](MOMO-PCM-REPRODUCTION-224.md), [226](MOMO-ALTERNATE-DURATION-226.md), [227](MOMO-EARLY-END-CAUSAL-227.md) | Los diez PCM reproducibles de Momo64; controles causal/mezcla y final prematuro que ya existe en RAW. | PASS de realización; alternativo no añade; contrafactual no es entrada de inferencia. |
| [214](JERSEY-REPRODUCTION-KIT-214.md), [237–238](DETTATO-DUAL-BOUNDARY-JERSEY-237-238.md) | Seis brazos P reproducibles y negativo archivado de 232: 0/16 propuestas, aunque tres RAW completas de XPS se perdieron por score. | No hay un candidato BP próximo en XPS; los dos ataques de XPM pertenecen a otro PCM. |
| [229](OPL2-SYNCARP-ALTERNATE-229.md), [234](ENDLESS-ROAD-RESERVE-234.md) | Seis entradas acotadas Monodream/Paolo; bajo seco Endless Road y controles separados. | No añadir material excluido ni convertir abstenciones en éxito. |
| [236](ENDLESS-ROAD-DRUM-ATTRIBUTION-236.md), [239–242](PHASE15C-CONSENSUS-QA-239-242.md) | Atacar atribución con todas las emisiones; dos montajes sintéticos, guardas estructurales, mapa anónimo de Tectonic y máscaras. | QA reproducible, no recuperación musical aprobada. |

El [índice de fase 15](PHASE15-SCIENCE-TRANSFER-INDEX.md) y los [manifiestos 208](realizations/INDEX-EXTERNAL-REALIZATIONS-208.json) son el mapa canónico de alcance y licencias. No confundir un nuevo render con el WAV original, ni reutilizar comparaciones de realización distinta.

## C. Investigar, sin ponerlo por defecto

- **232 congelado:** plan SHA `961bb57c3bfa0a17aa8bd61749b59ffe8ff061865966d27b6d66acda4dc8b068`. Tectonic 144/16/30 → 152/16/22, +8/−0, cero FP nuevos en alcance, F1 86,23→88,89 %, cobertura 8/47. **Jersey FAIL de recuperación**; Endless Road se abstiene; 239 se abstiene en 11 descartes (3 coincidencias AM, nivel y homófono vetadas por choque). Falta reserva positiva con oportunidades en tres cadenas independientes y negativos que superen también la guarda de choque. No retocar tolerancias para recuperar casos vistos.
- **240:** de 13 completas restantes, 10 carecen de ataque RAW cercano; tres tienen final RAW prematuro. Las 13 aciertan en BP, una también en v2.77. Requieren dos familias de mecanismo, no aflojar 232. De nueve completas omitidas por todas las salidas finales, BP acierta ocho ataques; no inferir final audible desde el comando. Un ataque no aparece en ninguna. Ficheros de referencia no se usan como entrada de propuesta.
- **242:** 6 omisiones sensibles a máscara, diez candidatos (4 empates, 6 con único dueño mayoritario del mismo pitch, de los que dos corresponden a un ataque correcto). El dueño stock debe conservarse, no se puede asumir que reponer el hueco sea inocuo.
- **231/233/241:** lotes pequeños reducen 612 → 251–255 MiB x86 en estrés 231, pero cambian crudos de Neon hasta 0,140105 al mover lote/posición o 0,208934 al invertir. En 241 lotes 1/2 conservan los eventos de ambos montajes y no cruzan umbral; lote 2 no conserva activaciones exactas. No elegir por F1 ni usarlo como identidad stock de testigo. [225](ARM64-WHEEL-ABI-PREFLIGHT-225.md) es disponibilidad de paquetes por metadatos, no instalación offline reproducida.

## D. No incorporar

[220](NATURAL-ALTERNATE-EVIDENCE-220.json) no autoriza rescate con YourMT3+; [221–222](STEREO-LAG-INDEPENDENCE-221-222.md) confunde 4/12 negativos y no autoriza atribución; [228](FIN-TIMBRE-CROISE-228.md) no separa final de cola/eco; [235](ENDLESS-ROAD-PITCH-BRACKET-235.md) empeora el timbre retenido. En [236](ENDLESS-ROAD-DRUM-ATTRIBUTION-236.md) se rechaza el veto por coincidencia tonal: tira de 13 a 2 los golpes emparejables. Ningún GM confirma instrumento, rol o síntesis. No tocar el reproductor FMP2/FVS1 validado ni inferir preset exacto.

## E. Bloqueos y procedimiento de seguridad

- **Reserva y selección:** pendiente validación positiva independiente, controles duros con exposición real, calibración por dominio y portabilidad CPU. Cero altas no es cero riesgo. No promover por informe de laboratorio.
- **PRACTICE:** futura exportación offline de secuencia/patrón, rol/familia inciertos y, cuando exista evidencia, aproximación ADSR/filtro/modulación. Registrar herramienta, revisión, unidades, procedencia y abstenciones; no exportar como preset original ni prometer compatibilidad si la ficha del firmware no verifica la capacidad exacta. No modificar PRACTICE ni requerir conexión posterior a la Pi para leer el artefacto.
- **Reproducibilidad:** Tectonic WAV `61b06a2e779b2627e8b6e6e45552e19b87af5f4603299d9dac1868cf79277bf8`, PCM `63d197a8f2e6b09ffc6bcb32dcf0e927447e40ca2dbd613843db5a0d70739bd1`, referencias `84c2c7a60ed73e096b4d1545a1f16e2b2e6a0f2834264a4a81f9acc957b76386`. 239 estructural SHA `ea2ab33b9e45ba8c5568454cc4cee60afc5ecee9bf5272a1e9609e6737cc821e`; hashes, licencia y ensayos por caso en el [informe 239–242](PHASE15C-CONSENSUS-QA-239-242.md). Motor BP 0.4.0/ORT 1.20.1 con ONNX Apache-2.0 230.444 B, modelo SHA `2c3c1d144bfa61ad236e92e169c13535c880469a12a047d4e73451f2c059a0ec`; Dettato 2.0.1/Torch 2.7.1 CPU, SoXR, SoundFile, cuatro pesos 112.758.556 B declarados Apache-2.0 en sus fichas. Recursos x86 por método en la matriz; no redistribuir pesos ni conjuntos externos sin licencia verificable. Audio dentro del perfil local; temporales medidos al hacer QA físico.
- **Rollback:** revertir solo la incorporación técnica que falle, sin reescribir los datos de referencia. Emitir el stock íntegro y descartar lista diagnóstica, conservar eventos y procedencia anteriores. Mantener maestro privado, CI y PR separados. No certificar 95 % a partir de bancos parciales.

### Continuación inmediata: corte 243

[Cribado 243](DUAL-BOUNDARY-ARCHIVE-TRIAGE-EVIDENCE-243.json), SHA `615e2ad2ec1583245eb35f0d99db0caed55e138c43ca715193b3b6a32f0b0c89`: cuatro cadenas de archivo, diez WAV exactos, cero descartes por puntuación. Etiqueta **SKIPPED** como reserva. No repetirlos buscando aprobación. La próxima admisión debe priorizar arreglos nuevos polifónicos con bajo, ataque y percusión, verificar referencia separada y congelar PCM antes de inferir. No se modifica la rama de Codex.

[244 · Admisión prospectiva de tres productores](RESERVE-RENDER-ADMISSION-244.md): seis renders nativos, ninguno con PCM repetible y dentro de escala en la ventana. BLOCKED antes de inferir; no rebajar la exigencia ni tratar esos casos como errores de transcripción.

[245 · Realización MilkyGoose derivada](MILKYGOOSE-ADDITIVE-RENDER-245.md): tres pistas tonales aisladas se repiten con PCM idéntico. Suma a ganancia fija con pico 0,477 FS. PASS técnico, sin sustituir el original 244. Antes de probar 232 quedan pendientes las referencias verificadas y la admisión musical. No computar como reserva positiva aprobada.

### Cortes 246–248 · MilkyGoose: referencia y omisión anterior a REPAIR

[246–247](MILKYGOOSE-CAUSAL-CONSENSUS-246-247.md) y [248](MILKYGOOSE-BASS-ISOLATION-248.md). El derivado tonal tiene 24/27 contribuciones reproducibles; el subconjunto de bajo consta de nueve notas, sin FP exhaustivo. En mezcla: Basic Pitch 9/9 ataques, Dettato 0/9 desde RAW. En bajo aislado con la misma ganancia, Dettato 8/9 ataques y completas, pero seis emisiones espurias de percusión; Basic Pitch 9/9. Las coincidencias de octava en mezcla no identifican una fuente. **Reproducir como diagnóstico, no incorporar**: cero descartes por puntuación, sin oportunidad para 232; no es una reserva positiva. No unir resultados ni sustituir RAW, calibrar o transponer. Próxima reserva: buscar descartes y testigo BP de ambos límites antes de puntuar etiquetas. `confidence:null/BLOCKED_FOR_SELECTION`.

## Fase 15D · estado publicado y orden de reanudación

PR #119 en borrador, head verificado [f2d9862](https://github.com/josxtm/FM1-USB-MULTIBOOT-/commit/f2d9862b1b6bd9449a36b15d0c7c30a3aec099aa), [CI 47536751921 SUCCESS](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47536751921). El comparador confirma que este head **contiene 388bb89** (0 detrás, 100 por delante); la cifra anterior de 116 commits pendientes ya no describe ese punto. No se afirma estado de cambios locales, compatibilidad física o integración privada.

- **A. Implementar infraestructura:** únicamente conservar metadatos de etapa y causa de final (pico, caída de trama, nuevo ataque y mínimo), sin alterar inferencia, si aportan trazabilidad. Ver el contrato y reproducir antes de cambiar nada.
- **B. Reproducir:** [250/251/253](PHASE15D-TECTONIC-PRE-RAW-250-253.md) (commit `3674149`), [252](DUAL-BOUNDARY-HARDNEG-252.md) (`7e332f1`) y [254](TONAL-ATTACK-DRUM-ATTRIBUTION-254.md) (`d173995`), con identificadores de PCM, SHA, parámetros, QA, recursos y límites en cada informe/JSON. Los ensayos son de solo lectura y no sustituyen el baseline.
- **C. Investigar:** RECOVER-MISSING-RAW, con hipótesis diferente a la portadora delimitada rechazada; RECOVER-PREMATURE-RAW-END con evidencia que separe fuente, continuidad y cola. No exponer stems ni referencias al decisor. Buscar reserva de otro productor con descartes elegibles y coincidencia de ambos límites para 232.
- **D. No incorporar:** BRACKET-250 (control de eco FAIL), rampa tonal global, veto GM o por octava; ninguna unión de motores. Rollback: conservar GROUPED stock, descartar propuestas diagnósticas.
- **E. Bloqueado:** DUAL-BOUNDARY-232 operativo y recuperación automática; no hubo exposición final en 252, no se ha demostrado una reserva positiva. Raspberry Pi física y selección permanecen bloqueadas. `confidence:null/BLOCKED_FOR_SELECTION`.

- **249/255 · Reproducir diagnóstico, no incorporar:** [ablación MilkyGoose](MILKYGOOSE-POLYPHONIC-PRE-RAW-249-255.md) (`afe26c4`). B 8/9 ataques RAW, B+P 3/9, B+M y mezcla 0/9, B_RMS 8/9. Antes de RAW desaparecen los picos de ataque, aunque el carril HCQT fundamental conserva energía. 250 solo recuperó una completa en un brazo contrafactual, no en las mezclas originales. No transponer, no activar ni seleccionar. Próximo: nuevo productor con oportunidades 232, patrón nuevo de evidencia pre-RAW y prueba preservando propietario de máscara.

- **256 · Reproducir diagnóstico, no incorporar:** [un solo dueño de máscara](BP-MASK-ONE-OWNER-256.md) (`3cee42a`). Paridad stock 173/173. En las seis omisiones: cuatro candidatos empatados, cuatro siguen cortos y dos solapan al dueño. Cero altas admisibles. Una división del dueño requeriría su propio contrato atómico y evidencia independiente de cierre y ataque.


### 257 · DUAL-BOUNDARY-232: falso positivo con eco reproducible

[Informe y manifiesto 257](DUAL-BOUNDARY-ARCHIVED-257.md). **No incorporar como selector.** Cinco realizaciones históricas selladas, 14 bajas por puntuación, 13 dentro de soporte, dos propuestas tras todas las guardas. Bass House seco: +1 coincidencia completa con banda dominante (referencia parcial), ninguna identidad perdida en ese eje. Settel con eco: 32/0/0 → 32/1/0, sin pérdidas y con un falso positivo añadido; el seco no propone nada. Esto refuta la suficiencia de las guardas de 232 para despliegue. Conservar Tectonic como desarrollo y Settel L/E como QA negativo; no ajustar las tolerancias sobre él. `confidence:null` / `BLOCKED_FOR_SELECTION`. Rollback: descartar propuestas y conservar GROUPED.

**Codex observado (solo lectura):** PR #119 borrador en `07e24fb`, QA `47537004489` verde. El paquete experimental `15939478063` figura disponible en CI `47536999708`; no es validación física de Raspberry Pi 4 ni revisión de la implementación por Dot.


### 258 · Testigo de retardo fuera del ajuste

[HELDOUT-DELAY-WITNESS-258](HELDOUT-DELAY-WITNESS-258.md). **No incorporar como corrector.** Un solo operador aprendido fuera del candidato reconoce 3/3 retardos sintéticos, pero es indistinguible de 3/3 reproducciones PCM idénticas. En Settel E ubica 237 ms exactos y solo explica 2,22 % en el candidato falso de 257. Conservar como QA de ambigüedad y no rebajar la exigencia local. Cero altas/bajas; GROUPED y confianza permanecen intactos.


### 259 · Admisión de contrastes causales de fin RAW

[TECTONIC-RAW-END-ADMISSION-259](TECTONIC-RAW-END-ADMISSION-259.md). **Reproducir diagnóstico; intervención bloqueada.** Dos renders íntegros recién hechos difieren en 585.574 de 604.800 frames. La pareja tonal 7–9 y la de charles también discrepan. El resultado PCM 223/230 congelado no se modifica. En las tres ventanas prematuras el contraste nulo local quedó por debajo de 0,0001 FS, pero eso no demuestra continuidad ni cumple la admisión bit a bit. No restar notas, no promover corrector. Priorizar cadena determinista o nuevo diseño con réplicas nulas antes de ampliar finales.


## Fase 16 · Recuperación neuronal y precisión avanzada

[Índice de fase 16](PHASE16-SCIENCE-TRANSFER-INDEX.md). Mantener `confidence:null` / `BLOCKED_FOR_SELECTION`. [261](LOCALIZED-HARMONIC-FLUX-261.md) es **QA negativo**: la puerta de flujo multirresolución no corrobora los nueve ataques del bajo y acepta modulación y ecos en controles. No integrar ni relajar su puerta. DUAL-BOUNDARY-232 queda congelado con el fallo 257 y Tectonic 259 no sustituye el PCM histórico.

- **260 · A, diagnóstico causal acotado:** [DETTATO-NEURAL-BRANCHES-260](DETTATO-NEURAL-BRANCHES-260.md). Las seis cabezas se mantienen bit a bit con los observadores en 8/8 brazos; sustituir el contexto de la mezcla por el del bajo aislado devuelve 6/7 picos de ataque, cambiar solo el stem directo devuelve 0/7. No implica recuperar notas en inferencia real ni identifica una capa individual. Usar como QA y priorizar localización dentro del camino contextual, no desplegar donantes.


### 262 · Contraste por tramos de Dettato

[CONTEXT-DELTA-262](CONTEXT-DELTA-262.md), **A: diagnóstico causal de laboratorio**. El primer tramo convolucional 0–4 ya cambia el resultado en ambos sentidos. También lo hacen por separado las dos atenciones finales; la GRU final sola no cambia los objetivos. Los trasplantes alteran picos fuera de los objetivos y requieren un donante aislado. No incorporar ni suprimir capas. Próxima prueba: localizar la pérdida dentro de 0–4 o ensayar un testigo conservador a partir solo del PCM original, con fuentes confundibles y reserva nueva.


### 263 · Verificación técnica ARM64 de Codex

[Informe 263](CODEX-ARM64-NATIVE-QA-263.md): CI nativa Ubuntu ARM64 en `87c1f58`, 110 pruebas superadas y una omitida, Basic Pitch ONNX de verdad. Aparte, 8/8 pruebas del servidor y una exportación verificada con el head `79a00cd` en x86-64. No es instalador v0.2.0, marcha física en Pi 4 ni equivalencia entre versiones de ORT.

**Después:** [candidata v0.2.0 experimental](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47549846158/artifacts/15944962147) publicada. Dot reconstruyó el ZIP interior exacto desde `6a3d9f9` y verificó 126 entradas del manifiesto. No incluye modelos ni wheelhouse; no instalada en Pi 4. El head `26e7fb7` tiene la CI ligera en verde y absorbe 260–261.


### Fase 16B · Cierre 232 y diagnóstico por operador

[Índice de fase 16B](PHASE16B-SCIENCE-TRANSFER-INDEX.md). DUAL-BOUNDARY-232 queda **rechazado como selector automático** y congelado con el control Settel 257. [264](CONTEXT-OPERATOR-SPLIT-264.md) verifica paridad y distingue convolución temporal y mezcla de alturas en 0–4: trasladar solo la segunda rescata los picos del bajo en laboratorio, sin reproducir la pérdida inversa y con numerosos cambios colaterales; la interacción coherente D→P reproduce el contraste bidireccional. No usar donantes ni desactivar capas. CONTEXTUAL-CANDIDATE-AUDIT queda experimental, sin selección ni cambios sobre el motor. `confidence:null/BLOCKED_FOR_SELECTION`.


### Auditoría posterior · v0.3.0 experimental publicada

[Informe independiente de v0.3.0](RPI4-V030-INDEPENDENT-QA-16B.md): [artefacto 15945643822](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47551801032/artifacts/15945643822), reconstrucción exacta desde `379de04`, SHA interior `5bd14ef1…497e`, 132 archivos verificados, 119 PASS y 1 omitida sobre la extracción x86-64. No incluye modelos ni wheelhouse y no acredita instalación en Raspberry Pi 4. En CI separado, Dettato ejecutó un sintético en Ubuntu ARM64 y Basic Pitch ONNX parcial pasó sin red en contenedor ARM64.


### 267 · Ajuste conjunto de octava y falsación de fuente

[OCTAVE-COMPETING-FIT-267](OCTAVE-COMPETING-FIT-267.md), **A · diagnóstico; C · rechazado como selector**. Censo ciego en PCM Tectonic exacto: 9 candidatas BP con RAW a +12/+24, 7 abstenciones y 0 altas; Dettato conserva 144/16/30, cero recuperaciones. Los parciales impares exclusivos reconstruyen una contribución grave, pero también **12/12 intermodulaciones y 12/12 ecos largos** sin nueva fuente. Gemelos de PCM idéntico no distinguen eco y disparo. Conservar vectores y salidas stock, no integrar ni repetir con otros umbrales. Próxima hipótesis debe aportar evidencia separada de novedad temporal o un reloj de referencia acústica admisible.


### 268 · Dos bancos secos, referencia de duración congelada

[DRY-GATE-RESERVE-PREFLIGHT-268](DRY-GATE-RESERVE-PREFLIGHT-268.md), **A · diagnóstico; PASS de admisión técnica**. Dos productores, mismo motor TripleOscillator; doble render con PCM idéntico y 26/26 testigos por supresión individual sin fuga. El soporte operativo termina medianamente +120,49 ms respecto al comando en Stanley y −123,25 ms en Xcalibur. No son correcciones: evaluar reloj de comando y apoyo acústico por separado. Sin inferencia en este corte; los contrafactuales son solo referencia. Congelar receta, SHA y controles; si se usan para ajustar no son reserva. Nada que incorporar a producción.


### Fase 16C · Aprendiz de candidatos y transferencia de contexto

[Índice 16C](PHASE16C-SCIENCE-TRANSFER-INDEX.md) y [contrato 269–270](FM1-CANDIDATE-LEARNER-DATA-CONTRACT.md). 264/266 se conservan como diagnóstico; 265 queda cerrado como selector. El aprendiz PCM (320 bytes de coeficientes+escala en float64) redujo FP en sintéticos, pero perdió positivos y aceptó copias no identificables. En Tectonic auditó 27 candidatos efectivos de Basic Pitch: nueve oportunidades retrospectivas completas, **cero altas con la logística**; la regla simple genera nuevos FP. Rechazado como selector, no reajustar en los mismos datos. La [cohorte funcional provisional de 15](FM1-PRACTICE-COHORT-16C.md) distingue importaciones y capacidades, sin modificar PRACTICE. Codex `85b0745` incorporó documentación hasta 268, CI 119 PASS+1 omitida; RC1 aún sin publicar en la revisión. Pi 4 física pendiente.


### 271–272 · Ensayos de duración y subgrave seco

[Dos relojes 271](DUAL-CLOCK-STOCK-271.md): Stanley BP obtiene 5 notas completas de comando y 0 de soporte; Dettato pierde sus 16 ataques RAW al llegar a GROUPED y emite 20 eventos de percusión sin fuente de percusión. Xcalibur exhibe finales tardíos en ambos relojes. [pYIN 272](PYIN-SUB-VOICE-272.md): 19/20 ataques correctos (1 FP), **16/20 notas completas de soporte**, frente a 0 de ambos motores en el mismo PCM. No conserva todas las identidades de comando o RAW y no separa fuentes en mezcla; solo método de diagnóstico acotado, no activar. Próximo paso: reserva de otra cadena y atribución temporal preparada antes de comparar, sin reajustar este alcance.


### Cierre de esta tanda · Reserva IDMT y RC1 publicada

[273](PYIN-IDMT-TRANSFER-273.md): pYIN fijo aporta 14 identidades completas exclusivas en cuatro líneas de bajo eléctrico, pero pierde 39 de BP y baja F1 de nota completa de 24,80 % a 23,93 %. No extender el resultado seco de 272 ni unir detectores. [Auditoría RC1](RPI4-V040RC1-INDEPENDENT-QA-16C.md): ya publicada; reconstrucción exacta de 350.059 bytes/139 entradas más manifiesto. En local 1/3 suites completas pasa sin cambios; dos repeticiones fallan solo por ESRCH en la prueba de salida del trabajador, reproducible en 4/10 aisladas y acotada al observador de prueba. Variante local del observador 10/10 y suite 122+1 omitida, sin modificar artefacto ni Codex. Dual offline ARM64 genérico con preparación online y ruta Basic Pitch ONNX parcial; Pi física pendiente.


### 274 · Predicción de timbre FM por índice temporal

[FM-DYNAMIC-SURROGATE-274](FM-DYNAMIC-SURROGATE-274.md), diagnóstico **FAIL para producción**. Predicción de 16 armónicos en altura/velocidades retenidas sin ancla PCM objetivo. MSFA: 0,020700 estacionario → 0,002439 dinámico en mediana, pero dos voces empeoran frente al comparador temporal en casos individuales (>0,010) y el filtro admite indebidamente el negativo de dos pares con eco. No usar el ajuste como identificación de preset, selector o sustituto FMP2/FVS1. Sin cambios de pesos, vectores, firmware o motor.
