# SYNOPTIK QA-REPLAY-01 — 12/12/2026

Estado: exploratorio offline, no aceptación F02/F03 ni prueba Android. Ensayo independiente de dirección; no sustituye el motor de CODEXJOS.

Ejecución local real: Python, OpenCV 4.13.0, NumPy 2.3.5, 2 hilos OpenCV. Referencia privada calibrada manualmente de vídeo anterior, vídeo privado distinto de 38.706 s, 2114 frames según OpenCV, fps medio reportado 54.617 (no asumir 59.94 constante). Muestreo por seek cada segundo 0–38. Detección SIFT sobre ancho 540 px, máscara excluye LCD; ratio .75, RANSAC 3 px, >=12 inliers y >=40% de correspondencias, cuadrilátero convexo dentro de imagen y área >400 px². Rectificación desde imagen original a preview 140x140.

Resultado: 31/39 aceptados por filtro (79.49%); 8 rechazados (16,17,21,23,25,27,32,33 s). No es accuracy: no hay anotación independiente de esquinas, negativos ni IoU. Inspección visual del mosaico: recortes reconocibles, algunos desalineados/borrosos; no certificar todos como correctos. Lado menor estimado entre 92.4 y 145.8 px, mediana 123.2 px. Mediana de procesamiento 78.8 ms en entorno local, sin decodificación/seek, ni Android ni transporte. No es latencia extremo a extremo. Prueba anterior de 13/13 no comparable por distinto muestreo y configuración.

Reproducción con archivos privados autorizados (no incluidos en repo público):
`python replay.py REFERENCIA.jpg VIDEO.mp4 DIRECTORIO_PRIVADO`
Referencia exacta SHA-256 96b277aa38ecb855f7b9ecbc24fe44a515ed10661e8b7fcfe86248f39fabb8b4; vídeo SHA-256 8e6c178788b469747c6b33ee5413224f443d8e44bbd42f5014247fabefdccd40. Coordenadas ligadas a esa referencia, no generalizar a otra sin calibración. No publicar salida contact.jpg ni vídeo; conservar privadamente. Sin archivo nuevo ZIP/APK publicado.

Recomendaciones a CODEXJOS: detectar sobre pirámide multiescala, confirmar contorno LCD, combinar tracking entre detecciones, validar oclusión propia de LCD (reconocer carcasa no prueba visibilidad), rechazar homografías inestables, anotar dataset >=100 con negativos, medir identidad multiinstancia y recuperación. No reducir umbrales solo para subir porcentaje. A CODEXJAV: fuente de vídeo local reproducible además de UVC, distinguir tiempos de captura/procesamiento/presentación y estados STALE/LOST; no bloquear GUI en detector.

Pendiente físico: USB real, resolución/fps negociados, enfoque, exposición, legibilidad y estabilidad. No requiere esperar webcam para contratos, GUI, motor, pruebas sintéticas y replay. No cerrar fases por esta prueba.
