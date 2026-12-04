# NAM-GAPLESS-REATTACK-103 | Reataques consecutivos y modulación sin nuevos comandos

**Alcance:** comparación causal con otra composición y otro preset. No es una nueva validación de la mezcla original, ni un corrector. `confidence:null` y `BLOCKED_FOR_SELECTION`.

## Hipótesis y protocolo

¿Las omisiones de reataques del control Mauiwowi 102 se reproducen con otra voz y ataques originales más espaciados? ¿Puede una modulación de amplitud generar segundos ataques en audio donde sólo hay una compuerta? Referencia legítima: Namitryus, [K-Project incluido en LMMS 1.2.2](https://github.com/LMMS/lmms/blob/v1.2.2/data/projects/demos/Namitryus-K-Project.mmpz), CC BY-NC según los créditos del paquete; versión de CC no indicada. Pista 15, «Lite Guitar», ZynAddSubFx (nombre de pista, no guitarra física), patrón de origen 11520, intervalo de 768 ticks a 138 BPM. Se conserva el preset, velocidad, volumen fijo 99,2 del proyecto y panorama, en una sesión sin automatización ni otras pistas. La pista no tiene FX activados en LMMS; se conservan los ajustes internos del instrumento.

- **R:** 32 comandos originales, con 28 reataques consecutivos de igual altura y 24 ticks por nota (~217,39 ms).
- **H:** cuatro compuertas sostenidas fusionando sólo cadenas contiguas de igual altura y velocidad. La cobertura de cada bloque no cambia.
- **A:** mismo H con una muesca de amplitud de coseno, mínimo 0,12, circunscrita a ±12 ms en las 28 marcas. Son estímulos negativos conocidos, no nuevos comandos MIDI.
- **E:** H más una copia a ganancia 0,38 con retardo de 9.587 muestras (~217,39 ms), sin realimentación. Sin nuevo comando; una copia retrasada sí puede producir un ataque audible.

48 ticks iniciales de silencio de la sesión, cola de margen de 0,55 s y 350.212 cuadros estéreo float32 a 44,1 kHz. Dos renders PCM idénticos por cada stem R/H y ganancia común 1 sin recortes. Las referencias de despacho (clave XML en Zyn con base 57/transposición 0) se congelaron antes de ejecutar. Examinar la periodicidad contra el periodo de la altura de despacho y sus subperiodos 1/2, 1/3 y 1/4: en R las 32 ventanas superaron cada alternativa por más de 0,08 de correlación; mediana 0,987, mínimo 0,709 para el periodo esperado. La componente dominante no suele ser la fundamental: no se corrigen octavas de salida en bloque. Esta prueba corrobora los tonos en la pista R; no certifica instrumento a partir de una mezcla desconocida.

## Evidencia acústica y límites

Las 28 ventanas de 50 ms a partir del reataque original cambiaron frente a H. Distancia relativa mínima 0,840 y mediana 1,139, usando R en el denominador. La diferencia no equivale por sí sola a un ataque audible aislado (puede incluir el estado previo del sintetizador). Como diagnóstico adicional, comparar la forma armónica en ventanas Hann de 50 ms a ambos lados, dejando 12 ms de margen a cada lado: armónicos 1–12, coseno sin usar amplitud absoluta. La mediana es 0,846 en R, 0,996 en H/A y 0,987 en E, pero se solapan los rangos de R (0,361–0,983) con H/A (0,967–1,000) y E (0,890–1,000). El margen excluye deliberadamente la muesca A; la sonda usa tiempos conocidos por diseño. No se propone umbral ni se usa en inferencia. Las condiciones H/A/E no son reservas independientes de R, sino controles pareados de un productor distinto de Mauiwowi.

## Comparación de motores

Dettato 2.0.1 CPU, Basic Pitch 0.4.0/ONNX Runtime 1.20.1 y v2.77 stock. Evaluación uno a uno por tono exacto, ±50 ms al ataque, final dentro de máx(50 ms, 20 % de duración) de la referencia de comando; cardinalidad contrastada con mir_eval 0.8.2. No es verificación del final audible. Se añade recuento en las 28 marcas con tono exacto e inicio ±50 ms; son positivos en R, pero coincidencias sin segundo comando en H, A y E. No son un sustituto de FP totales. No se proporcionó ningún tiempo, tono ni etiqueta al motor durante la inferencia.

En R, Dettato alcanzó 28/28 reataques en RAW y 27/28 después de REPAIR. No se repite el patrón de omisión masiva desde RAW de Mauiwowi 102. REPAIR retiró falsos positivos (31→14 en ataque sobre eventos válidos), pero también perdió dos identidades correctas de ataque. Un inicio válido de bloque fue eliminado con puntuación 0,390 (<0,4); era correcto también como nota completa. El último reataque conservó un inicio válido, pero la reparación prolongó el evento hasta 8,0145 s, ~73,2 ms más allá del WAV de 7,9413 s; se excluye el evento completo de la evaluación tonal y se registra su procedencia sin recortarlo. Ese RAW no era una nota completa correcta, por lo que la prolongación causa una pérdida de ataque válido en el conjunto exportable, no una segunda pérdida de nota completa. GROUPED no causó pérdidas adicionales. No se cambió la política de bordes.

En H, Dettato mantuvo cuatro eventos próximos a los cuatro inicios, todos una octava por encima de la altura de despacho. La comprobación de periodo sobre H en las mismas 32 ventanas dio mediana 0,998, mínimo 0,834 y ventaja >0,08 sobre cada subperiodo probado, apoyando la referencia de despacho aunque un armónico superior sea dominante. No se corrigió esa octava globalmente, ni se trató GM como identificación instrumental.

Basic Pitch acertó los 28 ataques internos en R, pero encontró eventos en 21 de esas mismas marcas al aplicar únicamente la muesca de amplitud a H y en 4 con el eco. El PCM explica que haya cambios o ataques audibles; esos resultados no autorizan reconstruir comandos nuevos. Los FP de la tabla son sobre las referencias de comando y también incluyen errores de otras alturas o tiempos, no sólo esas marcas.

Complementariedad medida por identidad, no por una unión: sobre R, Dettato GROUPED y Basic Pitch comparten 30 ataques correctos. Basic Pitch conserva los dos ataques legítimos que desaparecen entre Dettato RAW y la salida válida; v2.77 no añade otro. Para nota completa comparten 29 identidades, con una exclusiva de cada motor. La evidencia de modulación impide interpretar la sola presencia en Basic Pitch como autorización de recuperación.

| Condición | Dettato GROUPED, ataque / completa | Basic Pitch, ataque / completa | v2.77, ataque / completa |
|---|---|---|---|
| R, 32 comandos | 30/14/2 · 30/14/2 | 32/23/0 · 30/25/2 | 2/30/30 · 1/31/31 |
| H, 4 comandos | 0/4/4 · 0/4/4 | 4/8/0 · 2/10/2 | 1/18/3 · 0/19/4 |
| A, 4 comandos | 0/4/4 · 0/4/4 | 4/55/0 · 0/59/4 | 1/17/3 · 0/18/4 |
| E, 4 comandos | 0/4/4 · 0/4/4 | 4/16/0 · 0/20/4 | 1/22/3 · 1/22/3 |

Valores TP/FP/FN. Dettato no emitió ataques del tono esperado cerca de las 28 marcas en H/A/E; eso no equivale a acertar las cuatro notas, pues emitió las cuatro una octava por encima (también en A y E). v2.77 coincidió con 1 de esas marcas en E y con ninguna en H/A. En R, F1 completo agrupado Dettato 78,95 %, Basic Pitch 68,97 %; no extrapolar la cobertura de los 28 ataques a una precisión global.

## Reproducción y transferencia

Usar [LMMS 1.2.2](https://github.com/LMMS/lmms/releases/tag/v1.2.2), revisión `94363be152f526edba4e884264d891f1361cf54b` y AppImage SHA-256 `6cdc45a0699b8cd85295c49bcac03fcce6f3d8ffd7da23d646d0cb4258869b76`. Extraer MMPZ (cuatro bytes de longitud y zlib), reconstruir R/H con el procedimiento anterior y renderizar dos veces en bus directo con `QT_QPA_PLATFORM=offscreen SDL_AUDIODRIVER=dummy AppRun render TRACK.mmp -a -s 44100 -x 1 -o TRACK.wav`. Usar SHA del bloque PCM y no del encabezado RIFF/PEAK. Fuente SHA-256 `7e0f63d2f0200b278ac9c9808189ff97d3f8e7020bb0e4efdf07a9a9355b97ba`. Plan `32403625cdb44fe7c328a5d7a03002cd9202004aeced33be5a82115b59457f17`; manifiesto PCM `af0c33b3948c315cd396d6f1b46a85412a800f452b81cb5a5eba31966c4c6e60`; informe privado `781658fc834f7fbae71397de81e15f7d9e201392423965a326c9ea2f07417b32`. [Manifiesto agregado](NAM-GAPLESS-REATTACK-103.json) con PCM, métricas e identidad de código. Versiones y pesos ya fijados en [Mauiwowi 101](MAUI-KICK-PLACEMENT-101.md); motores externos de código Apache-2.0 y sin redistribución de pesos, música ni maestro. La prueba v2.77 no forma parte del registro privado de 89 regresiones. Mediciones en lote concurrente: Dettato 57,6–60,68 s y ~1545 MiB RSS, Basic Pitch 0,39–0,52 s y hasta 219 MiB, v2.77 9,67–10,71 s y hasta 391 MiB.

**PASS diagnóstico y banco; BLOCKED como corrección.** Mantener por separado: pérdida por puntuación, evento fuera del WAV, octava dominante y coincidencia con modulación/eco. No reducir globalmente el mínimo ni fusionar/dividir a partir de marcas, volumen o una sola medida armónica. Estos controles permiten comprobar que una futura propuesta de recuperación conserve identidades válidas y se abstenga de confundir un cambio de ganancia o una copia retrasada con comandos que no ocurrieron.
