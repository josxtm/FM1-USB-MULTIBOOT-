# Subgrave senoidal: enmascaramiento, octavas y finales (142–145)

**142/144 PASS como contrastes causales acotados. 143/145 FAIL como correctores.** Ningún resultado autoriza publicación de audio, sustitución de salidas, ajuste global ni confianza. `confidence:null` / `BLOCKED_FOR_SELECTION`.

## Alcance e integridad

[Angry bass, AlejanDrop](https://lmms.io/lsp/24758), ficha CC BY sin variante declarada. [Admisión LMMS alfa 139–141](ALEJANDROP-LMMS-ALPHA-139-141.md): **solo** el derivado T5 seco es reproducible, no su mezcla original. Toma T = segundos [0,14) del PCM exacto de T5. En 142 esa ventana tiene 28 referencias de comando completas y una nota que cruza el borde; **las 28 corresponden a MIDI 33, no al rango 26–33 del proyecto completo**. No inferir cobertura de las demás alturas desde T. En 145 B = [14,28), misma cadena y productor; 29 comandos completos, 2 que cruzan el borde. La corroboración física verifica la altura, no un final audible. El corte y las referencias se mantienen fijos; se cuentan por separado eventos fuera del WAV y los de la altura/ataque de una referencia censurada. No filtrar falsos positivos a posteriori.

Basic Pitch ONNX 0.4.0/ORT 1.20.1 CPU, vía polifásica 44,1→22,05 kHz y mono, mínimo stock 11 tramas, .5 de inicio, .3 de nota; procedencia de etapa emitida instrumentada con paridad exacta. Dettato 2.0.1/Torch 2.7.1 CPU, el observador fijado preserva RAW/REPAIR/GROUPED. v2.77 stock melódico privado, estéreo remuestreado a 16 kHz, BPM 128 del proyecto, no salida de batería propia ni exportación. SHA fijados en [manifiesto](ALEJANDROP-SUBBASS-EVIDENCE-142-145.json); usar PCM exacto por motor, no equiparar sus resamplers. Sin cambios de paquetes, pesos, rama ni maestro. Coincidencia uno a uno: pitch igual, ataque ±50 ms, final ±máx(50 ms, 20% de duración). Todos los resultados de nota completa más abajo son respecto a fin de comando.

## 142 — Subgrave y bombo sintético

S: chirp de bombo independiente (sin altura de comando), ataques matemáticos a partir de 0,175 s cada 0,46875 s, 30 golpes. Durante 160 ms desde cada ataque, muestra `0.23*(1-exp(-t/0.0015))*exp(-t/0.035)*sin(2*pi*(43*t+1.6*(1-exp(-t/0.018))))`. M: suma estéreo bit a bit `float32(float64(T)+float64(S))`, pico 0,43609 FS, sin normalización ni filtro. Los objetivos tonales de M son los mismos comandos de T por construcción; eso no atribuye la fuente de una detección individual. Todo está congelado antes de inferir.

| Caso | Motor | Altura e inicio TP/FP/FN | Nota completa TP/FP/FN |
|---|---|---:|---:|
| T | RAW | 28/0/0 | 8/20/20 |
| T | REPAIR | 28/0/0 | 11/17/17 |
| T | GROUPED | 28/0/0 | 11/17/17 |
| T | BP | 5/6/23 | 0/11/28 |
| T | stock277 | 0/0/28 | 0/0/28 |
| M | RAW | 28/0/0 | 3/25/25 |
| M | REPAIR | 28/0/0 | 7/21/21 |
| M | GROUPED | 28/0/0 | 7/21/21 |
| M | BP | 0/0/28 | 0/0/28 |
| M | stock277 | 0/0/28 | 0/0/28 |

- En T, Basic Pitch emite 11 filas a pitch 33, **todas Melodia**. En M desaparecen esas 11; ni T ni M tienen rechazos primarios por duración. En ambos la activación original de ataque en el bin 33 nunca llega a .50 (máx. .427 y .465); no se respalda rescatar rechazos primarios por duración en este caso; no se examinó bajar el mínimo ni se descartaron rechazos internos de Melodia. No extrapolar a todos los graves: en la segunda ventana B sí aparecen activaciones de frame suficientes en bins inferiores a 33 y 14 emisiones Melodia en ese registro; no existe un veto universal p<33 demostrado.
- Dettato conserva los 28 ataques al sumar el bombo; pierde 4 identidades completas de GROUPED, sin recuperar otras. REPAIR no es uniformemente malo: en T gana 4 y pierde 1 frente a RAW; en M gana 7 y pierde 3. No sustituir automáticamente REPAIR por RAW. Los análisis de final no certifican el Note Off.
- Batería se evalúa por rol, no por GM ni nota tonal. En M, Dettato registra 30/0/0 ataques de bombo; en S, 30/27/0, con 57 emisiones de percusión y ninguna tonal (BP y v2.77 melódico tampoco emitieron notas en S). Las 27 emisiones extra no se esconden al reportar el control: 30/57 de precisión de rol en ese banco. No mezclar estos TP con la tabla tonal sin aclarar el denominador.

## 143 — Final por dos regímenes sinusoidales

Evitar usar únicamente caída de energía o siguiente detección. En fuente seca de procedencia conocida, downsample 20:1 y ajustar DC+seno+coseno a dos ventanas de 105 ms sucesivas. Buscar 24–150 ms antes del final stock, paso 3 ms, MIDI 23–42. Antes: p; después: q distinto. Error residual de cada ajuste ≤.025; el pitch contrario deja >.12; margen a la segunda mejor solución ≥.12; energía media mínima 1e−7. Veto si ajustar adicionalmente el otro pitch reduce residual en >.004; veto conflicto misma altura (>12 ms), soporte, ambigüedad temporal y procedencia. No emitir una nota nueva ni inferir Note Off.

**23/24** cambios analíticos correctos dentro de resolución de 3 ms, pero **22/24 falsos cortes** cuando p se mantiene débil bajo q. Cero propuestas en T y abstención explícita M/S; T contiene reataques del mismo pitch, así que no hay transición p→q para rescatar. En controles de AM sin corte, fase reiniciada, glissando, dos capas fuertes y cola de eco ensayada hay 0/24 cada uno. La geometría negativa demuestra que un ajuste residual bajo no prueba que desapareció la primera fuente. No activar para ninguna salida; las pruebas sintéticas no generalizan.

## 144 — ¿Qué cambia al transponer el oscilador antes de inferir?

Cambiar solo `coarse2` del único oscilador activo del dry T5: −24→−12 (O) o −24→0 (U), conservar comandos, cabecera y resto del sintetizador. Dos renders exactos por condición; aplicar los mismos [0,14). No variar pitch de las detecciones originales ni reusar su respuesta como corrección. [Renderer oficial alfa](https://github.com/LMMS/lmms/releases/tag/v1.3.0-alpha.2) y recetas 139. Se corroboran de forma independiente las 64 alturas de los renders completos de cada intervención: rango 38–45 y 50–57, picos en bin de 0 cents de la rejilla 5c. En corte O solo pitch 45, en U solo 57.

| Caso | Motor | Altura e inicio TP/FP/FN | Nota completa TP/FP/FN |
|---|---|---:|---:|
| O | GROUPED | 27/0/1 | 27/0/1 |
| O | BP | 3/1/25 | 0/4/28 |
| O | stock277 | 0/29/28 | 0/29/28 |
| U | GROUPED | 27/0/1 | 27/0/1 |
| U | BP | 25/3/3 | 25/3/3 |
| U | stock277 | 1/29/27 | 0/30/28 |

Cambiar el registro recupera geometría de ataque y final **de forma diferente por motor**; no demuestra que la ganancia o el timbre sean irrelevantes en otras cadenas. Basic Pitch O 4 filas (2 Melodia y 2 primarias), U 29 primarias antes de censura. El detector por tramas y la reserva de candidatos de v2.77 son acotados a 45–84 en la revisión privada examinada; eso no describe todos los caminos de ese producto. Las salidas U de v2.77 están en 57 pero conservan apenas 1 ataque y 0 notas completas: habilitar representación no arregla tiempo. No reescribir los resultados T ni inferir una octava global.

## 145 — Componentes entre ceros digitales, no comandos

Para PCM mono duplicado de seno seco atestado, unir ceros internos <35 ms y exigir **≥35 ms de silencio digital a ambos lados** del componente. Abstención si toca borde, duración 105–720 ms, RMS <.001 FS o si el ajuste del 68% central hasta 140 ms no tiene un seno único (MIDI23–60, residual≤.018, margen≥.16); preservar tiempos de inicio y fin digital de la región. Es una propuesta lateral diagnóstica, no reescribir una nota stock ni deducir eventos de comando.

En 24 casos sintéticos de dos notas de misma altura y 24 de distinta altura, 48/48 límites por lote dentro de una muestra. Pero una sola nota de comando a la que se le aplica un recorte digital genera dos componentes exactos 24/24 veces; sus comandos no son identificables desde el PCM. No detectar nuevas notas con esa salida. Negativos: barrido, bombo, poliseno y procedencia no corroborada, 0 propuestas en cada grupo; AM no nula tampoco inventa nuevos ataques, pero omite el intervalo completo en los 24 casos. En **T** hay solo un hueco digital ≥35 ms dentro del recorte, los componentes llegan a los bordes y no se recupera ninguna nota. En **B**, 24 componentes no verifican el ajuste exclusivo, y la única propuesta acierta el ataque pero no el final de comando; **0 completas**. No se toca el motor ni se convierte silencio digital en verdad MIDI. B invierte la cobertura de Basic Pitch sin validar esta regla: en B, Basic Pitch sube a 16/12/13 ataques y 13/15/16 completas (frente a 5/6/23 y 0/11/28 en T). Dettato GROUPED, 19/9/10 completos; v2.77, 0/0/29. En B sí hay 27 intervalos de cero digital ≥35 ms antes de aplicar la guarda de pureza. Son recortes diferentes y no una mejora del motor.

## Transferencia

Se conservan los hashes de PCM, las recetas sin recursos privados y la comparación desglosada en el [manifiesto](ALEJANDROP-SUBBASS-EVIDENCE-142-145.json). El grave puro de T presenta reataques sin cambio de pitch; una solución nueva necesitará otra evidencia y controles independientes, no dispensar las reglas de activación. Fuera de estos recortes no se atribuyen cifras ni instrumentos a artistas comerciales. La PR #119 y el maestro privado quedan intactos.

Coste observado en los WAV: Dettato RAW/REPAIR/GROUPED exacto en 5 entradas y 1 ventana más B, 75,8–84,6 s en T/M/S/O/U según carga concurrente; Basic Pitch 0,19–0,49 s tras carga de sesión; v2.77 6–11 s. El manifiesto conserva costes concretos y las cotas del prototipo; no extrapolar la latencia.
