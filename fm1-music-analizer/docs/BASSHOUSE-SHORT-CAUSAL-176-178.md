# BASSHOUSE-SHORT-CAUSAL-176–178 | Causa de rechazos breves en Basic Pitch

**PASS para la prueba causal y de procedencia. No hay un rescate activable.** Volver a transcribir un audio que ya no contiene la nota siguiente no equivale a recuperar una nota del mismo audio. `confidence:null` / `BLOCKED_FOR_SELECTION`.

## Admisión de dos productores (176)

| Fuente | Cadena probada | Decisión |
|---|---|---|
| [Freedom, Antonio / ImNinthLight](https://lmms.io/lsp/16360), original progressive house CC0 | LB302 seco, pista 14, primera región nativa; segundos 82–90 | **BLOCKED**. Los dos renders difieren en 5.768 frames del recorte, pico 0,013244 FS. No se eligió réplica ni se ejecutaron motores. |
| [Bass House Template, o / _T_R_O_N_](https://lmms.io/lsp/17600), ficha CC BY sin variante declarada, conservar atribución | Synth Bass ZynAddSubFX seco, pista 0, primera región; primeros 4 s | **PASS de entrada**. Dos PCM integrales idénticos. 21 comandos originales de 87,89–117,19 ms. En 16/21 se corroboró una **banda dominante** en dos ventanas; no siempre es la fundamental ni equivale al registro nominal. No se calcula precisión/F1 musical global. |

Receta: proyectos LMMS 1.2.1, render LMMS 1.2.2 GNU GPL-2.0-or-later, binario `7a4b1f6b892025e82ec47b364330d1c59ea658239cbede02390981651c750e3e`; conservar instrumentos y posición del primer patrón, aislar en copia y retirar otros efectos/automatizaciones. `QT_QPA_PLATFORM=offscreen SDL_AUDIODRIVER=dummy AppRun render <stem.mmp> -a -s 44100 -x 1 -o <stem.wav>`, estéreo f32, dos procesos y HOME limpios. No publicar proyectos, grabaciones, mapas por evento ni pesos. Referencia 176: 22 ms Hann a 1/3 y 2/3 del comando, FFT 16.384, bandas esperada ±12/24 semitonos y ±40 cents, potencia ≥20 % del máximo tonal y ≥1,4× la alternativa de octava en ambas ventanas. Midi nominal, banda comprobada y final operacional se mantienen separados; no transposición global. SHA y entradas congeladas antes de inferir.

Basic Pitch 0.4.0 Apache-2.0, ONNX Runtime 1.20.1 CPU, mono 22,05 kHz polifásico, paridad stock exacta: 23 emisiones y 73 rechazos primarios de duración en el recorte de 4 s; **no** son 73 notas válidas perdidas. Dettato 2.0.1/Torch 2.7.1 CPU: 26 RAW, 21 REPAIR y 20 GROUPED, paridad con salida stock, sin percusión. Coste medido 0,281 s para BP tras carga de sesión y 29,74 s / 1.447 MiB para Dettato. Sin prueba de v2.77 en este banco.

## Causalidad acústica y contexto posterior (177)

Se eligieron por criterio congelado los tres comandos de nueve ticks (87,89 ms) con banda corroborada, ataque no emitido y rechazo primario del mismo tono a ±50 ms en 176. Es desarrollo causal **no reserva**, pues se conocían los rechazos. Cuatro brazos:

1. **A**: patrón original seco.
2. **B**: el mismo historial y objetivo, sin comandos posteriores.
3. **C**: B con solo el gate objetivo de 9→18 ticks.
4. **D**: B sin el comando objetivo.

Las nueve parejas B/C/D repiten PCM exacto. Los cambios se prueban sobre el mismo intervalo 0–3,5 s en los cuatro brazos, sin adaptar ganancia ni el mínimo del decodificador. Medir B−D en bloques RMS estéreo de 220 muestras y umbral máx(0,0001 FS, 1 % del pico diferencial). No hubo diferencia por encima de umbral antes de inicio−20 ms; el final de la contribución diferencial queda **35,66–36,03 ms después del fin corto de comando**. C−B muestra diferencia solo a partir de la vecindad del fin corto (primer bloque +0,74 a +6,00 ms respecto a él). Fin de comando, cola RMS y audibilidad no son intercambiables.

| Caso | A: tramas / emisión | B: tramas / emisión | C: tramas / emisión | D |
|---|---|---|---|---|
| 1 | 10 / no | 19 / sí | 24 / sí | No pico primario correspondiente |
| 2 | 4 / no | 16 / sí | 19 / sí | No pico primario correspondiente |
| 3 | 1 / no | 9 / no | 12 / sí | No pico primario correspondiente |

En dos casos, quitar los comandos posteriores basta para que se emita la nota; los finales emitidos de B sobrepasan el testigo corto B−D en **99,15 y 57,52 ms**, respectivamente. En el tercero solo aparece tras alargar el gate. No presentar esto como recuperación de tres notas originales.

## Traza y contraste a matrices fijas (178)

Versión exacta del [decodificador Basic Pitch v0.4.0](https://github.com/spotify/basic-pitch/blob/v0.4.0/basic_pitch/note_creation.py), SHA-256 `9c813509acf57ed9b902d2b9fcd9f8118b2c5ffe568a06df9cfa60f5c5ee2572`, modelo ONNX `2c3c1d144bfa61ad236e92e169c13535c880469a12a047d4e73451f2c059a0ec`. Traza de energía original y consumida justo antes de la duración mínima. Reproducción íntegra de emisiones y descartes primarios en diez entradas. En **los tres candidatos A** no se encontró ningún cruce por máscara y el barrido sobre frames originales da las mismas 10/4/1 tramas. El cambio entre A y B ya aparece antes de la máscara, en la salida neuronal.

Intervención de laboratorio: fijar picos efectivos A y todo el tensor A excepto una columna de pitch tomada de su B en [inicio−23 ms, fin corto+200 ms). Probar por separado reemplazo dentro y después del borde RMS B−D, y ambos. No se identifica propietario cuando no se siguió la celda.

- **Caso 1:** dentro no cambia filas. Copiar después prolonga el soporte sin máscara hasta 19 tramas, pero la propia interacción del decodificador consume 12 celdas que cruzaban umbral, deja siete tramas y añade **otra** fila. No emite el objetivo. Ese bloqueo inducido no existía en el A original.
- **Caso 2:** copiar solo dentro pasa de 4 a 12 tramas: aparece una fila objetivo, +11,08 ms después del testigo RMS y sin otras filas modificadas. Copiar fuera (o ambos) emite el objetivo con +57,52 ms de exceso. Es un resultado con donante retirado de contexto, **no** una regla disponible en audio desconocido.
- **Caso 3:** copiar dentro o ambos llega a nueve tramas sin emitir; copiar solo fuera tampoco recupera nada. No extrapolar un rescate único al conjunto.

**Transfiere a QA:** distinguir candidato con `unmasked_count` corto de candidato acortado por celdas consumidas. Registrar ambos antes de reducir mínimos, y conservar el mismo candidato, onda y reloj en el contraste. Las comparaciones no aprueban quitar voces, pegar activaciones, bajar mínimos ni activar consenso. Ninguna mejora sobre notas originales se certifica con evidencia prestada; se conservan los negativos.

[Manifiesto y huellas agregadas](BASSHOUSE-SHORT-EVIDENCE-176-178.json), SHA-256 `d3873dcda66f80bd24cb59c2ed6a58d88b45516a4dcb46c848a504520938a6fe`. PR #119 sin cambios, borrador `63d46b96340cac6da9db14f4bf016b712531224d`. Maestro intacto.
