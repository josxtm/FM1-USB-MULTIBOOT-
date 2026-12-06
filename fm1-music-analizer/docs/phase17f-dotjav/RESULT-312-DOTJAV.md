# Fase 17F · Detección especializada de reataques · 312-DOTJAV

Fecha UTC: 2026-12-06. Auditoría 052. Base `e3f4450d49266453ea54fe3faab3ee0223452866`.
Rama `docs/fm1-music-analizer-dotjav`.

[Protocolo previo](PROTOCOL-17F.md) · [Métricas y hashes](METRICS-312-DOTJAV.json) ·
[Reproducción](README.md). `confidence:null` · `BLOCKED_FOR_SELECTION`.

## Hipótesis y diferencia con lo descartado

Se ensayó un testigo acústico local e independiente del *score* de ataque:
si un oscilador vuelve a arrancar con fase distinta, extrapolar la fase
pre y post de sus armónicas hacia la frontera puede revelar el cambio,
aunque el decodificador sostenga una nota. Se exige también subida de
ganancia; por sí sola no emite una hipótesis. [Predicción compleja de
Duxbury et al.](https://www.dafx.de/paper-archive/details/0tcHajFEIBBM9iMBk2kNnA)
y [seguimiento de notas repetidas de Cheng et al.](https://www.eecs.qmul.ac.uk/~simond/pub/2015/ChengDixonMauch-EUSIPCO2015-NoteTracking-postprint.pdf)
son precedentes metodológicos, no resultados transferidos de piano a
sintetizador. El [manual Roland TB-303](https://cdn.roland.com/assets/media/pdf/TB-303_OM.pdf)
distingue compuerta/ritmo, acento, envolvente y slide; no se presupone
que el instrumento virtual de Acid emule sus circuitos.

No se desplazaron límites ni se restauraron tokens: se partió de PCM y del
soporte de altura stock, sin abrir referencias. Las hipótesis son **solo
ataques** y no afectan a la salida de notas de Dettato. Esto descarta
pretender notas completas a partir de un transitorio; también restringe
la cobertura a alturas y tramos ya sostenidos por GROUPED.

## Controles de causa

Los pares contrafactuales de compuerta repetida con oscilador
continuo y modulación de ganancia contienen **el mismo PCM** y producen
la misma salida. Es una construcción de no identificabilidad para esa
clase de señales, no evidencia de que los 56 comandos reales sean
acústicamente idénticos. Diferenciar esas dos causas requiere alguna
señal adicional que no está en ese PCM (p. ej., una pista de control
disponible independientemente). No se empleó dicha pista.

| Familia sintética | Clips con hipótesis (de 24) | Acierto en ventana positiva |
| --- | ---: | ---: |
| Reataque con reinicio de fase | 24 | 24 |
| Reataque con fase continua | 3 | 3 |
| Sustain | 0 | No aplicable |
| Modulación de ganancia (PCM gemelo) | 3 | No aplicable |
| Trémolo/vibrato | 16 | No aplicable |
| Eco | 15 | No aplicable |

**Puerta sintética fallida:** detección de los reinicios de fase 100 %,
pero falsas alarmas en eco 62,50 %, trémolo/vibrato 66,67 % y modulación
de ganancia 12,50 %, por encima del máximo preespecificado de 5 % en
cada familia negativa. Se mantuvo la única evaluación musical fijada
como falsación. No se repitió ni se retocó el mecanismo.

## Acid Techno WIP · mismo PCM y GROUPED que 309/311

Ataques en exactitud de altura y ±50 ms, emparejados uno a uno. FP =
emisiones sin pareja en las referencias de comando; no afirma que no
haya transitorios acústicos. Las completas solo se miden en la salida
stock, que no se modifica; las nuevas hipótesis carecen de fin y
aportan **cero nuevas notas completas**.

| Banda | Ataques stock TP/FP/FN · P/S | Stock + diagnóstico TP/FP/FN · P/S | Completas stock TP/FP/FN · P/S |
| --- | --- | --- | --- |
| Grave | 39/0/65 · 100 / 37,50 % | 51/8/53 · 86,44 / 49,04 % | 29/10/75 · 74,36 / 27,88 % |
| Melódica | 38/0/10 · 100 / 79,17 % | 38/43/10 · 46,91 / 79,17 % | 30/8/18 · 78,95 / 62,50 % |

El add-on encuentra **11 de los 56 reataques graves omitidos** de manera
inequívoca; quedan 45 sin recuperar. El duodécimo acierto grave es de
fuera de ese grupo. Entre las 20 hipótesis graves, 8 no emparejan (60 %
de precisión incremental). Las 43 hipótesis melódicas no aportan
acierto. Ninguna identidad de ataque stock pasa a ausente o ambigua:
se trata de una comparación aditiva diagnóstica, no de una reemisión.

## Regresiones y coste

| Caso First Light 306 | Completas stock intactas | Identidades de ataque stock perdidas | Ataques diagnósticos sin pareja añadidos |
| --- | ---: | ---: | ---: |
| Bajo aislado | 72/72 | 0 | 18 |
| Melodía aislada | 32/32 | 0 | 0 |
| Bajo en mezcla | 72/72 | 0 | 73 |
| Melodía en mezcla | 21/32 | 0 | 807 |

En mezcla la evaluación por banda está limitada a las etiquetas de Bass
y Lead, no es una anotación exhaustiva de otras pistas. Los 807
adicionales no emparejan con Lead y no deben interpretarse todos como
ruido acústico. Aun así, el complemento degrada la precisión de
ataque con el criterio documentado. No se alteraron las 104 notas de
los insertos ni los tres pares exactos de 64 pasos previos.

**Tectonic histórico: bloqueo de regresión.** No apareció el PCM
verificable de 223/304. El control nativo documentado en 310 produjo
170 notas stock y 117 hipótesis añadidas, sin puntuarlas frente a
etiquetas de otra realización. Se conserva el positivo histórico de
16 pasos, sin reclamar una reevaluación.

CPU Linux x86-64, Python 3.12.16; cuatro tests sintéticos PASS. El
detector usó **0,59 s para 13,62 s de Acid (0,043× tiempo real)** y
3,54 s para 30,48 s de First Light mezcla (0,116×); pico del proceso
secuencial ~200 MiB. La captura stock nativa aparte tomó 83,97 s y
~1.632 MiB; no se atribuye al detector. MSI Windows, Pascal SM 6.1,
VRAM y Minimal sin validar.

**Dictamen: rechazado para integración.** La novedad de fase detecta
parte de los reinicios acústicos, pero no ofrece la especificidad
requerida frente al eco y la modulación. Los 11 reataques recuperados
no compensan los falsos añadidos ni proporcionan finales. Se mantiene
Dettato stock, `confidence:null` y `BLOCKED_FOR_SELECTION`. Un solo
mecanismo y un corte. No se modificaron CodexJav, ramas originales,
PRACTICE o maestro privado.
