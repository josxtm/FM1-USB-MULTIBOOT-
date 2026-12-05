# OPL2-BUFFER-GATE-DISPATCH-131 | Cuantización del soporte acústico

**PASS para QA de render, no para corregir eventos.** LMMS 1.2.2, OpulenZ con modo FM, ruta seca de una nota generada. `confidence:null` / `BLOCKED_FOR_SELECTION`. No es una grabación de FM-1 ni una referencia musical general.

## Hipótesis y protocolo

En el contraste de gate de [130](OPL2-ISOLATED-GATE-WITNESS-130.md), la primera diferencia binaria apareció −4,145 ms respecto a la rejilla del final corto en cuatro alturas. Comprobé si ese desplazamiento permanece cuando varían la posición y frecuencia de muestreo, y si la primera divergencia se alinea al tamaño de período del renderizador.

- Fuente del control: timbre usado en el proyecto CC BY [FUMIX 313 de mpxvm](https://lmms.io/lsp/24078). Solo se usa el patch seco; las notas son generadas para QA.
- En la nota aislada con altura esperada 64, cambiar el tick de inicio a 96, 97, 98 o 99 a 110 BPM y 48 ticks/negra. Comparar 5 vs. 18 ticks de duración con misma altura, inicio, velocidad y configuración. Ejecutar a 44,1 y 48 kHz, dos procesos independientes por longitud, inicio y tasa, 32 renders.
- Configuración: LMMS 1.2.2, render CLI sin bucle, sobremuestreo 1, WAV float32 estéreo, sin ajuste de ganancia. Comparar PCM completo de cada réplica. Si falla repetición, abstenerse del contraste. Si pasa, calcular la primera muestra donde difiere cualquier canal y comprobar `frame % 256 == 0` y error respecto al comando corto ≤15 ms en valor absoluto. El índice es de base cero y el comando ideal se calcula sin redondeo previo.
- Pseudocódigo: `assert PCM(short1)==PCM(short2) and PCM(long1)==PCM(long2); j=first(any_channel(short1!=long1)); delta_ms=1000*(j/fs-(tick+5)*60/(110*48))`. La prueba no usa la referencia como entrada de un corrector; no se ejecutó ningún motor sobre las variantes de esta prueba.

## Resultado

| Tasa | Ticks de inicio | Primer frame distinto | Δ vs. fin corto ideal (ms) |
|---|---|---|---|
| 44.100 Hz | 96/97/98/99 | 50.432 / 50.944 / 51.456 / 51.968 | −4,145 / −3,898 / −3,652 / −3,405 |
| 48.000 Hz | 96/97/98/99 | 55.040 / 55.552 / 56.064 / 56.576 | −1,061 / −1,758 / −2,455 / −3,152 |

16/16 condiciones idénticas entre sus dos réplicas; 8/8 contrastes con primera diferencia en múltiplo de 256. Además todos tienen resto 256 módulo 512 en esta rejilla concreta, lo que **no** identifica 512 como tamaño de período. El efecto respecto al tiempo de comando no es un offset fijo. La primera muestra no nula cambió entre −2,406 y +0,070 ms respecto al inicio ideal; tampoco es equivalente al inicio audible.

El [Mixer de LMMS v1.2.2](https://github.com/LMMS/lmms/blob/v1.2.2/src/core/Mixer.cpp) usa el período por defecto en `renderOnly` ([256 frames definidos en Mixer.h](https://github.com/LMMS/lmms/blob/v1.2.2/include/Mixer.h)). [OpulenZ v1.2.2](https://github.com/LMMS/lmms/blob/v1.2.2/plugins/opl2/opl2instrument.cpp) actualiza el emulador por período y en su handler de nota escribe directamente en registros sin aplicar el argumento de offset intra-bloque. Esta lectura concuerda con la alineación observada; no se registró un despacho interno por nota ni se estableció un algoritmo de redondeo general. No corregir offsets ni reescribir puntuaciones históricas. Para una referencia de otro renderizador o tasa, congelar las condiciones y comprobar sus propios pares.

No hay TP/FP/FN de transcripción, identidades ganadas o perdidas ni calibración: es una prueba de referencia, no un algoritmo musical.

SHA-256: plan `0957e82528f47458695f93191142f7508d6857428e8762dadc114832f0525394`; auditor `52f77ff10018601583f3244c87553c7885177fee9d4c2809064424c98839674b`; manifiesto de PCM de los 32 renders `ee5e88ea37f4c1be990828556d9b7dd439421c8069e22845c04054f2f523627a`; código oficial Mixer.cpp `07cec939b01983ff0f037ba448188cddc199a11b5c84c411dc3e3e3878302563`, Mixer.h `563ce2916e8aae86e93460e5136294bb691589b5c549ffb84fd7cb3d723b97cf` y OpulenZ `0dbc57d0d90de4bbfc33a6c658e658398c939cd7095902d31c45d660441774ba`. Python/NumPy/SciPy para auditoría; código LMMS GPL-2.0-or-later no redistribuido. Maestro y Codex sin cambios.
