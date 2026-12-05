# AlejanDrop / angry bass: admisión nativa y testigo grave (139–141)

**139: BLOCKED para el original; PASS para reproducir el control seco aislado. 140: PASS para corroboración de altura. 141: FAIL como mitigación de variabilidad.** No se evaluó ningún motor, no hay mejora de transcripción ni reserva validada para una corrección. `confidence:null` / `BLOCKED_FOR_SELECTION`.

## Procedencia, herramientas y congelación

- [angry bass, AlejanDrop](https://lmms.io/lsp/24758), proyecto House original en la plataforma de LMMS, CC BY según la ficha (variante no especificada). MMPZ SHA-256 `bab26c57456aa5e588ec95e51de0a18608761a4a8fd5305db8612e2f434696da`. No redistribuir aquí el proyecto, audio, referencias individuales ni samples.
- El proyecto se creó en **LMMS 1.3.0-alpha.2** para Windows, XML v31 y `midiclip`. Se usó el [AppImage oficial Linux x86_64 de la misma versión](https://github.com/LMMS/lmms/releases/tag/v1.3.0-alpha.2), SHA-256 verificado `7580e832b9a10041ef632ebf2d70d588f41c31be8c6c80d1f9a96d1c0871298b`. Esto no asegura identidad Windows–Linux. [Código LMMS](https://github.com/LMMS/lmms/tree/v1.3.0-alpha.2), GPL-2.0 o posterior según la información del binario. Los siete campos de sample hacen referencia a la colección del renderer y sus nombres se localizan en el paquete; ello no convierte una prueba de reproducibilidad en validación audible de cada pista.
- Extraer AppImage, `QT_QPA_PLATFORM=offscreen SDL_AUDIODRIVER=dummy HOME=<carpeta aislada> AppRun render <proyecto> -a -s 44100 -f wav -o <salida>`, dos procesos por condición. La sintaxis estable antigua `-x 1` da `Invalid option -x` en la versión alfa; se conservó el error. La receta corregida pide 44,1 kHz flotante y deja los demás ajustes por defecto de esa versión; no presume el mismo remuestreo interno ni convierte de esquema.

## 139 — Control de renderer y exactitud

| Caso | Frames estéreo | Frames distintos entre copias | Diferencia máxima | Pico máximo de ambas | Admisión |
|---|---:|---:|---:|---:|---|
| Original intacto | 1.405.440 | 1.404.128 | 0,158183 FS | 0,900000 FS | BLOCKED |
| Derivado T5 seco | 1.405.440 | 0 | 0 FS | 0,330045 FS | PASS técnico |

Ambas copias de cada caso salen con código 0, 44.100 Hz, 2 canales, float32 finito; el archivo correcto de audio no se deduce del código de salida. T5 es la pista número 5 en base cero (TripleOscillator, sin arpegiador ni generación de acordes). Para el derivado, conservar cabecera, instrumento y seis clips intactos, quitar las demás pistas y cadenas de efecto, redirigir a máster seco. Queda separado del original. Comparar SHA de `data` separado de WAV: en T5 solo cambia `PEAK` y la huella de PCM coincide; en el original cambian **PEAK y PCM**. No elegir una copia al azar ni normalizarla para forzar exactitud.

## 140 — Altura independiente del comando

Plan previo: positivo audible en un único oscilador activo senoidal, base 81 con coarse −24, sin leer resultados de reconocimiento. Predicción local `f = 440 × 2^((key−81−24)/12)`, no mapeo universal de LMMS ni MIDI. Cabecera fija 128 BPM, 4/4; [TimePos.h de la versión](https://github.com/LMMS/lmms/blob/v1.3.0-alpha.2/include/TimePos.h) fija 192 ticks por compás, 48 por negra. Los seis clips están activos, `off=0`. Extraer comandos positivos, censurar solapes y límites; exigir ≥65 ms y ≥25 Hz. Para cada candidato, ventana Hann centrada del 60% hasta 100 ms; barrer ±400 cents en pasos de 5, comprobar octavas ±1200, umbral ≥1e−4 FS, error ≤25 cents y potencia ≥3× la mejor alternativa de octava. No volver a etiquetar después de medir.

**64/64** comandos corroborados sobre PCM seco; los 64 mejores picos caen en el bin de 0 cents de la rejilla y equivalen a alturas 26–33. Eso limita la resolución y no afirma error físico de cero. No hay casos excluidos por solape, borde, duración o registro en este control. Las etiquetas temporales siguen siendo tiempos de comando: no se puntuaron comienzos/finales acústicos. El timbre es esencialmente senoidal, por lo que un requisito multiharmónico no puede presuponerse para todo dominio. No usar estos datos como prueba de nota completa, reconocimiento instrumental en mezcla ni calibración.

## 141 — Bypass causal de las cadenas

Modificar únicamente once valores `enabled=1→0` en las cadenas FX del XML original, verificar once bytes cambiados de igual longitud, reenvolver el contenedor MMPZ y repetir la receta. No cambiar clips, osciladores, ganancia ni semilla. El bypass puede alterar controladores ligados a efectos, por lo que no atribuye la variabilidad a un plugin concreto.

Resultado: **1.334.673/1.405.440 frames distintos**, diferencia máxima **0,638726 FS**, picos **2,65442 y 2,65649 FS**. El bypass no basta y además incumple headroom; queda bloqueado, no se escala ni publica audio. El control seco exacto sigue utilizable para diseño de un contraste futuro, con las limitaciones anotadas.

## Transferencia

[Manifiesto agregado](ALEJANDROP-LMMS-ALPHA-EVIDENCE-139-141.json): hashes de planes, instrumentos de QA, CLI y PCM. Solo datos agregados y recetas. Para una prueba futura, congelar método, alcance, casos y criterios antes de inferir; no convertir render de síntesis ni proyecto derivado en audio comercial o en un porcentaje global. No se toca Codex ni el maestro.
