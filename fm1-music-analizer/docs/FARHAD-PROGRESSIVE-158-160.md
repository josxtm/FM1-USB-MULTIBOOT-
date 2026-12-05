# FARHAD-PROGRESSIVE-158–160: un comando, tres portadoras

**Fase 14 · PASS de banco y diagnóstico · no se activa una corrección.** Dettato obtuvo 127 de 128 notas completas, sin falsas **en el eje de la portadora intermedia** de esta pista aislada. En la tecla programada y la portadora grave sus puntuaciones fueron distintas. Un 99,61 % de F1 en ese eje no significa 99,61 % de transcripción de la producción ni del analizador.

## Captura y separación física

- [Farhad, progressive house drop](https://lmms.io/lsp/24637), licencia CC BY según ficha sin edición. [Admisión T](FARHAD-PROGRESSIVE-RENDER-ADMISSION-157.md), no usar F/Z. Reconstruido desde fuente y verificado PCM 120635fe326890f0e4edd727c33592fc9f605fc02f72042170606d15ad95390f. Ambos motores reciben los mismos 1.405.440 frames a 44,1 kHz; se archivan hashes de PCM estéreo y de entrada mono remuestreada por modelo. Sin cambio de ganancia o recorte, con colas del render.
- TripleOscillator en mezcla: tres osciladores de la pista, base 69 y afinaciones gruesas **0, −12, −24** semitonos; los finos pueden diferir por canal. Ver [modo SignalMix](https://github.com/LMMS/lmms/blob/4e677cb6c6ab7ac8bec221097053753c1eb273e3/include/Oscillator.h#L69-L78) y [afinación del plugin](https://github.com/LMMS/lmms/blob/4e677cb6c6ab7ac8bec221097053753c1eb273e3/plugins/TripleOscillator/TripleOscillator.cpp#L174-L191). Control causal 160: renderizar el mismo proyecto en tres brazos, un oscilador activo en cada uno (poner a cero solo los otros dos volúmenes), dos ejecuciones independientes por brazo, EQ y todos los comandos intactos. PCM repetible en los tres.
- En cada comando, corroborar cada portadora por canal en dos ventanas Hann no solapadas de 85 ms a 28 % y 72 % del gate, buscando ±75 cents a pasos de 5. Exigir amplitud ≥0,002 FS, centro ±35 cents y al menos el doble de la línea a media frecuencia en la toma aislada, más línea ≥0,001 FS en T. Pasan **128/128 en cada una**. La suma de los tres controles se parece estrechamente a T, pero no es idéntica (residuo RMS 1,21e−5 FS). No deducir tres comandos simultáneos ni un preset a partir de ese sonido.
- Se puntúan por separado tres ejes: H0 nominal p50–57, H1 intermedia p38–45 y H2 grave p26–33. Los tiempos se toman del comando conservado (24 ticks = 234,375 ms); no certifican el extremo audible. Se puntúa altura exacta, inicio ≤50 ms y extremo ≤máx(50 ms, 20 % del gate) mediante asignación 1:1, sin desplazar referencias a posteriori. Una emisión en otra portadora acústica figura fuera del objetivo de ese eje, no “pisada inexistente” en todos los análisis.

## Stock en una cadena nueva

| Eje | Dettato GROUPED, inicio | Dettato GROUPED, completa | Basic Pitch, inicio | Basic Pitch, completa |
|---|---|---|---|---|
| H0, nominal | 0/127/128 | 0/127/128 | 0/217/128 | 0/217/128 |
| H1, intermedia | **127/0/1** | **127/0/1** | 128/89/0 | 126/91/2 |
| H2, grave | 0/127/128 | 0/127/128 | 43/174/85 | 36/181/92 |

Tripletas: TP/FP/FN dentro del WAV. Dettato RAW/REPAIR coincide en identidades puntuadas con GROUPED; una emisión inicial fuera de WAV queda excluida y se mantiene aparte. No implica extremos numéricamente idénticos entre etapas. Dettato también emitió **una percusión** en la pista tonal, informada aparte. CPU de dos hilos, Dettato v2.0.1 Torch 2.7.1+cpu aprox. 139 s y 1.723 MiB de pico; Basic Pitch 0.4.0 ONNX 1.20.1 aprox. 0,79 s tras arranque en este proceso. v2.77 y fusión SKIPPED para este contraste.

Basic Pitch registró 312 descartes del filtro de mínimo de la etapa observada, 32 con pitch menor de 33. Al puntuarlos después, 60 inicios de H0 y 22 de H2 omitidos tienen un descarte cercano de su misma altura; H1 tiene 4 coincidencias, todas con inicio stock ya correcto. Los conteos son oportunidades de diagnóstico, no nuevos aciertos ni permiso para bajar el umbral. El carril Dettato de voz 1 no presenta máximos locales entre 0,12 y 0,25 en T: **cero oportunidades para el puente 156**, no una validación positiva de ese corrector.

## 159: contraste de ancla armónica independiente

Probar antes/después de un pico real dos ventanas por lado, 112 ms a 8 kHz, ajustar los tres primeros armónicos ponderados por Hann y contrastar otras alturas y octavas (tres afinaciones ±20/0 cents). Exigir ausencia de soporte previo >0,28, ajuste posterior ≥0,60, fundamental con fracción ≥0,20 y ventaja frente a alternativas ≥0,14. Comprobar predicción de fase de la fundamental entre ventanas (residual ≤0,8 rad). Si no hay procedencia aislada o soporte suficiente, abstenerse. Nunca generar tiempos de referencia ni Note Off a partir de esa prueba.

**FAIL como ancla de nueva nota.** 72/72 positivos básicos en tres familias de control, pero **0/24 reataques genuinos de la misma altura**, y 48/120 aceptaciones incorrectas en el resto: 24 ecos cuyo primer evento queda fuera de lo observable y 24 cambios de timbre de un comando grave sostenido. El corte observado de un eco puede compartir PCM con un ataque nuevo. En los cuatro WAV de Nifty del diagnóstico anterior se abstiene por falta de apoyo posterior. En Farhad no se cambia ninguna emisión del stock; la reserva no se usa para ajustar o aprobar la regla. No hay probabilidades calibradas; confidence:null / BLOCKED_FOR_SELECTION.

[Manifiesto sanitizado](FARHAD-PROGRESSIVE-EVIDENCE-158-160.json) · SHA-256 f562fbdb781084a180b25c95cd099584f9a3007054521359c74d40374f4050ea. Recetas, parámetros, métricas e identidades agregadas. Sin publicar proyectos, notas individuales, código privado, WAV, mapas ni pesos.
