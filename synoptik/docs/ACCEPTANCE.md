# Matriz de aceptación 31D
Estado inicial: todas pendientes en APK. Los ensayos previos sobre vídeo son observaciones preliminares, no certificación física.

| ID | Prueba | Criterio propuesto |
|---|---|---|
| A01 | USB Android | Permiso, modo real negociado, preview, offline; registrar formatos, fps, resolución, modelo Android |
| A02 | Óptica | 10/15/20/30/40 cm y varios ángulos; registrar enfoque, píxeles del lado menor, texto legible, reflejos, muaré; 4K real preferido |
| A03 | Detector | Dataset separado de referencias, al menos 100 cuadros anotados diversos y negativos; objetivo >=95% detección correcta, IoU >=0.8, sin falso LIVE en negativos; reportar denominadores y fallos |
| A04 | Multipantalla | Dos candidatos, selección independiente, no duplicación; primero fixtures y FM-1+otra pantalla, después dos FM-1 físicos si disponibles |
| A05 | Tracking | Ocultar 3 s, mover y recuperar; marcar LOST/STALE en <=500 ms desde último cuadro válido (objetivo); recuperación <=2 s visible (objetivo); ninguna confusión silenciosa |
| A06 | Manual | Cuatro esquinas por pantalla, rectificar, guardar, recuperar al reiniciar; no depende del detector |
| A07 | Studio | Arrastrar/redimensionar individual, aspecto correcto, bloqueo LIVE, horizontal, sin superposición involuntaria, persistencia |
| A08 | Rendimiento | Medir fps efectivos, p50/p95 latencia cámara a panel (objetivo p95 <=150 ms, objetivo 25 fps; si no, aceptar solo con Jose), memoria, CPU, temperatura |
| A09 | Estabilidad | 4 h continuas en hardware final, sin crash/ANR, sin congelación LIVE silenciosa, desconexión/reconexión, background/foreground |
| A10 | Seguridad | Cero TX MIDI, cero modificación instrumentos, sin Internet necesario, no grabar audio, sin envío de imágenes |
| A11 | Release | APK instalable, versión, firma, SHA-256, tamaño, CI por commit, guía offline, fallback, depósito privado e índice según protocolo |

No inventar resultados: PASS/FAIL/BLOCKED/NOT_RUN por SHA, fecha, entorno, evidencia, responsable. Pruebas emuladas no equivalen a físicas. Fuentes privadas no subir a GitHub público; manifest sanitizado, hash y ubicación privada solo según permisos. Dictamen DOTJOS independiente; aceptación física Jose. Si dos FM-1 no llegan a tiempo, emitir limitación explícita y preparar fallback manual.
