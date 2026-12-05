# Fase 16C · Recuperación operativa y aprendizaje especializado

**Auditoría 031 · 5 de diciembre de 2026 UTC.** Rama documental, no correctores en producción. Objetivo de ≥95 % en precisión y sensibilidad no demostrado. `confidence:null` / `BLOCKED_FOR_SELECTION`. La PR #119 y el maestro privado se conservan.

| Resultado | Clase | Decisión |
|---|---|---|
| [264: operadores de contexto](CONTEXT-OPERATOR-SPLIT-264.md) y [266: carriles vecinos](PITCHMIX-LOCALITY-266.md) | Diagnóstico | D opera antes de P; la interacción coherente reproduce el contraste inverso. Trasplantar P puede devolver picos y elevar el total global de 14 a 43. Sin donante en producción, no se retiran capas ni se cambian pesos. 2.982 MiB RSS del 264: laboratorio. |
| [265: auditoría de contexto](CONTEXTUAL-CANDIDATE-AUDIT-265.md) | Rechazado como selector | El tope cronológico no expuso ningún positivo corroborado; no estimar sensibilidad. El control de PCM idéntico no permite atribuir eventos. No rehacer seleccionando las cinco identidades conocidas. |
| [267: ajuste de octava](OCTAVE-COMPETING-FIT-267.md) | Rechazado | Ninguna recuperación en Tectonic; eco largo e intermodulación pasaron. No repetir con umbrales distintos. |
| [268: referencia seca](DRY-GATE-RESERVE-PREFLIGHT-268.md) | Validado técnicamente | Veintiséis relojes causales, dos productores, un motor de síntesis: comando separado del soporte. Útil para QA, no es una mezcla de reserva certificada. |
| [269–270: FM1-CANDIDATE-LEARNER](FM1-CANDIDATE-LEARNER-DATA-CONTRACT.md) | Experimental; rechazado como selector | Piloto con 832 candidatos sintéticos, split por cadena y 16 pares PCM idénticos. Control en PCM Tectonic y salidas stock: 27 propuestas auditadas, nueve completas en el techo de exposición, cero propuestas de los aprendices; la regla local aumenta FP. Conservar matrices y negativos, no reajustar. |
| [Cohorte provisional y contrato offline](FM1-PRACTICE-COHORT-16C.md) | Transferencia documental | Quince variantes funcionales, no cohorte canónica ni ranking, sin integración ni pruebas físicas. |

**Codex, revisión exacta de solo lectura:** [PR #119](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/119) draft en `85b0745`; [CI 47556409991](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47556409991/job/145787542598) 119 aprobadas +1 omitida; [avance desde 0ab0171](https://github.com/josxtm/FM1-USB-MULTIBOOT-/compare/0ab0171...85b0745) solo documentación e incluye ciencia hasta 268. No apareció RC1 en releases/artefactos inspeccionados. Último paquete verificado [v0.3.0 experimental](RPI4-V030-INDEPENDENT-QA-16B.md), sin wheelhouse/pesos, SHA interior exacto y 132 entradas. ARM64 genérico no equivale a Pi física. Basic Pitch offline parcial; Dettato ARM64 con preparación online. No duplicar reconstrucciones.

**Siguiente barrera:** construir etiquetas alineadas con **candidatos realmente emitidos**, con negativos exhaustivos por productor/cadena y alias preservados, o validar un mecanismo nuevo de duración sobre ambos relojes. No se usará la referencia acústica como entrada del decisor, ni se anunciará una mejora tras una mera abstención.


### 271–272 · Ensayos de duración y subgrave seco

[Dos relojes 271](DUAL-CLOCK-STOCK-271.md): Stanley BP obtiene 5 notas completas de comando y 0 de soporte; Dettato pierde sus 16 ataques RAW al llegar a GROUPED y emite 20 eventos de percusión sin fuente de percusión. Xcalibur exhibe finales tardíos en ambos relojes. [pYIN 272](PYIN-SUB-VOICE-272.md): 19/20 ataques correctos (1 FP), **16/20 notas completas de soporte**, frente a 0 de ambos motores en el mismo PCM. No conserva todas las identidades de comando o RAW y no separa fuentes en mezcla; solo método de diagnóstico acotado, no activar. Próximo paso: reserva de otra cadena y atribución temporal preparada antes de comparar, sin reajustar este alcance.


### Cierre de esta tanda · Reserva IDMT y RC1 publicada

[273](PYIN-IDMT-TRANSFER-273.md): pYIN fijo aporta 14 identidades completas exclusivas en cuatro líneas de bajo eléctrico, pero pierde 39 de BP y baja F1 de nota completa de 24,80 % a 23,93 %. No extender el resultado seco de 272 ni unir detectores. [Auditoría RC1](RPI4-V040RC1-INDEPENDENT-QA-16C.md): ya publicada; reconstrucción exacta de 350.059 bytes/139 entradas más manifiesto. En local 1/3 suites completas pasa sin cambios; dos repeticiones fallan solo por ESRCH en la prueba de salida del trabajador, reproducible en 4/10 aisladas y acotada al observador de prueba. Variante local del observador 10/10 y suite 122+1 omitida, sin modificar artefacto ni Codex. Dual offline ARM64 genérico con preparación online y ruta Basic Pitch ONNX parcial; Pi física pendiente.


### 274 · Predicción de timbre FM por índice temporal

[FM-DYNAMIC-SURROGATE-274](FM-DYNAMIC-SURROGATE-274.md), diagnóstico **FAIL para producción**. Predicción de 16 armónicos en altura/velocidades retenidas sin ancla PCM objetivo. MSFA: 0,020700 estacionario → 0,002439 dinámico en mediana, pero dos voces empeoran frente al comparador temporal en casos individuales (>0,010) y el filtro admite indebidamente el negativo de dos pares con eco. No usar el ajuste como identificación de preset, selector o sustituto FMP2/FVS1. Sin cambios de pesos, vectores, firmware o motor.


### 275–276 · Final acústico y dependencia de candidatos emitidos

[275](PROFILED-RELEASE-CENSOR-275.md): cero correcciones válidas en 12 releases compactos y cero cambios en ocho candidatos de los dos bancos secos; dos cambios espurios ante eco. FAIL, no retocar la misma guarda. Los dos bancos 268 se regeneraron por SHA de PCM y referencias. [276](PROPOSAL-CAUSAL-READBACK-276.md): 26 inferencias de supresión individual. En Stanley seis ataques correctos dependen del comando propio, pero cuatro también cambian al retirar otro. La causalidad del detector no es etiqueta de instrumento: usar como QA, nunca contrafactuales como entradas ni pseudoetiquetas. No se activa selección automática.

### Corte 277 · QA de identidades bajo emparejamientos máximos

[MATCH-IDENTITY-ROBUSTNESS-277](MATCH-IDENTITY-ROBUSTNESS-277.md): separar cardinalidad, cobertura segura y ambigua, y pareja única. 689 grafos exhaustivos y cuatro vectores temporales; se conservan los TP/FP/FN en archivos de Tectonic y Stanley. Una referencia de ataque de v2.77 en Tectonic admite dos emisiones. Para Codex: incorporar solo como QA opcional de conservación, sin alterar el evaluador stock ni etiquetar automáticamente. Los posibles cambios de identidad no son pérdidas confirmadas; no se activa selección automática.

### Fase 16D · Candidatos emitidos y evidencia especializada

[Índice 16D](PHASE16D-SCIENCE-TRANSFER-INDEX.md) y [contrato de datos](FM1-EMITTED-CANDIDATE-DATA-CONTRACT.md). [Corte 278](EMITTED-CANDIDATE-CENSUS-278.md): 146 filas de Basic Pitch y Dettato por etapa en cuatro realizaciones derivadas reproducibles. Dos referencias nuevas de altura y soporte en LB302; no hay reserva independiente ni negativos reales inequívocos suficientes: entrenamiento **BLOCKED**. Los desconocidos no son falsos positivos confirmados. [Corte 279](PYIN-EMITTED-PITCH-WITNESS-279.md): la periodicidad confirma 7/8 parejas de ataque admitidas, pero también emisiones sin verdad fuerte. Pasan un armónico espurio y los cuatro ecos indistinguibles de reproducciones deliberadas; no distingue un evento nuevo. No usar como selector ni sustituir motores. `confidence:null` / `BLOCKED_FOR_SELECTION`.
