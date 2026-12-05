# Fase 15 · índice científico y banco común

Auditoría 024 · 05/12/2026. Continúa [Fase 14, cortes 112–212](PHASE14-SCIENCE-TRANSFER-INDEX.md). `confidence:null` / `BLOCKED_FOR_SELECTION`. Objetivos orientativos: ataques/reataques 30 %, separación 25 %, métodos neuronales 20 %, reconocimiento/timbre 15 %, auditoría Codex 10 %. Los controles del inicio de fase son **desarrollo**; ninguna corrección musical aprobada.

| Corte | Tipo | Decisión |
|---|---|---|
| [213](FOUR-GATED-ATTACKS-213-215.md) | A · Diagnóstico / E · QA transferible | WAV exacto de Codex: tres candidatos pasan ataque, no tienen soporte tonal suficiente y se descartan por duración. Comparación de cuatro motores. |
| [214](JERSEY-REPRODUCTION-KIT-214.md) | E · Transferible técnico | 6/6 brazos Jersey P reproducidos en PCM, proyectos y recortes; PEAK diferente. Sin reinferencia ni oráculo transferido. |
| [215](FOUR-GATED-ATTACKS-213-215.md) | B · Evidencia experimental | YourMT3+ detecta los cuatro ataques de prueba, pero ningún fin pasa tolerancia. No usar como transcriptor primario. |
| [216](PITCH-PRIOR-RESIDUAL-NMF-216.md) | B · Experimental, FAIL | Separa el bombo sintético sin resonancia, pero confunde eco, resonancia y AM; altera huecos. |

| [217](CODEX-ATOMIC-BINDING-217.md) | E · PASS técnico, sin autorización musical | 11 vectores 202, 7 tests nativos y 12 sondas independientes verifican vínculo atómico y baseline intacto. |
| [218](MIXED-REATTACK-NEURAL-COMPLEMENT-218.md) | B · Experimental, FAIL | YourMT3+ no aporta ataque exclusivo y añade 2 falsos candidatos en modulación. REPAIR conserva RAW correcto y gana 6 finales de la voz competidora. |
| [219](SCNET-BASE-LOCAL-BASS-219.md) | B · Experimental, FAIL acústico | Separación neuronal oficial reproducible en CPU; 12/12 huecos de bajo contaminados pese a mejor error durante ataques. |

| [220](NATURAL-ALTERNATE-OMISSION-220.md) | B · Experimental, FAIL | YourMT3+ omite el objetivo tonal en mezcla Immelmann y no aporta el final de Jersey; el testigo directo no se traslada. |
| [221–222](STEREO-LAG-INDEPENDENCE-221-222.md) | B · PASS lineal / FAIL para atribución | Cómodo en dos fuentes lineales; confunde 4/12 negativos estéreo de una sola voz y admite un PCM causalmente ambiguo. |
| [223](TECTONIC-HISTORICAL-RECLIP-223.md) | E · Transferible técnico | Recorte Tectonic histórico reproducido con WAV/PCM exactos; rechaza el render nativo distinto. Sin nuevo render certificado. |

| [224](MOMO-PCM-REPRODUCTION-224.md) | E · Transferible técnico | 10/10 PCM Momo64 exactos desde recursos oficiales; manifiesto por realización, verificador 10/10. |
| [225](ARM64-WHEEL-ABI-PREFLIGHT-225.md) | A · Preselección técnica | AArch64 CP312 muestra mejor disponibilidad de wheel; instalación offline completa y Pi 5 física no probadas. |
| [226](MOMO-ALTERNATE-DURATION-226.md) | B · Experimental, FAIL | Dettato reproduce 27/2/1 en ambas mezclas cortas. YourMT3+ no recupera ninguna identidad adicional. |

| [227](MOMO-EARLY-END-CAUSAL-227.md) | A · PASS causal, sin corrección | El final de p52 ya es prematuro en RAW; un contraste de gate muestra soporte posterior sin atribuir el Note Off desde la mezcla. |

## Banco común: admisión por realización, no por nombre

- **Comparación nueva ejecutada:** `short_reattacks` del [manifiesto 213–215](FOUR-GATED-ATTACKS-EVIDENCE-213-215.json). Exactos WAV, PCM y referencias analíticas. Control de una voz, 3 s, no una reserva. [218](MIXED-REATTACK-FROZEN-218.json): misma fuente PCM para cuatro motores en seis escenas sintéticas con voz competidora y bombo, 12 s. [219](SCNET-BASE-LOCAL-BASS-219.md) reutiliza ese WAV como desarrollo acústico, no otra reserva.
- **Candidatos ya fijados:** [manifiestos 208](realizations/INDEX-EXTERNAL-REALIZATIONS-208.json) de Neon Skyline, Jersey XPM, Tectonic, Nifty B0 e Immelmann A. Referencias de comandos y soportes parciales/no exhaustivos según cada manifiesto; para comparar motores, comprobar exactamente el PCM de origen y declarar por separado el preprocesamiento de cada motor. Jersey P 179–181 tiene además la [reproducción 214](JERSEY-REPRODUCTION-KIT-214.md); los brazos O/H son QA contrafactual, no entradas de producción.
- **Momo64 admitido:** [224](MOMO-PCM-REPRODUCTION-224.md), diez PCM históricos y referencias canónicas de despacho. [226](MOMO-ALTERNATE-DURATION-226.md) añade comparación parcial; no es una reserva nueva.
- **Por incorporar con congelación común:** Paolo, Farhad, Monodream y Acid Techno WIP. Los resultados históricos no sustituyen un manifiesto de realización/versión y referencias exactas. No mezclar versiones de renders, no contar una repetición como banco independiente.
- **Próxima puerta:** adquirir positivos observables de reataque de una cadena productora diferente con controles difíciles; cotejar las mismas referencias en Dettato, Basic Pitch, YourMT3+ y v2.77 antes de proponer una acción. El [223](TECTONIC-HISTORICAL-RECLIP-223.md) valida exactamente el recorte local cuando se dispone del render resuelto histórico. Priorizar transcripciones con separación constatada, preservar todas las identidades y abstenerse en eventos indistinguibles. Métodos, licencias, CPU/RAM, compatibilidad offline y ARM64 se evalúan por checkpoint/entorno, no por la marca del motor.

La adaptación a PRACTICE se hará mediante contrato, no se modifica ese módulo. Ningún patrón no comprobado se atribuye a un artista comercial.

### 228 · Duración: firma armónica antes y después del final

[FIN-TIMBRE-CROISE-228](FIN-TIMBRE-CROISE-228.md) · **D. Rechazado; B. QA reutilizable.** El perfil fijo no conserva la identidad p52 de Momo ni distingue de forma fiable sustain, release y eco. Publicados control generativo, métricas y hashes; no se cambian eventos. No repetir ajustes de umbral sobre este banco.

### 229 · Banco común de Monodream y Paolo

[OPL2-SYNCARP-ALTERNATE-229](OPL2-SYNCARP-ALTERNATE-229.md) · **A/B. Igualdad de seis entradas, alternativa sin ganancia exclusiva.** Admite A/K/D de Monodream y T/W/P de Paolo para el contraste causal declarado, no canciones completas ni reserva nueva. Conserva eje nominal y período verificado por separado, cuarentena de borde y percusión sin puntuar. Farhad y Acid Techno WIP quedan pendientes en el índice común.

## Fase 15B · Auditoría 026, Pi 4 de 4 GB

Consolidación: [220](NATURAL-ALTERNATE-EVIDENCE-220.json) no resuelve omisiones naturales; [221](STEREO-LAG-EVIDENCE-221.json) y [222](STEREO-LAG-STRESS-EVIDENCE-222.json) invalidan la separación estéreo como identificador de fuente; [223](TECTONIC-HISTORICAL-RECLIP-223.md) recupera el recorte exacto, no un render idéntico desde cero. [Jersey 214](JERSEY-REPRODUCTION-KIT-214.md) queda listo para reproducir los seis PCM autorizados. [Realizaciones 208](realizations/INDEX-EXTERNAL-REALIZATIONS-208.json): Immelmann A/Nifty B0 con etiquetas de alcance y procedencia, no fuentes contrafactuales desplegables.

| Corte | Clasificación | Resultado |
| --- | --- | --- |
| [230](TECTONIC-COMMON-230.md) | Diagnóstico / transferible técnico | 4 motores sobre 1 exacto; 174 de 190 comandos. Oráculo solo retrospectivo; 173 ataques, 165 completas. |
| [231](BP-ONNX-MICROBATCH-231.md) | Experimental | Ahorro RAM x86 y notas iguales en el conjunto, no equivalencia de activaciones. |
| [232](DETTATO-DUAL-BOUNDARY-232.md) | Experimental, PASS desarrollo | +8 completas en Tectonic, 0 regresiones en ámbito; cero propuestas en otros seis brazos históricos. |
| [233](BP-ONNX-RAW-COHORT-233.md) | Diagnóstico / QA | Cambios crudos ONNX por posición/tamaño; no corregidos. |

[Matriz científica ARM64](RPI4-SCIENCE-MATRIX-15B.md). La Pi 4 física (4 GB) no se ha ensayado; se distingue de metadatos de paquetes y medidas x86. Siguiente prioridad: reserva positiva de otro productor con descartes verificables, negativos que engañen simultáneamente a ambos motores y pruebas reales de ARM64 cuando esté disponible. No declarar 95 % global.

### 234–236 · Segundo productor, bajo y percusión

| Corte | Clasificación | Resultado |
| --- | --- | --- |
| [234](ENDLESS-ROAD-RESERVE-234.md) | PASS de admisión acotada / SKIPPED positiva 232 | Bajo de Endless Road reproducido; dos pistas excluidas. 232 se abstiene en bajo, eco, bajo+bombo y bombo solo. |
| [235](ENDLESS-ROAD-PITCH-BRACKET-235.md) | Experimental, FAIL | Interpolación de perfiles armónicos por pitch no mejora frente a la mediana global en alturas retenidas. |
| [236](ENDLESS-ROAD-DRUM-ATTRIBUTION-236.md) | Diagnóstico transferible / veto rechazado | La rama drum-kit confunde los 23 ataques del bajo seco con GM36. Rechazado filtrar por concurrencia. |

Ningún ensayo físico en Pi 4 ni corrector habilitado. Siguiente reserva para 232 necesita ejemplos documentados de score-discard, no ampliar a ciegas solo para contar más abstenciones.

### 237–238 · Contraste positivo de archivo y desacuerdo por causa

| Corte | Clasificación | Resultado |
|---|---|---|
| [237](DETTATO-DUAL-BOUNDARY-JERSEY-237-238.md#237--mismo-algoritmo-cuatro-realizaciones-acreditadas) | FAIL de recuperación / regresión diagnóstica | 4 WAV/PCM exactos. 0 altas en 16 descartes; las tres completas RAW perdidas en XPS no tienen ataque BP cercano. |
| [238](DETTATO-DUAL-BOUNDARY-JERSEY-237-238.md#238--puede-obtenerse-el-segundo-testigo-desde-el-decodificador) | FAIL de la hipótesis / trazabilidad reproducible | Los candidatos de ataque no superan la puerta stock en XPS; dos aparecen en XPM. No es un caso de rescatar descartes de duración ni se pueden cruzar realizaciones. |

Sin nueva reserva positiva validada, sin cambio de 232, sin selector ni ARM64 físico. La siguiente vía debe aportar evidencia distinta de una nota BP decodificada en XPS y probarse en una reserva nueva; no repetir cambiando las tolerancias sobre esos tres casos.

## Fase 15C · Auditoría 027

[Resumen para reanudar Codex](PHASE15B-15C-CODEX-RESUME.md). [239–242](PHASE15C-CONSENSUS-QA-239-242.md): 239 PASS estructural/negativos parciales; 240 clasificación de 13 restantes y 9 omisiones de nota completa; 241 igualdad de notas sin garantía de igualdad de matrices; 242 procedencia de máscara sin autorizar nuevas notas. [243](DUAL-BOUNDARY-ARCHIVE-TRIAGE-EVIDENCE-243.json): elegibilidad nula en diez realizaciones de archivo, no una reserva positiva. Se conserva 232 congelado, `confidence:null/BLOCKED_FOR_SELECTION`.

[244 · Admisión prospectiva de tres productores](RESERVE-RENDER-ADMISSION-244.md): seis renders nativos, ninguno con PCM repetible y dentro de escala en la ventana. BLOCKED antes de inferir; no rebajar la exigencia ni tratar esos casos como errores de transcripción.

[245 · Realización MilkyGoose derivada](MILKYGOOSE-ADDITIVE-RENDER-245.md): tres pistas tonales aisladas se repiten con PCM idéntico. Suma a ganancia fija con pico 0,477 FS. PASS técnico, sin sustituir el original 244. Antes de probar 232 quedan pendientes las referencias verificadas y la admisión musical. No computar como reserva positiva aprobada.

### Cortes 246–248 · MilkyGoose: referencia y omisión anterior a REPAIR

[246–247](MILKYGOOSE-CAUSAL-CONSENSUS-246-247.md) y [248](MILKYGOOSE-BASS-ISOLATION-248.md). El derivado tonal tiene 24/27 contribuciones reproducibles; el subconjunto de bajo consta de nueve notas, sin FP exhaustivo. En mezcla: Basic Pitch 9/9 ataques, Dettato 0/9 desde RAW. En bajo aislado con la misma ganancia, Dettato 8/9 ataques y completas, pero seis emisiones espurias de percusión; Basic Pitch 9/9. Las coincidencias de octava en mezcla no identifican una fuente. **Reproducir como diagnóstico, no incorporar**: cero descartes por puntuación, sin oportunidad para 232; no es una reserva positiva. No unir resultados ni sustituir RAW, calibrar o transponer. Próxima reserva: buscar descartes y testigo BP de ambos límites antes de puntuar etiquetas. `confidence:null/BLOCKED_FOR_SELECTION`.

### Fase 15D · cortes 250–254

- 250: hipótesis rechazada por eco indistinguible y ninguna ganancia natural. 251: diez oportunidades con pérdida antes de decodificar. 253: reconstrucción exacta de 220 extremos RAW y causa de tres finales prematuros. [Tectonic 250/251/253](PHASE15D-TECTONIC-PRE-RAW-250-253.md), [negativos 232/252](DUAL-BOUNDARY-HARDNEG-252.md) y [atribución 254](TONAL-ATTACK-DRUM-ATTRIBUTION-254.md).
- 252: nuevos negativos de acuerdo entre modelos, sin exposición final de 232. 254: rampa breve puede aumentar falsos percusivos de bajo; no usar como veto ni preprocesado universal.

- **249/255 · Reproducir diagnóstico, no incorporar:** [ablación MilkyGoose](MILKYGOOSE-POLYPHONIC-PRE-RAW-249-255.md) (`afe26c4`). B 8/9 ataques RAW, B+P 3/9, B+M y mezcla 0/9, B_RMS 8/9. Antes de RAW desaparecen los picos de ataque, aunque el carril HCQT fundamental conserva energía. 250 solo recuperó una completa en un brazo contrafactual, no en las mezclas originales. No transponer, no activar ni seleccionar. Próximo: nuevo productor con oportunidades 232, patrón nuevo de evidencia pre-RAW y prueba preservando propietario de máscara.

- **256 · Reproducir diagnóstico, no incorporar:** [un solo dueño de máscara](BP-MASK-ONE-OWNER-256.md) (`3cee42a`). Paridad stock 173/173. En las seis omisiones: cuatro candidatos empatados, cuatro siguen cortos y dos solapan al dueño. Cero altas admisibles. Una división del dueño requeriría su propio contrato atómico y evidencia independiente de cierre y ataque.


### 257 · DUAL-BOUNDARY-232: falso positivo con eco reproducible

[Informe y manifiesto 257](DUAL-BOUNDARY-ARCHIVED-257.md). **No incorporar como selector.** Cinco realizaciones históricas selladas, 14 bajas por puntuación, 13 dentro de soporte, dos propuestas tras todas las guardas. Bass House seco: +1 coincidencia completa con banda dominante (referencia parcial), ninguna identidad perdida en ese eje. Settel con eco: 32/0/0 → 32/1/0, sin pérdidas y con un falso positivo añadido; el seco no propone nada. Esto refuta la suficiencia de las guardas de 232 para despliegue. Conservar Tectonic como desarrollo y Settel L/E como QA negativo; no ajustar las tolerancias sobre él. `confidence:null` / `BLOCKED_FOR_SELECTION`. Rollback: descartar propuestas y conservar GROUPED.


### 258 · Testigo de retardo fuera del ajuste

[HELDOUT-DELAY-WITNESS-258](HELDOUT-DELAY-WITNESS-258.md). **No incorporar como corrector.** Un solo operador aprendido fuera del candidato reconoce 3/3 retardos sintéticos, pero es indistinguible de 3/3 reproducciones PCM idénticas. En Settel E ubica 237 ms exactos y solo explica 2,22 % en el candidato falso de 257. Conservar como QA de ambigüedad y no rebajar la exigencia local. Cero altas/bajas; GROUPED y confianza permanecen intactos.


### 259 · Admisión de contrastes causales de fin RAW

[TECTONIC-RAW-END-ADMISSION-259](TECTONIC-RAW-END-ADMISSION-259.md). **Reproducir diagnóstico; intervención bloqueada.** Dos renders íntegros recién hechos difieren en 585.574 de 604.800 frames. La pareja tonal 7–9 y la de charles también discrepan. El resultado PCM 223/230 congelado no se modifica. En las tres ventanas prematuras el contraste nulo local quedó por debajo de 0,0001 FS, pero eso no demuestra continuidad ni cumple la admisión bit a bit. No restar notas, no promover corrector. Priorizar cadena determinista o nuevo diseño con réplicas nulas antes de ampliar finales.


## Fase 16 · Recuperación neuronal y precisión avanzada

[Índice de fase 16](PHASE16-SCIENCE-TRANSFER-INDEX.md). Mantener `confidence:null` / `BLOCKED_FOR_SELECTION`. [261](LOCALIZED-HARMONIC-FLUX-261.md) es **QA negativo**: la puerta de flujo multirresolución no corrobora los nueve ataques del bajo y acepta modulación y ecos en controles. No integrar ni relajar su puerta. DUAL-BOUNDARY-232 queda congelado con el fallo 257 y Tectonic 259 no sustituye el PCM histórico.

- **260 · A, diagnóstico causal acotado:** [DETTATO-NEURAL-BRANCHES-260](DETTATO-NEURAL-BRANCHES-260.md). Las seis cabezas se mantienen bit a bit con los observadores en 8/8 brazos; sustituir el contexto de la mezcla por el del bajo aislado devuelve 6/7 picos de ataque, cambiar solo el stem directo devuelve 0/7. No implica recuperar notas en inferencia real ni identifica una capa individual. Usar como QA y priorizar localización dentro del camino contextual, no desplegar donantes.
