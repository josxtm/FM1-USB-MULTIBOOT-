# FARHAD-NATIVE-RETRIGGER-MERGE-161: reataque frente a nota sostenida

**Fase 14 · PASS de contraste causal en este sintetizador.** Fundir dos comandos contiguos de la misma altura cambia de forma reproducible el audio. El cambio no depende de la existencia de un nuevo instante en la rejilla y no generaliza a voces que producen PCM indistinguible.

## Protocolo

- [Farhad, progressive house drop](https://lmms.io/lsp/24637), pista TripleOscillator T de [158–160](FARHAD-PROGRESSIVE-158-160.md), CC BY de versión no especificada en la ficha. Tres portadoras verificadas en la fuente T; aquí se conservan el instrumento y sus ajustes. No se reparten audios ni datos de nota.
- Copia M: primera pareja contigua compatible de cada una de las cuatro teclas de la pista, misma altura, velocidad y demás campos, misma región. Se prolonga la primera de 24 a 48 ticks y se elimina solo la segunda. Sin cambiar el lapso total, posición de los demás comandos, EQ, nivel, sintetizador o renderizador. 128→124 comandos; 120 intactos, cuatro prolongados y cuatro ataques retirados. Los WAV conservan los mismos 1.405.440 frames a 44,1 kHz.
- Render con el AppImage alpha.2 fijado, dos procesos con configuración vacía; PCM M bit a bit idéntico. Pico por debajo de 1 FS. No normalización. El residuo RMS T/M es 0,24058 de la norma RMS de T; en los 100 ms tras el borde programado retirado, el RMS diferencial es 0,100–0,174 FS en los cuatro casos. La primera muestra distinta cae a 0,231383 s frente al primer borde de comando de 0,234375 s: no equivale a un marcador de ataque o final audible. También hay diferencias previas y posteriores; no inferir que el efecto quede confinado a un frame.
- Reprocesar T/M con los motores stock, mismos parámetros de dos hilos y captura de etapas, sin usar la rejilla en inferencia. Puntuación contra **cada** patrón congelado, altura exacta, inicio ≤50 ms y extremo ≤máx(50 ms, 20 % del gate). H1 y H2 en M se etiquetan como portadoras esperadas por configuración conservada; no se vuelven a anotar finales acústicos ni se redefine la tecla nominal. Casos fuera del WAV se separan. Los falsos reataques se contabilizan aparte: emisión de misma altura a ≤50 ms de un ataque retirado.

## Resultado de transcripción en H1 (portadora intermedia)

| Motor | T: 128 comandos, completa TP/FP/FN | M: 124 comandos, completa TP/FP/FN | Ataques retirados detectados en T | Falsos reataques en sus posiciones en M | Identidades completas intactas perdidas |
|---|---|---|---:|---:|---:|
| Dettato GROUPED | 127/0/1 | 123/0/1 | 4/4 | 0 | 0 |
| Basic Pitch | 126/91/2 | 122/88/2 | 4/4 | 0 | 0 |

Las tres etapas de Dettato conservaron los mismos resultados por identidad que GROUPED. En ambos controles el primer evento con inicio fuera del WAV se cuenta separado en RAW/REPAIR. Dettato reconoció 3/4 de los comandos alargados completos y Basic Pitch 4/4. Para ambos se conservaron las identidades completas previamente correctas entre los 120 comandos no modificados. Eso no reduce los demás falsos eventos de forma general: en M, Basic Pitch todavía tiene 88 FP en H1 y Dettato emite una percusión separada. En H2, Basic Pitch conserva 36 completas en T y M; en H0 ambos se mantienen en cero aciertos. Bajo el criterio declarado ninguno registra un nuevo ataque en las cuatro posiciones retiradas en estos ejes.

Coste M: Dettato ~139 s, pico 1.739 MiB; Basic Pitch 0,96 s observados tras arranque. Se rastrearon 312→300 descartes de mínimo de Basic Pitch, sin cambiar el límite.

No se sustituye ningún motor ni se habilita un corrector. Un método debe seguir absteniéndose si no hay forma de distinguir un nuevo comando de cambios de timbre, fase, envolvente o efectos. Esto no es una mezcla comercial, no demuestra recuperación de preset y no modifica las referencias originales.

[Manifiesto sanitizado](FARHAD-RETRIGGER-EVIDENCE-161.json) · SHA-256 e2bfa18bada7f23704d46e1f7308df3b315bc71a74f6530821d19af40b8219fa. Reproduce planes, afectación por identidades, hashes y restricciones, sin WAV, notas, pesos ni datos por evento. confidence:null / BLOCKED_FOR_SELECTION.
