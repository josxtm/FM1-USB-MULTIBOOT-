# FROST-TRIPLEOSC-BANK-125 · notas breves y capas afinadas en un productor nuevo

**2026-12-04 · Fase 14 · banco aislado, no corrección ni evaluación de la canción publicada.** Fuente de un productor distinto a Xcalibur/Oestmann/monodream; dos pistas, pero una sola composición y familia de síntesis. No se toca el maestro, los firmwares ni Codex.

## Selección, reproducción y referencias

[jon frost, lmms attempt techno 1](https://lmms.io/lsp/13422), original de LMMS Sharing Platform; Creative Commons (by) según la ficha, versión no indicada. SHA-256 `b6da8e52f697de471c3e350aeb621177e8846b494e398442eff159fd5e680912`. LMMS 1.2.2, commit `94363be152f526edba4e884264d891f1361cf54b`, a partir de un proyecto 1.2.0-rc3. Selección ciega por el metadato TripleOscillator: pistas de arreglo 0, 13 y 14, índices cero-basados. Se conservan comandos y patches de cada pista, sin otras pistas, FX ni mezclador. Se conserva la pista global de automatización; no hay cambio de tempo en el alcance examinado. El comando usa 48 ticks por negra y reloj 140 BPM.

`QT_QPA_PLATFORM=offscreen SDL_AUDIODRIVER=dummy AppRun render <pista> -a -s 44100 -x 1 -o <salida.wav>`. Pista 0 **BLOCKED**: LMMS devuelve «the project … is empty» en la copia aislada; no se sustituye por otra pista elegida por resultado. Las pistas 13/14 tienen PCM exacto en dos repeticiones, ventana de 14 s y 617.400 tramas a 44,1 kHz f32 estéreo. Regla previa: cuadrícula de 0,4 s que precede a la primera trama de 10 ms con RMS ≥0,0001 (ambas a comienzo 0). Plan `57d9f777dc67c6c69544f7ca41b453ddb2be97e30885b3c50a7d85d82f831f04`. PCM congelado antes de consultar anotaciones `fff55473bf6a474ed20d26f66fc8f4c03d70e088bc790159b0e2711862390e48`; después referencias cerradas `8283e7fa60aa44a065b2905da5090b8515c5632f4fce4115fc59ba0ab33605e5`, antes de los motores.

Separar nota nominal de arreglo, frecuencia enviada según [despacho de LMMS](https://github.com/LMMS/lmms/blob/94363be152f526edba4e884264d891f1361cf54b/src/core/NotePlayHandle.cpp), frecuencias candidatas por oscilador y periodo corroborado. Dos ventanas Hann de 34 ms al 40 % y 74 % de duración, correlación al retardo 1/f ≥0,70 y pico dentro de ±4 % ≥0,28 del mayor pico de banda completa en ambos centros. No tomar como etiqueta un armónico o una de varias bandas si hay ambigüedad. Cambios globales de octava no se plantean.

- T13: 32 comandos de 98,214 ms, base 57 y capas coarse −12/0. Los 32 testigos de periodo son −12 semitonos respecto al nominal.
- T14: 32 comandos de 205,357 ms, base 33 (despacho +24) y capas coarse −24/−12, con afinación fina declarada. Ocho testigos únicos coinciden con la altura nominal (−24 respecto al despacho); los otros 24 quedan sin etiqueta acústica bajo el criterio. No presentar F1/precisión acústica de una referencia parcial ni inferir el timbre exacto del patch.

## Resultados

Emparejamiento uno a uno, altura exacta, ataque ±50 ms y fin máx(50 ms, 20 % del comando); verificado con mir_eval 0.8.2. Incluso con periodo corroborado, los tiempos de la tabla son **de comando**, no finales audibles. En T14 la tabla principal de periodo no se completa con conjeturas.

| Ámbito / motor | Emisiones válidas | Ataque TP/FP/FN | Completa TP/FP/FN |
|---|---:|---:|---:|
| T13 periodo / Basic Pitch | 32 | 32/0/0 | 0/32/32 |
| T13 periodo / Dettato GROUPED | 32 | 32/0/0 | 32/0/0 |
| T13 periodo / Dettato RAW | 32 | 32/0/0 | 32/0/0 |
| T13 periodo / Dettato REPAIR | 32 | 32/0/0 | 32/0/0 |
| T13 periodo / v2.77 melódico | 95 | 16/79/16 | 15/80/17 |
| T14 nominal / Basic Pitch | 40 | 32/8/0 | 8/32/24 |
| T14 nominal / Dettato GROUPED | 32 | 32/0/0 | 32/0/0 |
| T14 nominal / Dettato RAW | 32 | 32/0/0 | 32/0/0 |
| T14 nominal / Dettato REPAIR | 32 | 32/0/0 | 32/0/0 |
| T14 nominal / v2.77 melódico | 85 | 0/85/32 | 0/85/32 |

T13 nominal coincide con despacho: Dettato y Basic Pitch dan cero coincidencias a esa altura, v2.77 acierta ocho completas a la nominal. En T14, el despacho (sin los coarse de oscilador) tampoco coincide con las salidas. En los ocho testigos acústicos disponibles de T14, Dettato coincide con los ocho ataques y ocho completas a tiempo de comando; Basic Pitch 8 y 5, respectivamente, y v2.77 0 y 0. No se convierte ese subconjunto en una métrica global de precisión. El manifiesto conserva todos los emisores y los cambios de identidad por paso; en los ámbitos de la tabla, REPAIR no ganó ni perdió identidades completas de Dettato.

En T13, 64 rechazos primarios de Basic Pitch por duración no representan notas omitidas: los 32 ataques con altura corroborada ya están presentes. En T14 hubo 48 rechazos primarios y tampoco faltó ninguno de los ocho ataques con altura corroborada. No se cambia el mínimo del decodificador.

### Contraste de cola en T13, explícitamente posterior al resultado stock

Se comprueba si el fallo de nota completa de Basic Pitch es solo una diferencia de objetivo, como en el control LB302 de 120. Un estimador operacional de RMS (~5 ms, tres tramas debajo de −40 dB del pico local, soporte aislado antes del siguiente ataque) produce 32/32 testigos. La cola llega +21,51 ms de mediana tras el comando, pero **Basic Pitch acaba +142,69 ms** respecto al mismo comando de mediana. En este control, sigue con 0/32 completas frente a la cola operacional, Dettato 32/32 y v2.77 15/32. No hay inversión de ranking y no se extrapola que Basic Pitch “prediga la cola” fuera del LB302. El [control 127](DRY-ZERO-BOUND-127.md) añade una cota experimental de silencio físico sin alterar los eventos.

Alcance CPU por 14 s (tiempo por fragmento, picos del proceso, inicialización de sesión aparte): T13: Dettato 74,28 s / 1562 MiB; Basic Pitch 0,33 s / 262 MiB; v2,77 10,36 s / 376 MiB; T14: Dettato 70,88 s / 1748 MiB; Basic Pitch 0,21 s / 353 MiB; v2,77 13,39 s / 410 MiB.

## Límites y transferencia

Dettato 2.0.1/Torch 2.7.1 CPU con observador de solo lectura y vínculos verificados; Basic Pitch 0.4.0/ONNX 1.20.1 polifásico stock 0,5/0,3/11 con traza y paridad stock; v2.77 melódico privado a BPM de procedencia 140, audio estéreo remuestreado a 16 kHz, sin CSV ni percusión. Mismos archivos de entrada y ventanas para todos. [Manifiesto](FROST-TRIPLEOSC-BANK-125.json) con las huellas de las ejecuciones, referencias, ámbitos y recuentos completos. Sin permiso para modificar los ensayos históricos ni aprobar un algoritmo por este resultado. No hay medias de precisión sobre pistas comerciales, sin publicación de música/proyecto/MIDI/pesos. `confidence:null/BLOCKED_FOR_SELECTION`.
