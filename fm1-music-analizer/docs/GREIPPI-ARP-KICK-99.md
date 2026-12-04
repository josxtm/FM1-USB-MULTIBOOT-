# GREIPPI-ARP-KICK-99

04/12/2026 · External Intelligence Fase 12 · validación científica

**PASS para banco electrónico reproducible y separación causal entre soporte acústico y final de comando; no se aprueba un corrector.** Dettato detectó las 28 alturas e inicios, con o sin bombo. Los 20 finales discordantes ya estaban en RAW; REPAIR no borró ninguno de esos ataques ni cambió las identidades completas puntuadas. No generalizar a otros productores ni confundir coincidencia de ataque con fidelidad de nota completa.

## Fuentes, controles e integridad

- [LMMS v1.2.2, release oficial](https://github.com/LMMS/lmms/releases/tag/v1.2.2), revisión `94363be152f526edba4e884264d891f1361cf54b`, AppImage SHA-256 `6cdc45a0699b8cd85295c49bcac03fcce6f3d8ffd7da23d646d0cb4258869b76`. Demo *Greippi – Krem Kaakkuja (Second Flight Remix)*, [ficha archivada en el inventario LMMS](https://lmms.io/lsp/?action=show&file=6337), etiquetada **CC BY** en el `LICENSES.TXT` del paquete sin versión indicada. No se usaron ni publicaron muestras de audio de la canción. SHA-256 del MMPZ `e818772255e19d88903b7663ab9625675cdfa249b6759905c5e1410041f7eb4d`, inventario `0458303ba4168e9118dc0357e7e32b6704f3029914c5cedea92885525f0278c5`.
- Descomprimir qCompress (saltar 4 bytes, zlib). Extraer pista 8 *Triangle arp* BitInvader, notas cuyos inicios originales caen en [6912,7680) ticks, trasladar a `tick_original−6912+96`; sonido de la pista y eventos conservados, nueva sesión seca sin mixer/efectos/automatización externos. Desactivar explícitamente el generador de acordes, que añadiría notas no cubiertas por el manifiesto. No hay arpegiador activo. 132 BPM, 48 ticks/beat, 28 comandos (8 de 6 ticks, ~56,82 ms; 20 de 24 ticks, ~227,27 ms); **no** hay pares consecutivos contiguos de la misma altura. El objetivo real en este banco es la detección de notas rápidas, no la prueba específica de gates contiguos Acid. Pitch nominal `key+12` para BitInvader con base57 y sin transposición.
- Dos renders con `AppRun render arp.mmp -a -s 44100 -x 1 -o salida.wav` a 44,1 kHz float32 estéreo (Qt offscreen, audio dummy) coincidieron en 481.024 pares PCM antes del recorte. Captura seca recortada a 374.048 pares con 300 ms de cola tras la ventana de comandos. `A` es el arpegio; `K`, bombo sintético propio situado según los 16 ataques del bombo de la composición en la misma ventana; `AK=A+K`. Para K, (t) en segundos, `sin(2π*(51*t+89*.019*(1-exp(-t/.019))))*exp(-t/.052)`, fade entrada 2 ms, fade salida 15 ms, duración .29 s, escalar a pico .14 antes de aplicar la ganancia común .5. A y K se suman sin clipping antes de la conversión f32, error máximo posterior `2.24e−8`. No es el máster del remix, ni un ensayo de normalización.
- [Manifiesto agregado](GREIPPI-ARP-KICK-99.json) con huellas PCM/WAV. Plan SHA-256 `dd7023dbad07c6bc16bcf5e48e2fb16340177e0fd74bcbd69c20d20ac8ea53e4`; agregados de comparación `f3b038ed627da28fd655fa425eeb1a72b7cad2c095022f1bb4081b311b0311f8` y de soporte `9ce9b5b8cf05a590ca4ffc76981add893856c377d4b3ca385f349a81e2b9a770`. Cada motor recibió exactamente el mismo audio y las mismas referencias intactas. En K no hay comandos tonales.

## Transcripción contra comando

Dettato 2.0.1/PyTorch 2.7.1 CPU, Basic Pitch 0.4.0/ONNX Runtime 1.20.1 y motor privado v2.77 intacto. Basic Pitch con parámetros stock: umbrales de ataque .50/activación .30, mínimo 11 frames. Comparación uno a uno comprobada con `mir_eval 0.8.2`, semitono exacto, ±50 ms de inicio, final dentro de máx(50 ms,20 % de duración). Todos los eventos tonales válidos de cada WAV, incluidas esperas y cola, cuentan. Ninguna salida fuera de soporte en A/AK. Medir K solo es control de falsos eventos, no redefinición del denominador.

| Motor/etapa | Altura/inicio A TP/FP/FN | Altura/inicio AK | Completa A (F1) | Completa AK (F1) | Ganadas/perdidas completas A→AK |
|---|---:|---:|---:|---:|---:|
| Dettato RAW | 28/0/0 | 28/0/0 | 8/20/20 (28,57 %) | 8/20/20 (28,57 %) | +0 / −0 |
| Dettato REPAIR | 28/0/0 | 28/0/0 | 8/20/20 (28,57 %) | 8/20/20 (28,57 %) | +0 / −0 |
| Dettato GROUPED | 28/0/0 | 28/0/0 | 8/20/20 (28,57 %) | 8/20/20 (28,57 %) | +0 / −0 |
| Basic Pitch ONNX | 20/0/8 | 20/0/8 | 13/7/15 (54,17 %) | 15/5/13 (62,50 %) | +2 / −0 |
| v2.77 | 25/0/3 | 25/0/3 | 21/4/7 (79,25 %) | 21/4/7 (79,25 %) | +0 / −0 |

- En las ocho notas de 6 ticks: Dettato 8/8, Basic Pitch 0/8, v2.77 5/8 en inicio, sin cambios con el bombo; coincidieron estos números en nota completa. No se atribuye todavía la pérdida de Basic Pitch a su duración mínima sin trazar qué evidencia llegó al decodificador.
- Contra la referencia completa, Dettato mantiene precisión/sensibilidad 28,57/28,57 % en ambas condiciones. Basic Pitch pasa de 65,00/46,43 % a 75,00/53,57 %; el bombo altera dos finales que pasan la tolerancia, sin recuperar nuevos ataques. v2.77 mantiene 84,00/75,00 %. En K solo: 4 falsos eventos tonales Basic Pitch, 0 v2.77, Dettato **SKIPPED**. Estos resultados no extienden lo observado en bajo Momo64.
- REPAIR retuvo los 28 tokens de cada mezcla; `apply` reprodujo exactamente la salida observada. GROUPED no perdió ninguna identidad correcta antes ni después del bombo. Esto no implica que los tiempos de las salidas A/AK sean idénticos. Dos notas completas no fueron identificadas por ningún motor; ninguna se identificó por los tres. No unir resultados ni elegir el motor por un banco aislado.
- Tiempo local a 2 hilos con procesos concurrentes: Dettato ~69 s y pico 1.562 MiB; Basic Pitch ~0,47 s y 239 MiB; v2.77 ~6,6–6,7 s y 389 MiB. Medidas del proceso incluyendo carga, no latencias de un producto.

## Duración: el final de la fuente y el del comando no coinciden

Para **cada uno de los 28 comandos**, renderizar el arpegio completo F, el mismo arpegio quitando solo ese comando N y el comando aislado B. Residuo `||F−N−B||/||B||` máximo `8,64e−8`: las 28 contribuciones quedaron cualificadas, y su pico dominante en el cuerpo aislado corroboró exactamente el semitono nominal (criterio ±45 cents). En mezcla seca, tomar el pico dominante a secas había dejado cuatro ambiguos. Esto prueba atribución dentro de la sesión reproducible, no reconocimiento de fuente automático.

Tomar el RMS de Hann centrado de 10 ms del B aislado, y como final operativo el último centro por encima de −40 dB del máximo en esa nota (preservar también −35 y −50 dB). Las 20 notas de 24 ticks terminan acústicamente, según este criterio, **65,83 ms antes del comando** (mediana; −71,73 a −57,99 ms en la sensibilidad al umbral). En las ocho breves mediana **1,69 ms después**. No llamar a estos umbrales “final audible percibido” ni reemplazar la referencia de comandos.

Para las 20 largas con ataque correcto, Dettato GROUPED, en A, tiene error mediano **−112,27 ms respecto al comando y −46,44 ms respecto al borde operativo**. Con idéntico margen de 50 ms, **0/20** quedan cerca del comando y **13/20** cerca del borde operativo en A (**14/20** en AK). Persiste error acústico, además de la diferencia entre objetivos. Basic Pitch, en A, **13/20** cerca de comando y **20/20** cerca de borde operativo; v2.77 **16/20** cerca del comando y **11/20** cerca del borde operativo. Esto es acuerdo de finales para ataques previamente acertados, no F1 recalculado ni regla de selección.

## Prueba de no identificabilidad en un instrumento software renderizado

Modificar solo las 20 notas largas **en copias** del proyecto seco: original 24 ticks frente a 20, 36 o (control de cambio) 16. Conservar inicios, alturas, velocidades, demás notas y todos los parámetros de síntesis. Dos renders por condición:

| Gate largo | Pares estéreo diferentes vs. 24 | Estado |
|---|---:|---|
| 20 ticks | 0 / 481.024 | Igualdad PCM exacta |
| 36 ticks | 0 / 481.024 | Igualdad PCM exacta |
| 16 ticks | 26.454 / 481.024 | Control positivo: PCM cambia |

PCM común original/20/36 SHA-256 `4c23eb4de30a9c7dc5604dc5749904f92e80478315fc896445d13a9852293e50`. Los fines de comando de 20 y 36 ticks difieren **151,52 ms**, y sus tolerancias de nota completa no se solapan para una nota con el mismo ataque. El mismo WAV no permite recuperar inequívocamente ambos fines. En este preset, la caída a sustain cero es compatible con el silencio antes de la orden de fin; no inferir por ello que todas las voces BitInvader ni todos los sintetizadores se comporten así. Las referencias originales no se modificaron.

## Transferencia

Transferir el banco y la prueba de ambigüedad, no una política de recorte, alargamiento ni desactivación de REPAIR. Mantener `confidence:null` y `BLOCKED_FOR_SELECTION`. Un final de comando no observable solo puede confirmarse mediante datos de la fuente, y el fin operativo debe almacenarse separado. No se modifica la rama de Codex, la PR ni el maestro. No se publica audio, MIDI, perfiles ni código privado.
