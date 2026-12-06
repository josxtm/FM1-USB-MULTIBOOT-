# Fase 16O · Patrones FM1 y contraste Dettato / Basic Pitch · Corte 306

**PASS para la comparación reproducible y la entrega privada de Tectonic.** La evaluación musical de First Light se limita a este render y a comandos verificados. No se modifica la transcripción, no se elige motor y no se cambia `confidence:null` ni `BLOCKED_FOR_SELECTION`.

**Resultado musical:** Dettato confirma tres pares exactos de 64 pasos en los insertos (dos graves y uno melódico; no implica tres motivos únicos). En mezcla, las dos parejas graves también coinciden íntegramente en altura y paso dentro de la banda; el origen instrumental no queda certificado. No hay positivos de referencia para acreditar patrones de 16 o 32 pasos en este banco y alineación. Basic Pitch no confirma ningún par exacto.

## Entrega privada

Tectonic conserva el patrón grave de 304/305: **140 BPM, 16 pasos a semicorcheas, 8 ataques por vuelta, dos vueltas verificadas**. El HTML offline 16O añade nombres de nota junto al número MIDI, con Do4 = MIDI 60, y comprueba que las 16 casillas y el JSON embebido se conservan. Se entregó como adjunto privado; no se publicó su contenido. Programación manual para [SKIFF 2.7.2](https://github.com/illuminus5/skiff/blob/v2.7.2/README.md) y [SLOOP 2.8.5](https://github.com/isod89/sloop-fm1/blob/v2.8.5/SLOOP.md), según [FM1-PRACTICE-TRANSFER/0](FM1-PRACTICE-COHORT-16C.md#contrato-offline-propuesto-fm1-practice-transfer0). Duración, velocidad, instrumento y preset originales se mantienen desconocidos. No es un MIDI ni un importador; no se probó en hardware. La [receta de recuperación](phase16o/README.md) usa exclusivamente el HTML privado de 305 que ya se había entregado.

## Protocolo

- [Realización 292](LOOPCRAFT-FIRST-LIGHT-292-293.md): se recompiló el CLI exacto de LoopCraft y se verificaron los SHA de WAV, PCM y MIDI; tres brazos: mezcla nativa, inserto Bass en solo (MIDI 28–47) e inserto Lead en solo (48–84). Los insertos se entregan explícitamente al programa, con sus efectos: no se extraen de la mezcla ni se presuponen sumandos de ella.
- Dettato 2.0.1 ejecutó `transcribe(wav)` stock en CPU con sus cuatro pesos fijados. GROUPED tonal alimentó el extractor; la ruta kit se conservó aparte y se contó, sin convertir etiquetas del detector en atribución confirmada. Basic Pitch se repitió con el controlador ONNX de [305](PHASE16M-FINAL-305.md). Sin nuevos modelos, edición de eventos ni cambios de ganancia. Las salidas completas se sellaron antes de leer el MIDI para comparar.
- Las dos salidas se proyectaron al mismo reloj **inferido de la mezcla por el protocolo 305** (PCM y ataques Basic Pitch), bajo 4/4, origen en muestra 0, BPM entero 100–160 y cuadrícula 1/16. Comparar así aísla las emisiones del efecto del reloj; no es una medición de tempo libre ni un análisis Dettato autónomo. Su reloj independiente se informa por separado. Mismas guardas de soporte físico, banda y margen de 0,35 pasos del extractor de 305. Se registran kit, fuera de soporte, fuera de rejilla y duplicados según el protocolo; no se reparan ni se borran de las capturas.
- Cada ataque requiere altura exacta e inicio a ±50 ms en emparejamiento uno a uno. Nota completa añade final dentro de máx(50 ms, 20 % de la duración de comando); no estima el final audible. Pasos y repeticiones son métricas distintas: el patrón exacto exige igualdad de las dos ocurrencias completas con la referencia, sin ambigüedad. Parejas alineadas de 16, 32 o 64 pasos. En mezcla la verdad es parcial respecto de los objetivos Bass y Lead: se mide cobertura de comandos y se registran propuestas, **no** precisión global, falsos positivos globales ni identidad de fuente.

Reloj compartido con Basic Pitch: **126 BPM, admitido (margen 0.5294, ajuste de los ataques 0.7078)**. Con emisiones Dettato en el mismo PCM, por separado: **126 BPM, admitido (margen 0.6597, ajuste de los ataques 0.9366)**.

## Comparación final

### Inserciones proporcionadas en solo

| Inserto | Motor | Ataques correctos | Notas completas de comando | Pasos correctos · omitidos / sin pareja · fuera de rejilla |
|---|---|---:|---:|---:|
| grave | BP | 45/72 · 34 sin pareja | 11/72 · 68 sin pareja | 38/72 · 34 / 23 · 18 |
| grave | DET | 72/72 · 0 sin pareja | 72/72 · 0 sin pareja | 72/72 · 0 / 0 · 0 |
| melodico | BP | 32/32 · 18 sin pareja | 2/32 · 48 sin pareja | 32/32 · 0 / 18 · 0 |
| melodico | DET | 32/32 · 0 sin pareja | 32/32 · 0 sin pareja | 32/32 · 0 / 0 · 0 |

Una emisión sin pareja de comando no se identifica automáticamente como falso sonido, eco o evento espurio.

| Inserto | Motor | Longitud | Exactos / repeticiones de referencia | Parciales | Ambiguos | Propuestas no corroboradas |
|---|---|---:|---:|---:|---:|---:|
| grave | BP | 16 | 0 / 0 | 0 | 12 | 0 |
| grave | BP | 32 | 0 / 0 | 0 | 6 | 0 |
| grave | BP | 64 | 0 / 2 | 0 | 3 | 0 |
| grave | DET | 16 | 0 / 0 | 0 | 0 | 0 |
| grave | DET | 32 | 0 / 0 | 0 | 0 | 0 |
| grave | DET | 64 | 2 / 2 | 0 | 0 | 0 |
| melodico | BP | 16 | 0 / 0 | 0 | 0 | 0 |
| melodico | BP | 32 | 0 / 0 | 0 | 0 | 0 |
| melodico | BP | 64 | 0 / 1 | 1 | 0 | 0 |
| melodico | DET | 16 | 0 / 0 | 0 | 0 | 0 |
| melodico | DET | 32 | 0 / 0 | 0 | 0 | 0 |
| melodico | DET | 64 | 1 / 1 | 0 | 0 | 0 |

**Patrones exactos de First Light en los brazos aislados: 3.** El recuento corresponde a comparaciones entre vueltas, no a presets originales ni a patrones extraídos de la mezcla.

### Mezcla nativa: cobertura, sin atribución a una pista

| Objetivo de referencia | Motor | Ataques cubiertos | Completas de comando cubiertas | Pasos cubiertos | Emisiones tonales en banda admitidas |
|---|---|---:|---:|---:|---:|
| grave | BP | 35/72 | 11/72 | 33/72 | 77 |
| grave | DET | 72/72 | 72/72 | 72/72 | 72 |
| melodico | BP | 26/32 | 8/32 | 26/32 | 308 |
| melodico | DET | 32/32 | 21/32 | 32/32 | 273 |

Propuestas en la mezcla (repetidas, parciales y ambiguas, sin certificación instrumental ni de patrón original):

| Motor y banda | 16 pasos (R/P/A) | 32 pasos (R/P/A) | 64 pasos (R/P/A) | Igualdad de ambas vueltas con el objetivo parcial (16/32/64) |
|---|---:|---:|---:|---:|
| BP grave | 0/0/12 | 0/0/6 | 0/0/3 | 0/0/0 |
| DET grave | 0/0/0 | 0/0/0 | 2/0/0 | 0/0/2 |
| BP melodico | 0/0/3 | 0/0/2 | 0/1/1 | 0/0/0 |
| DET melodico | 0/0/6 | 0/0/4 | 0/0/2 | 0/0/0 |

### Censo y recursos

| Entrada | Motor | Ruta tonal / kit | Fuera de soporte (ruta tonal) | Tiempo (s) | RSS máx. (MiB) |
|---|---|---:|---:|---:|---:|
| mix | BP | 385 / n/a | 0 | 2.05 | 215.5 |
| mix | DET | 345 / 477 | 0 | 163.96 | 1717.9 |
| grave | BP | 79 / n/a | 0 | 1.80 | 207.8 |
| grave | DET | 72 / 0 | 0 | 161.89 | 1722.0 |
| melodico | BP | 50 / n/a | 0 | 1.56 | 215.5 |
| melodico | DET | 32 / 0 | 0 | 158.79 | 1722.4 |

Linux x86-64, un proceso por brazo, incluye carga e inferencia; no es una medición en Raspberry Pi ni comparativa de calidad global.

## QA y transferencia

- 6 pruebas de 306 y 5 pruebas de regresión de 305. Los tres archivos de emisiones Basic Pitch fueron idénticos a los de 305 y se reprodujeron sus métricas de los dos insertos. Segundo sellado idéntico sobre las mismas emisiones; no se repitió la inferencia Dettato como prueba de determinismo.
- [Código y receta](phase16o/) y [manifiesto agregado](FIRST-LIGHT-DETTATO-PATTERN-EVIDENCE-306.json), SHA-256 `b92b387f58ba0310d2e6d26e47f8b6b5bf714b0d31ac72644ef26268606d1d3d`. Revisiones, dependencias, licencias y hashes fijados. No se publicaron WAV, MIDI, pesos, ni eventos o casillas individuales.
- Solo se transfiere el ejemplo Tectonic previamente verificado para práctica manual. First Light es evidencia de comparación en este banco, no valida un motor ni autoriza exportación automática. Rollback: dejar de usar el evaluador y volver a 305; no se cambió código productivo, PRACTICE, rama Codex, maestro privado ni PR #119.
- Fase cerrada tras un corte. No se abre otra investigación.
