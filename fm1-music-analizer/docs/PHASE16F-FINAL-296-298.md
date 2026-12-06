# Fase 16F · Comparación final de altura y ataque

**Encargo finito cerrado.** Tres cortes, dos mecanismos y un prototipo ejecutable. Ninguna mejora se activa. `confidence:null` / `BLOCKED_FOR_SELECTION`. El objetivo de esta fase fue medir ganancias pequeñas, no certificar el 95 %. [16D se cerró con bloqueos](PHASE16D-CLOSURE.md); el aprendiz queda `DEFERRED_INSUFFICIENT_REFERENCES`.

## 296 · Banco congelado y baselines

Se repitieron inferencias en CPU x86-64 sobre dos composiciones ya usadas y un negativo registrado. No son reservas independientes. No se usaron stems originales, referencias, estados donantes ni etiquetas en la inferencia. Las emisiones se sellaron antes de leer las referencias en el evaluador. Se conservó la misma entrada original para los baselines y se separaron explícitamente las vistas derivadas.

| Banco | Ámbito | WAV y referencia |
|---|---|---|
| Tectonic | 174 identidades de comando tonal de pistas 7, 8 y 9; guardas históricas de 0,5 s en ataques y 0,1 s al final de las referencias. No es una anotación exhaustiva de la mezcla. | [Receta y manifiesto 230](TECTONIC-COMMON-230.md); SHA en evidencia. |
| Neon Skyline | 123 comandos tonales; kit nativo sin muestras. Percusión emitida por Dettato contabilizada aparte, no convertida en atribución confirmada. | [Realización 66](NEON-SKYLINE-RENDER-REPRODUCTION.md); SHA en evidencia. |
| Caesium, solo bombo | Control histórico del corte 285: no hay instrumento tonal en la rama; no se juzga la precisión de percusión. | [Origen](CAESIUM-KICK-INTERVENTION-285.md); SHA en evidencia. |

Emparejamiento uno a uno por cardinalidad máxima; altura igual y ataque dentro de ±50 ms, redondeo de diferencia a 0,1 ms. Nota completa exige además final dentro de máx(50 ms, 20 % de la duración de comando). Referencias de comando, no medidas de final audible. Se excluyen eventos fuera de WAV; en Tectonic se aplican además las guardas documentadas y exclusión de emisiones que solo coinciden con referencias fuera de alcance. Las falsas son no emparejadas dentro del ámbito anotado bajo este criterio, **no FP de toda la mezcla**. Se computaron identidades que aparecen o desaparecen en emparejamientos máximos; no se declara una ganancia por desempate.

## 297–298 · Un prototipo, dos mecanismos evaluados por separado

**A, 297 · Cambiar origen temporal de las ventanas.** Añadir exclusivamente prefijos silenciosos de 0,247 y 0,613 s, redondeados a muestras de 22.050 Hz. Inferir las dos vistas y deshacer los desplazamientos en sus tiempos. La señal en la región original no se modifica. Hipótesis: un ataque omitido por su posición respecto a la segmentación puede reaparecer de modo estable al cambiar el contexto de ventana. Registro MIDI 28–84. No se cambia globalmente la sensibilidad ni se altera la procedencia de las máscaras.

**B, 298 · Reducir competencia espectral para bajo.** Dos Butterworth paso bajo de orden 4, fase cero, 320 y 520 Hz sobre la mezcla mono, sin normalización de amplitud, registro MIDI 28–48. Hipótesis: parte de la competencia aguda impide detectar bajo y al reducirla reaparece información complementaria. No es NMF, separación con stems, un nuevo clasificador ni una verdad de fuente; distinto del corte 95, que manipulaba un componente de bombo conocido.

Ambos: par recíproco único a la misma altura, inicios ≤35 ms y finales ≤75 ms entre vistas, posición media temporal, margen de 0,5 s del archivo. Soporte de la mezcla sin modificar: máximo de onset ≥0,20 en ±45 ms y mediana de trama ≥0,20 en los primeros 100 ms disponibles, ≥4 tramas. Abstenerse si hay un evento de la misma altura a ≤100 ms en inicio o con >20 ms de solape, ya sea de baseline o entre propuestas nuevas. No se borra, mueve ni reemplaza ningún evento stock. La regla no confunde concordancia multivista o puntuación neuronal con confianza calibrada. Los parámetros no se ajustaron en función de las etiquetas y A/B nunca se unieron.

[Implementación y pruebas](phase16f/README.md): 8 controles de reglas y repetición con igualdad de emisiones, propuestas, abstenciones y hashes del PCM. License y dependencias según distribución de [Basic Pitch](https://github.com/spotify/basic-pitch) y [Dettato](https://github.com/kobimusic/dettato); no se incluyen pesos ni entradas privadas. Basic Pitch 0.4.0, ONNX Runtime 1.20.1, CPU dos hilos internos y uno externo, remuestreo fijo polifásico y decodificador 0,5/0,3/11 tramas; Dettato 2.0.1/Torch 2.7.1+cpu, API de transcripción original, sin alterar pesos, kit separado. Ambos con recursos locales y sin accesos de socket Python en la inferencia. No convalida instalación offline completa.

## Resultados comparativos

| Banco y salida | Ataque TP / FP / FN | Prec. / sens. / F1 | Completa TP / FP / FN | Prec. / sens. / F1 |
|---|---:|---|---:|---|
| Tectonic: Basic Pitch | 143 / 20 / 31 | 87,73 % / 82,18 % / 84,87 % | 104 / 59 / 70 | 63,80 % / 59,77 % / 61,72 % |
| Tectonic: Dettato | 144 / 16 / 30 | 90,00 % / 82,76 % / 86,23 % | 144 / 16 / 30 | 90,00 % / 82,76 % / 86,23 % |
| Tectonic: Basic Pitch + A | 144 / 20 / 30 | 87,80 % / 82,76 % / 85,21 % | 104 / 60 / 70 | 63,41 % / 59,77 % / 61,54 % |
| Tectonic: Basic Pitch + B | 143 / 20 / 31 | 87,73 % / 82,18 % / 84,87 % | 104 / 59 / 70 | 63,80 % / 59,77 % / 61,72 % |
| Neon Skyline: Basic Pitch | 88 / 58 / 35 | 60,27 % / 71,54 % / 65,43 % | 30 / 116 / 93 | 20,55 % / 24,39 % / 22,30 % |
| Neon Skyline: Dettato | 115 / 0 / 8 | 100,00 % / 93,50 % / 96,64 % | 104 / 11 / 19 | 90,43 % / 84,55 % / 87,39 % |
| Neon Skyline: Basic Pitch + A | 88 / 60 / 35 | 59,46 % / 71,54 % / 64,94 % | 30 / 118 / 93 | 20,27 % / 24,39 % / 22,14 % |
| Neon Skyline: Basic Pitch + B | 88 / 58 / 35 | 60,27 % / 71,54 % / 65,43 % | 30 / 116 / 93 | 20,55 % / 24,39 % / 22,30 % |

**A se rechaza para integración.** En Tectonic recupera **un ataque confirmado por comando**, sin perder los 143 emparejamientos de ataque anteriores. Ese ataque ya tenía una emisión de Dettato dentro de tolerancia; no es una omisión común resuelta. La duración de la adición no empareja y suma un no emparejado en nota completa (FP 59→60). En Neon Skyline añade dos no emparejados de ataque y nota completa, sin recuperar ninguno. Cero identidades previamente emparejadas perdidas en ambos. Es una ganancia puntual de sensibilidad en un banco a cambio de errores; no se publica como mejora operativa.

**B no aporta corrección.** Cero propuestas. Muestra que reducir banda cambia mucho las emisiones de las vistas (Tectonic 110 y 141 frente a 173 stock), pero no proporcionó un alta nueva al pasar las mismas guardas. No se repite ajustando umbrales sobre estos resultados.

**Abstenciones**: candidatas de la primera vista rechazadas por pareja no única / conflicto con baseline / falta de soporte original. A: 22/127/0 en Tectonic, 23/112/0 en Neon. B: 6/43/1 en Tectonic, 15/64/0 en Neon. No hubo colisiones finales entre propuestas en los bancos; sí se verificaron en QA. En el bombo aislado, Basic Pitch emitió cero notas en las cinco vistas; no hubo oportunidades, así que no se cuenta como recuperación. Referencia Dettato **archivada** del 285 en ese control: seis emisiones de kit, cero tonales, idéntico WAV y pesos verificados. El control de identidad de archivo detuvo la rama Dettato nueva antes de inferir el bombo; no se declara que esa inferencia se haya repetido en 16F. Dettato emitió un evento de kit en Tectonic y ocho en Neon; no se ocultan ni se les asigna verdad tonal. En Neon esos ocho son emisiones de kit no respaldadas por una pista de percusión real.

| Banco | BP stock, s | A adicional, s | B adicional, s | Máximo BP, KiB | Stock Dettato, s | Pico Dettato, KiB |
|---|---:|---:|---:|---:|---:|---:|
| Tectonic | 0.331 | 0.472 | 0.509 | 363448 | 72.238 | 1583132 |
| Neon Skyline | 0.456 | 0.897 | 1.004 | 669720 | 140.081 | 1942380 |
| Caesium kick only | 0.084 | 0.260 | 0.201 | 670104 | 35.404 | 1574012 |

Picos de RSS de proceso acumulados hasta cada medición, no costes exclusivos; no comparativa en Pi 4. Tiempo de BP no incluye carga inicial; A/B incluyen dos inferencias y guardas. Dettato de Caesium: tiempo y RSS de la ejecución archivada. Python 3.12.16; NumPy 2.2.6; SciPy 1.17.0; CPU x86-64. [Evidencia agregada, SHA-256 `5abd7062c3a78233e0e579872dfbaa1045da5911cb59c36b934e71dbf8277cd3`](PHASE16F-EVIDENCE-296-298.json) (sin predicciones individuales). Regresiones y negativos preservados. Rollback no aplica: código exclusivamente experimental y sin cambios en producción.

## Transferencia y recomendación

**Implementar ahora:** nada en producción. **Reproducir:** el banco común y los ocho QA de propuesta aislada si son útiles en futuras auditorías. **No incorporar:** corrección A o filtro B. **Bloqueado:** confianza y entrenamiento.

Para la siguiente orden, usar **Dettato como primera referencia de alturas y ataques en estos dos bancos**, donde superó a Basic Pitch en F1 de ataque y nota completa, y conservar Basic Pitch como comparación de diagnóstico. Priorizar una lista pequeña de omisiones de **ambos** motores con referencia ya congelada, en vez de sumar sus emisiones o extender la búsqueda de datasets. No extrapolar a canciones comerciales. Sin modificaciones de Codex, PR #119, maestro privado ni PRACTICE. No se inicia otra fase.
