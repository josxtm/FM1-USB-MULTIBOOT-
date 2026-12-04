# MONODREAM-OPL2-PAIRED-122 · fuente tonal frente al mismo audio con bombo

**2026-12-04 · Fase 14 · PASS banco causal de QA, no corrector ni certificación global.** Fuente de un productor nuevo y una cadena OPL2 distinta del LB302 de 120, sin conocer el cruce con los corpus de entrenamiento. Productor y chain únicos dentro de este banco; no son varias canciones. No se toca el maestro ni la rama de Codex.

## Selección, congelación y referencias

[chilling](https://lmms.io/lsp/23543), monodream, publicada como proyecto preliminar Ambient en LMMS Sharing Platform. La ficha declara Creative Commons (by) sin versión; conservar atribución. No distribuye aquí audio o proyecto. Archivo original SHA-256 `89ba9292aa73974d0860b5a64807d46ea0b20d4c9719906cec9a87cf1f369ede`. LMMS 1.2.2 commit `94363be152f526edba4e884264d891f1361cf54b`, AppImage SHA-256 `6cdc45a0699b8cd85295c49bcac03fcce6f3d8ffd7da23d646d0cb4258869b76`.

1. Antes de leer notas y ejecutar modelos, por metadatos de instrumento se escogen las dos pistas OPL2 (índices 8 y 9) y la primera Kicker (0), índices cero-basados. Renderizar en copias aisladas sin FX de canal/mezclador ni otras pistas, con comandos y patch intactos. `QT_QPA_PLATFORM=offscreen SDL_AUDIODRIVER=dummy AppRun render <pista> -a -s 44100 -x 1 -o <salida.wav>`. Dos repeticiones por pista, PCM exacto. Los avisos ambientales Carla/lsmod no impidieron los renders de estos instrumentos nativos.
2. El plan inicial de dos OPL2 más Kicker queda **BLOCKED**: la segunda OPL2 termina antes de dar 14 s comunes con el inicio de la primera. No se mueve ni se alarga ninguna pista. Alternativa prerregistrada sin etiquetas: A = primera OPL2, D = Kicker, K = A + D sin ganancia, sin recorte y redondeando una sola vez a f32. Son una ablación causal de una sola capa, no el máster del productor. Misma ventana 20,4–34,4 s, offset 899.640 tramas, 617.400 tramas a 44,1 kHz estéreo; con A se toma la cuadrícula de 0,4 s inmediatamente anterior al primer bloque de 10 ms RMS ≥0,0001. Pico K 0,91789 FS. D no contiene comandos tonales.
3. Congelar PCM antes de consultar tiempos o notas. `split122.json` SHA-256 `4cb8be259bd37943145cdb314ed545c4c44fd008cf3f7508de172e161205f051`; referencias de comando `f9741683f8754a048bedf981ad2235df1507b69c1ccf69c64a603b5f9f08d751`. BPM de comando 370 y 48 ticks/negra, sin automatización de tempo efectiva en la copia. Referencias: 40 notas totalmente contenidas y un inicio con final tras el WAV (separado; no se presupone su altura acústica).
4. Medida independiente a partir del stem A: los 40 eventos totalmente contenidos tienen periodo p+12 bajo los dos criterios congelados de 123, con **la altura de comando p intacta**. Esa medición se aplica a la misma fuente de A en K, no a otra emisión de la mezcla. Ver [contrastes de patch y campos separados](OPL2-PERIOD-ATTRIBUTION-123.md): la voz es OPL2 de dos operadores en conexión aditiva, no se presenta como un caso de FM activa.

## Separa el blanco de evaluación

Emparejamiento uno a uno por altura exacta, tolerancia 50 ms de inicio y final máx(50 ms, 20 % de duración). Todos los recuentos se contrastan con mir_eval 0.8.2. La tabla principal mide **altura periódica corroborada y tiempos de comando**; no se midió el final audible. Se pone en cuarentena la emisión que geometría y altura vinculan al evento truncado, en ambas bandas de altura, si la hay; se mantiene en totales brutos. En la tabla alternativa, **altura nominal** correcta exige p sin desplazar referencias: cero verdaderos si el motor identifica 2f, y eso no demuestra error acústico.

| PCM / motor | Emisiones brutas | Ataque TP/FP/FN | Completa* TP/FP/FN |
|---|---:|---:|---:|
| A / Basic Pitch | 40 | 40/0/0 | 27/13/13 |
| A / Dettato GROUPED | 40 | 40/0/0 | 40/0/0 |
| A / Dettato RAW | 41 | 40/0/0 | 40/0/0 |
| A / Dettato REPAIR | 40 | 40/0/0 | 40/0/0 |
| K / Basic Pitch | 45 | 39/6/1 | 30/15/10 |
| K / Dettato GROUPED | 39 | 39/0/1 | 37/2/3 |
| K / Dettato RAW | 39 | 39/0/1 | 38/1/2 |
| K / Dettato REPAIR | 39 | 39/0/1 | 37/2/3 |
| D / Basic Pitch | 5 | 0/5/0 | 0/5/0 |
| D / Dettato GROUPED | 0 | 0/0/0 | 0/0/0 |
| D / Dettato RAW | 0 | 0/0/0 | 0/0/0 |
| D / Dettato REPAIR | 0 | 0/0/0 | 0/0/0 |

*Completa: tiempo medido contra el final del comando; no mide cola audible. D es control de percusión: todas las emisiones de la tabla son del análisis tonal, no son predicciones de hit/tipo de percusión.

Al añadir solo D, Basic Pitch conserva o recupera 30 notas completas de la fuente (A: 27; 2 perdidas / 5 ganadas por identidad), y Dettato GROUPED 37 (A: 40; 3 perdidas / 0 ganadas). No es una métrica global de electrónica. Identidades perdidas/ganadas de todas las etapas y recuentos con altura nominal en el manifiesto.

- A: REPAIR pierde 0 y recupera 0 identidades completas frente a RAW; no se activa edición. Basic Pitch registra 38 candidatos primarios rechazados por duración, que no equivalen a verdaderas omisiones.
- K: REPAIR pierde 1 y recupera 0 identidades completas frente a RAW; no se activa edición. Basic Pitch registra 11 candidatos primarios rechazados por duración, que no equivalen a verdaderas omisiones.

En K, de las tres completas que no se recuperan, una no alcanza el ataque correcto ya en RAW, otra tiene final tardío desde RAW y una tercera pierde un final correcto durante REPAIR: el final pasa de −7,50 a +151,80 ms respecto al comando. [El proponente 124](STEM-INTERVENTION-END-124.md) se abstiene ante el solapamiento con un evento vecino de igual altura.

Recurso CPU de las ejecuciones (tiempo por fragmento de 14 s, picos del proceso, inicialización de sesión aparte): A: Dettato 67,87 s / 1562 MiB, Basic Pitch 0,59 s / 262 MiB; K: Dettato 82,75 s / 1683 MiB, Basic Pitch 0,28 s / 299 MiB; D: Dettato 84,32 s / 1683 MiB, Basic Pitch 0,20 s / 304 MiB.


## Reproducción y límites

- Dettato v2.0.1/Torch 2.7.1 CPU con observador de solo lectura y vínculos exactos RAW→REPAIR→GROUPED, Basic Pitch 0.4.0/ONNX 1.20.1 polifásico stock 0,5/0,3/11 con y sin traza. Mismos archivos de entrada para todos los motores. El v2.77 melódico privado devuelve `BPM admitidos de 40 a 300` a 370; **BLOCKED por alcance de entrada**, no se pone como cero aciertos ni se interpreta un WAV vacío o una caída del reparador. No se cambió a 185 BPM para conseguir un resultado ni se cambió el maestro.
- En [manifiesto](MONODREAM-OPL2-PAIRED-122.json): versiones, hashes de PCM/archivo y planes, controles y métricas exactas. No se redistribuyen WAV, comandos originales, proyecto ni pesos.
- Las métricas se refieren solo a la fuente tonal medida y el control no tonal. Los finales de comando y el soporte operacional acústico deben seguir separados. No activar corrección de octava, umbral corto global, unión, ni sustitución automática de REPAIR. `confidence:null` y `BLOCKED_FOR_SELECTION`.
