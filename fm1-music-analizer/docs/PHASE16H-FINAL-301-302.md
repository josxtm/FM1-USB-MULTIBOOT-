# Fase 16H · Motor complementario de ataques (301–302)

**Encargo cerrado. Resultado: FAIL para complementariedad en los bancos evaluados.** Transkun no aportó un ataque correcto omitido por ambos motores: **0/8 en Neon Skyline y 0/1 en Tectonic**. No integrar ni sustituir los motores. `confidence:null` / `BLOCKED_FOR_SELECTION`. No se reabren 16D, 16F ni 16G.

## 301 · Admisión de un solo modelo

Se revisaron [External Intelligence v1.0](external-intelligence-v1.0.md), su transferencia y el [cierre 16G](PHASE16G-FINAL-299-300.md). En esas fuentes no se encontró una evaluación anterior de Transkun. No se repiten YourMT3+ en Tectonic, cambios de ventana/filtrado de Basic Pitch ni la división de RAW del corte 300.

[Transkun 2.0.1](https://pypi.org/project/transkun/2.0.1/), checkpoint del autor **2.0** incluido en el wheel. Su [método publicado](https://arxiv.org/abs/2404.09466v6) puntúa intervalos por altura con un transformer y decodifica secuencias de intervalos con un semi-CRF. La pregunta era si modelar dos eventos consecutivos de igual altura como intervalos distintos aportaba evidencia que los otros motores no daban. El modelo está diseñado para **piano**, no para electrónica; el ensayo no presupone transferencia. No se entrena ni se ajustan umbrales.

[Código del autor](https://github.com/Yujia-Yan/Transkun), MIT según el repositorio y el archivo de licencia del wheel oficial. Los pesos están publicados dentro de ese wheel; no se encontró un archivo de licencia separado para ellos. No se empaquetan ni redistribuyen. Se fija el wheel, no se presume identidad con el HEAD de GitHub. Carga de tensor `weights_only=True` con parámetros estrictamente compatibles. Tamaño de pesos **56.408.978 bytes** (53,80 MiB), **13.613.711 parámetros**. [Admisión, fuentes, licencias, dependencias y hashes](TRANSKUN-ADMISSION-EVIDENCE-301.json), SHA-256 `c510541c5ef96f0e442822f5775857782be03b1e9853d1a5329e79809f1839ae`.

## 302 · Inferencia y comparación

Se usaron los WAV completos exactos de [Neon Skyline](NEON-SKYLINE-RENDER-REPRODUCTION.md) y [Tectonic](TECTONIC-COMMON-230.md); los hashes de PCM, WAV y referencias constan en la evidencia. Se leyó el WAV FLOAT sin recorte ni realce de amplitud, manteniendo estéreo para el método oficial. SoXR HQ adapta Neon 48→44,1 kHz; Tectonic ya está a 44,1 kHz. Configuración de fábrica: ventanas de procesamiento 16 s, avance nominal 8 s, salto de marco 1.024 muestras. Se capturó la salida de nota antes de cuantizar a MIDI. Se distinguen eventos de control (1 en Neon, 5 en Tectonic); ningún evento de nota quedó fuera del WAV o se puso en cuarentena.

Se sellaron las emisiones **antes** de leer las referencias para puntuar. Comparación con Basic Pitch stock archivado de ambos bancos y Dettato RAW/GROUPED. Neon utiliza el registro de stock y observación previo verificado; Tectonic se ejecutó de nuevo con observador pasivo para obtener RAW completo, conservando el recuento GROUPED histórico. Evaluación de identidad: emparejamiento de cardinalidad máxima, misma altura, ±50 ms de ataque; para completa también máx(50 ms, 20 % del intervalo) en el final de **comando**. Guardas documentadas de Tectonic y ámbito tonal en ambos bancos, sin extrapolar a percusión ni a la mezcla completa no anotada. Separamos el kit de Dettato: 8 emisiones en Neon y 1 en Tectonic, excluidas de la métrica tonal, no eliminadas de la salida. Los resultados son desarrollo/regresión, no reserva independiente.

| Banco y motor | Ataques TP/FP/FN | Prec./sens./F1 | Completas TP/FP/FN | Prec./sens./F1 |
|---|---:|---|---:|---|
| Neon Skyline · Basic Pitch | 88/58/35 | 60,27 % / 71,54 % / 65,43 % | 30/116/93 | 20,55 % / 24,39 % / 22,30 % |
| Neon Skyline · Dettato RAW | 117/2/6 | 98,32 % / 95,12 % / 96,69 % | 111/8/12 | 93,28 % / 90,24 % / 91,74 % |
| Neon Skyline · Dettato GROUPED | 115/0/8 | 100,00 % / 93,50 % / 96,64 % | 104/11/19 | 90,43 % / 84,55 % / 87,39 % |
| Neon Skyline · Transkun | 108/17/15 | 86,40 % / 87,80 % / 87,10 % | 81/44/42 | 64,80 % / 65,85 % / 65,32 % |
| Tectonic · Basic Pitch | 143/20/31 | 87,73 % / 82,18 % / 84,87 % | 104/59/70 | 63,80 % / 59,77 % / 61,72 % |
| Tectonic · Dettato RAW | 157/50/17 | 75,85 % / 90,23 % / 82,41 % | 148/59/26 | 71,50 % / 85,06 % / 77,69 % |
| Tectonic · Dettato GROUPED | 144/16/30 | 90,00 % / 82,76 % / 86,23 % | 144/16/30 | 90,00 % / 82,76 % / 86,23 % |
| Tectonic · Transkun | 96/9/78 | 91,43 % / 55,17 % / 68,82 % | 43/62/131 | 40,95 % / 24,71 % / 30,82 % |

**Identidades complementarias:** no hay correcta exclusiva de Transkun frente a la pareja Basic Pitch/GROUPED en ataque ni completa, incluso considerando emparejamientos ambiguos. Las 8/1 omisiones compartidas de ataque y las 19/9 de nota completa permanecen en Neon/Tectonic. En un reemplazo hipotético de GROUPED se perderían **7/49 ataques** y **23/101 notas completas** previamente emparejadas con certeza, en ese orden. No se hizo ese reemplazo ni se modificó ninguna identidad en producción. La menor cantidad de falsos que logra Transkun en Tectonic frente a GROUPED (9 frente a 16 en ataques) viene con muchas más omisiones (78 frente a 30); no es un rescate de las omisiones compartidas.

| Transkun CPU x86-64 | Carga del modelo | Inferencia | Pico RSS |
|---|---:|---:|---:|
| Neon Skyline | 1,250 s | 34,569 s | 1.315.752 KiB |
| Tectonic | 1,371 s | 22,006 s | 1.339.852 KiB |

Contabilizado por proceso, dos hilos internos y uno externo, Torch 2.7.1+cpu. El ensayo Neon coincidió en parte con la repetición de baseline de Tectonic, por lo que la latencia no es una comparación de rendimiento aislado. Inferencia con pesos locales; conexiones y procesos hijos bloqueados por el auditor de Python. El entorno no permitió trazado de llamadas nativas y no se presume aislamiento OS ni instalación offline total. No se midió Raspberry Pi. [Código y 12 comprobaciones QA](phase16h/README.md). [Evidencia comparativa agregada](TRANSKUN-INTERVAL-COMPLEMENT-EVIDENCE-302.json), SHA-256 `dc10089887ec1860671014fbc365ae0270ba37a23050e267c5048f7433f9e3ba`.

## Decisión y transferencia

**No incorporar Transkun 2.0.1** como sustituto, complemento de ataques ni fuente de confianza en estos dos bancos. Conservar código de comparación, QA y resultados como referencia negativa de transferencia desde piano; no generalizar a otros audios ni probar umbrales adicionales sobre estos bancos. Se concluye tras el segundo corte, sin cambios a la rama Codex, la PR #119, el maestro, PRACTICE, firmware o hardware y sin iniciar otra investigación.
