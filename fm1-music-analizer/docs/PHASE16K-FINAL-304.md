# Fase 16K · Extracción y validación de patrones · Corte 304

**Encargo cerrado en un corte y con un extractor.** Tectonic aporta un patrón de un compás en registro grave, confirmado en dos ocurrencias: 8 ataques por compás, sin pasos omitidos o añadidos en esas dos ocurrencias. La propuesta de cuatro compases en Neon Skyline **no** reproduce la secuencia completa: repite los mismos huecos. PASS diagnóstico en el ámbito evaluado, no validación para publicación automática de patrones. `confidence:null` / `BLOCKED_FOR_SELECTION`.

## Alcance e insumos

- [Neon Skyline](NEON-SKYLINE-RENDER-REPRODUCTION.md): WAV congelado de 16 compases, observado GROUPED de [110](CODEX-STAGE-PARITY-110.md), con 115 intervalos tonales físicamente válidos. La mezcla original se utiliza como entrada PCM.
- [Tectonic](TECTONIC-COMMON-230.md): ocho compases del recorte exacto de la realización histórica; se reejecutó únicamente Dettato 2.0.1 stock, con pesos locales, CPU y sin usar referencias. De 170 filas GROUPED tonales, 168 pasan soporte físico. Al reaplicar **solo como control posterior** las guardas antiguas, las 160 ternas puntuables son idénticas a las archivadas. Para patrones se usó la captura stock **anterior** a esas guardas, no el archivo ya filtrado por referencia. Las referencias de Tectonic cubren tres pistas tonales, no todo el espectro ni la percusión de la mezcla.
- [First Light](LOOPCRAFT-FIRST-LIGHT-292-293.md): consultado, **no evaluado**. Tiene reloj y comandos verificables a 126 BPM, pero la comparación stock archivada es de otro motor y solo con una ventana parcial y verdad de bajo; su WAV PCM16 no entra en el contrato FLOAT fijado de este prototipo. No se convierte ni se usa su resultado parcial como si fuese comparable.
- No se buscaron bancos, se cambiaron emisiones ni se usaron stems. No se abrió ninguna fase anterior. Patrones en registro grave, no reconocimiento automático de bajo como instrumento, no arpegiador, no patrones de batería.

## Regla fijada antes de abrir las referencias

1. Leer WAV FLOAT estéreo sin recorte y vincularlo por SHA-256 a la salida tonal GROUPED stock. Nunca se cambia ni se selecciona una etapa del transcriptor. Conservar solo intervalos físicos al entrar en este banco de prueba. El patrón solo usa sus ataques.
2. Hipótesis explícita: 4/4, pulso constante, primer tiempo en la muestra 0, cortes ya alineados. No se estimó compás, origen o swing. Buscar BPM enteros 100–160 (sin cargar tempo del proyecto). Calcular (A), media del coseno en la cuadrícula de semicorcheas para los ataques stock, y (F), media de las magnitudes normalizadas del flujo positivo de energía diferencial PCM a negra, corchea y semicorchea. Ventana de 10 ms y recorte al percentil 95 del flujo. Elegir por (0,70A+0,30F), con mínimos (A≥0,55), (F≥0,025), margen ≥0,025 frente al segundo candidato. Sin señal útil se abstiene. No es un estimador de tempo libre ni un detector de downbeat.
3. En compases completos, proyectar únicamente MIDI 28–47 (registro grave, no etiqueta de instrumento) a la semicorchea más próxima, con tolerancia de 0,35 pasos. No añadir ataques ni transponer; invalidar el bloque ante un ataque fuera de cuadrícula o dos ataques de igual altura en la misma casilla. Ignorar cola incompleta e informar. Para (L=1,2,4), examinar bloques adyacentes de (L) compases desde el origen, no ventanas escogidas con referencia. Solo proponer si ambos tienen la misma secuencia exacta de pares (paso, altura) y al menos dos eventos por bloque.
4. Sellar todas las salidas antes de puntuar. Con referencias de comando congeladas, comprobar BPM y evaluar conteos exactos de pares (paso, altura); un paso incorrecto sigue contando omitido y añadido. Entre los errores, identificar sustituciones recíprocas únicas de altura a igual paso y desplazamientos recíprocos únicos de un paso a igual altura; no se fuerza atribución. Por longitud, una repetición correcta exige el mismo inicio de bloque, ambas ocurrencias y **todos** los pasos correctos. La métrica de pasos no es la de notas stock: no evalúa duración, Note Off o microtiming subpaso. Tampoco se prueba repetición de la onda o del preset.

[Extractor, evaluador, captura y 10 pruebas](phase16k/), Python 3.12.16, NumPy 2.3.5 y SciPy 1.17.0 para el extractor. Los controles incluyen PCM silencioso, pulso sintético admitido, pulso de clics demasiado disperso rechazado, colisiones y un caso donde la misma omisión en dos vueltas produce una repetición aparente. El rechazo de clics dispersos es un límite del percentil fijado, no se ajustó. No se ejecutó en Raspberry ni se probó ningún firmware físico.


## Evaluación comparativa final

| Banco | BPM estimado / referencia | Compases cubiertos | Pasos exactos / referencia | Omitidos | Añadidos | Sustituciones de altura / desplazamientos rítmicos atribuibles |
|---|---:|---:|---:|---:|---:|---:|
| Neon Skyline | 124 / 124 | 16/16 | 60/66 (90,91 %) | 6 | 0 | 0 / 0 |
| Tectonic | 140 / 140 | 8/8 | 62/73 (84,93 %) | 11 | 0 | 0 / 0 |

Cobertura de pasos en la banda MIDI 28–47; dos audios de desarrollo, no un banco ciego. No hubo pasos fuera de rejilla ni compases invalidados por colisión en estos dos archivos. Cero desplazamientos **atribuibles** es un resultado de la regla discreta, no una prueba de ausencia de desvío de microtiming antes de cuantizar. Estos resultados no sustituyen las métricas de precisión de notas del [corte 303](PHASE16I-FINAL-303.md).

| Banco y longitud | Repeticiones en referencia | Propuestas | Exactas | Propuestas no exactas |
|---|---:|---:|---:|---:|
| Neon · 1 / 2 compases | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| Neon · 4 compases | 2 | 1 | 0 | 1 |
| Tectonic · 1 compás | 1 | 1 | 1 | 0 |
| Tectonic · 2 / 4 compases | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |

- **Tectonic:** compases 5 y 6 del recorte, contados desde 1. Los 16 ataques coinciden en altura y paso; ocho por vuelta y como máximo una nota por paso. En evaluación los 16 pertenecen a la pista de referencia 8. La atribución de pista procede únicamente del contraste posterior, no de la inferencia.
- **Neon:** la pareja propuesta a cuatro compases sí cae sobre una repetición de referencia, pero en sus dos apariciones hay 38/44 pasos correctos, seis omitidos y cero añadidos. La secuencia incompleta se repite a sí misma. La repetición de emisiones no es confirmación musical independiente; se bloquea, no se completa con notas adivinadas.

## Destino FM-1 y reproducción

**Transferencia manual local candidata:** rejilla de 16 casillas a 1/16, 140 BPM, ocho ataques graves, una nota por casilla como máximo. Es representable en un secuenciador documentado de 64 pasos como [Skiff 2.7.2 o SLOOP 2.8.5](FM1-PRACTICE-COHORT-16C.md), sujeto a revisión de versión. En [FM1-PRACTICE-TRANSFER/0](FM1-PRACTICE-COHORT-16C.md#contrato-offline-propuesto-fm1-practice-transfer0), conservar los tiempos/IDs derivados de la emisión unidos al WAV, rejilla y desviación en la adaptación, separar datos de comando y estimados, dejar duración de comando, velocidad, instrumento y preset como desconocidos. Si se programa una duración práctica, etiquetarla como decisión pedagógica, no como duración recuperada. La copia local autorizada se puede revisar para introducir manualmente los pasos; no se generó MIDI, SysEx, importador ni paquete para dispositivo. La figura de cuatro compases de Neon no es candidata como patrón fiel. Ninguna transferencia automática ni atribución de arpegio.

Con los WAV congelados y salidas stock autorizadas:
```sh
OPENBLAS_NUM_THREADS=1 python patterns.py ENTRADA.wav GROUPED.json > extraccion.privada.json
sha256sum extraccion.privada.json
python evaluate.py tectonic extraccion.privada.json REFERENCIAS.json
OPENBLAS_NUM_THREADS=1 python -m unittest -v
```
Usar `neon` para ese banco. El script de captura de Tectonic lee el WAV comprobando el hash y genera el JSON stock esperado; su preparación toma Dettato/Torch y pesos fijados localmente, no descarga en inferencia. Las dos ejecuciones del **extractor** (no del motor completo) produjeron archivos idénticos por banco. [Evidencia agregada y hashes](PATTERN-EXTRACTION-EVIDENCE-304.json), SHA-256 `d58ee80e129fc3eb109f49da2320450112315d5188544c8e7f1b401f6b0e7820`. La figura musical, el PCM, las emisiones por nota y las referencias se conservan localmente, no se redistribuyen. Licencias y procedencia constan en las recetas de cada banco. Reversión: omitir el extractor, que no modifica entradas ni salidas stock. No se modificaron Codex, la PR #119, PRACTICE ni el maestro privado. No se inició otra fase.
