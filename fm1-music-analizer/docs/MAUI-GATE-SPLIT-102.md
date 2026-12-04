# MAUI-GATE-SPLIT-102 | Una división falsa frente a un reataque real

**Alcance:** comparación causal en una voz ZynAddSubFx, sin corrector. No es un banco independiente del corte 101 ni una certificación de reataques del producto. `confidence:null` y `BLOCKED_FOR_SELECTION`.

## Hipótesis y protocolo

En [Mauiwowi 101](MAUI-KICK-PLACEMENT-101.md), desplazar el bombo generó un segundo evento tonal en RAW dentro de un único comando del bajo. ¿Cómo responden los motores a un reataque real en prácticamente la misma posición? ¿Basta la forma local de los armónicos para separar ambas condiciones?

Fuente: Alf42red, [Mauiwowi de LMMS 1.2.2](https://github.com/LMMS/lmms/blob/v1.2.2/data/projects/demos/Alf42red-Mauiwowi.mmpz), CC BY-SA según el paquete, versión no indicada. Se reutilizan las muestras y referencias congeladas de A, AK y AS sin reoptimizar. B cambia una única compuerta del bajo (8 ticks) por dos contiguas de 5 y 3 ticks, mantenidos altura, velocidad, preset y fin del segundo comando. El reataque cae +61,27 ms respecto al primer comando y a ~2,8 ms del falso evento RAW observado en AS. BK añade el bombo alineado y BS el mismo bombo desplazado 2.867 muestras (+65,01 ms). C y CS dividen los 13 comandos: primer tramo = máximo de 5 ticks y la mitad entera inferior; el segundo completa la longitud original. C sin bombo y CS con el bombo desplazado. Son intervenciones de laboratorio sobre un proyecto real, no anotaciones de la mezcla original.

Preparación desde las dos pistas congeladas de [Mauiwowi 101](MAUI-KICK-PLACEMENT-101.md), sin cambios de ganancia. Aplicar las compuertas antes del render con el mismo LMMS, frecuencia 44,1 kHz y 246.701 cuadros estéreo float32. Comparar únicamente PCM (no cabecera PEAK); dos renders de cada derivación resultaron idénticos. En B, exactamente 2.303 cuadros difieren de A. La primera diferencia aparece en el cuadro 76.289 y el cambio en los 50 ms a partir del segundo comando tiene norma relativa 0,887 en el bajo aislado. En C, las 13 ventanas difieren de A (normas relativas 0,736–1,502). Eso demuestra que el comando sí altera la señal de esta voz, no que la primera diferencia sea un ataque audible, ni que pueda recuperarse un Note Off exacto.

Referencias de comando congeladas antes de inferir: 14 en B/BK/BS (una segunda identidad nueva), 26 en C/CS (13 nuevas). Emparejamiento uno a uno por tono exacto, ±50 ms al inicio, fin de comando dentro de máx(50 ms, 20 % de la duración), con cardinalidad contrastada por mir_eval. Se preserva la separación entre final de comando y audible. Dettato 2.0.1 CPU, Basic Pitch 0.4.0/ONNX Runtime 1.20.1 y v2.77 stock; misma frecuencia de entrada y archivos para comparar, sin referencias como entrada de inferencia. Las etapas Dettato no son motores independientes.

## Evidencia acústica y abstención

Como diagnóstico en tiempos de comando conocidos, proyectar ventanas Hann de 22 ms a ambos lados sobre armónicos 1–8 y medir cambio de norma, RMS y coseno de forma. No se usó ese tiempo para corregir eventos ni para sugerir un umbral. El cambio armónico en el objetivo difiere sin bombo (A +3,47 dB, B −4,79 dB), pero casi coincide al desplazarlo (AS −2,29 dB, BS −2,45 dB). El coseno aislado del evento y la norma RMS tampoco tienen separación global en las 13 parejas C/CS: las distribuciones de compuerta única y dividida se solapan para las tres medidas, incluso en seco. Se descarta usar cualquiera de estas medidas por sí sola como regla de división. El contraste usa posición conocida por diseño y no se extrapola a ecos ni a efectos desconocidos.

## Resultado causal en la posición original

Dettato no incluyó el reataque verdadero en RAW en ninguna de las tres condiciones B, BK o BS. El primer evento dio un final a 1,7325–1,7334 s en RAW, cercano al comando de corte/reinicio a ~1,7279 s. No hubo segundo candidato tonal de esa altura en la zona. La ausencia no se debe a descartar ese candidato en REPAIR o GROUPED. En cambio, sí había una segunda predicción falsa a 1,7307 s en AS, cuando el bajo no reatacó. Mantener el falso evento sólo por proximidad temporal daría una conclusión opuesta a la intervención. Basic Pitch y v2.77 tampoco recuperaron el segundo ataque objetivo en B, BK ni BS. El reparador conservó en las tres condiciones las 13 identidades válidas previas y eliminó un FP no relacionado en B.

| Condición | Dettato RAW: ataque / completa | Dettato GROUPED: ataque / completa | Basic Pitch: ataque / completa | v2.77: ataque / completa |
|---|---|---|---|---|
| B | 13/1/1 · 13/1/1 | 13/0/1 · 13/0/1 | 10/7/4 · 4/13/10 | 1/8/13 · 1/8/13 |
| BK | 13/0/1 · 13/0/1 | 13/0/1 · 13/0/1 | 9/6/5 · 4/11/10 | 2/6/12 · 1/7/13 |
| BS | 13/0/1 · 13/0/1 | 13/0/1 · 13/0/1 | 4/10/10 · 3/11/11 | 1/5/13 · 1/5/13 |
| C | 14/0/12 · 14/0/12 | 14/0/12 · 14/0/12 | 7/2/19 · 1/8/25 | 3/23/23 · 3/23/23 |
| CS | 13/0/13 · 12/1/14 | 12/0/14 · 12/0/14 | 5/4/21 · 1/8/25 | 3/9/23 · 3/9/23 |

Valores TP/FP/FN. En C, Dettato detectó sólo 1/13 segundos ataques y lo conservó hasta GROUPED. En CS, RAW detectó un segundo ataque verdadero pero en otra posición; REPAIR lo descartó con puntuación 0,239 (<0,4). El evento RAW era de 20 ms, con inicio unos 12 ms después del segundo comando. Luego REPAIR desplazó +20 ms el inicio de un **evento ya existente en otra pareja**, sin crear otro evento. En la métrica de nota completa, ese desplazamiento permite emparejarlo con el segundo comando, aunque el emparejamiento sólo por altura e inicio lo sigue asignando al primero.

Esta reasignación hace que el **12/1/14 → 12/0/14** de nota completa en CS oculte una pérdida: una identidad ganada por reasignación y una identidad original perdida por eliminación. Si evaluamos el fin sobre los pares ya fijados por altura e inicio (métrica diagnóstica adicional, no reemplaza la métrica congelada), los TP de nota completa en CS van de 12 a 11, y los segundos comandos completos de 1 a 0. No existe segundo ataque emitido demostrado por la aparente ganancia de identidad. Basic Pitch y v2.77 no emparejaron ningún segundo ataque en C o CS con estas tolerancias. No se propone bajar globalmente duración ni puntuación; un caso donde preservar el evento ayudaría no invalida el control positivo de REPAIR en el bajo aislado.

## Reproducción y transferencia

Seguir AppImage, revisión, código, pesos, licencias y comandos de render del [corte 101](MAUI-KICK-PLACEMENT-101.md). Congelar las derivaciones de compuerta del protocolo; verificar dos renders antes de inferir y mezclar K/KS a ganancia unitaria. Plan SHA-256 `a2d60a0ad2f842533b598195abac17a21a71b4189576ab0c14c4e21440fa192b`, manifiesto PCM privado `5486975e42ea2307201b2ccb1614401cb144547af29cdafb1aa8bbdcb871874e`, informe privado `fd4ef1a95407451e1659d7874643e94c7165d436306e0e1eed2c37cfa362120a`. Los [resultados agregados y hashes PCM](MAUI-GATE-SPLIT-102.json) no contienen material musical, matrices, pesos ni código del maestro. En el lote concurrente: Dettato 46,09–56,15 s y ~1.518 MiB RSS, Basic Pitch 0,30–0,52 s y hasta 210 MiB, v2.77 5,24–8,31 s y hasta 499 MiB; no se interpreta como latencia de producto.

**PASS diagnóstico de causalidad y de procedencia**, **FAIL un umbral monotónico de una sola de las medidas exploradas**, **BLOCKED cualquier corrector**. Transferir el control emparejado y las dos métricas de identidad, no una política de unión, división ni sustitución de etapas. Antes de proponer una mejora comprobar eventos de dos voces y controles de modulación, eco y bombo sobre una reserva de otra cadena.
