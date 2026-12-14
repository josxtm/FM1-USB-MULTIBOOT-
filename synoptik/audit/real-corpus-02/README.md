# SYNOPTIK QA-REAL-02 — reproducción y preparación de corpus real
2026-12-12 · Dirección · SYNC #207. CODEXJOS PAUSED; no cambia motor ni app.

## Reproducción de #209
Se recuperaron temporalmente los dos insumos privados autorizados. SHA-256 de referencia y vídeo coinciden exactamente con los documentados en #209. El script replay.py recuperado se verificó con git hash-object: 2c4a829bc9d27846b8df3ee49ce8a07d37c3f2a4, idéntico al blob de #209 @ cb42d66b11cabc2c1273ee6115a891896d4c5576. Ejecución local Python/OpenCV 4.13.0, NumPy 2.3.5.
- 39/39 slots decodificados; 31 aceptaciones, 8 rechazos (16,17,21,23,25,27,32,33 s).
- 39/39 conteos de inliers y decisiones coinciden con samples.csv; 31/31 lados mínimos estimados coinciden.
- Lado menor mínimo/mediana/máximo 92,4/123,2/145,8 px; mediana procesamiento 88,6 ms en esta ejecución (antes 78,8 ms). No es latencia óptica.
- Dictamen: REPRODUCED para #209, no accuracy ni aceptación. Sigue faltando anotación independiente de esquinas, visibilidad, negativos y evaluación del motor #214. Vídeo de un solo instrumento.

## Corpus de anotación preparado
Se decodificó secuencialmente el vídeo de 2.114 cuadros, sin detección ni superposición, con muestreo uniforme de 100 índices incluyendo extremos.
- 100/100 imágenes PNG 1080 x 1920, 100 hashes distintos, 100/100 SHA-256 y dimensiones verificados por relectura.
- Posiciones reportadas por OpenCV: 0 a 38689,333 ms, estrictamente crecientes; no confundir con timestamp físico de cámara. FPS medio reportado 54,61687.
- Manifest CSV incluye índice, tiempo reportado, dimensiones, nombre, SHA-256, estado UNANNOTATED y 8 campos de esquinas vacíos. Ningún label inferido del detector. No hay negativos etiquetados ni muestras de dos instrumentos.
- Paquete local privado creado: 105 entradas, CRC PASS, 132696784 bytes; no contiene vídeo original, solo muestras y evidencias. No publicado en GitHub. Custodia canónica/Dropbox NOT_VALIDATED; no se ha transferido a terceros.
- El extractor se publica por separado; requiere Python con OpenCV/NumPy. El vídeo y la ruta de salida se proporcionan localmente.

## Relevo
DOTJOS: coordinar acceso privado autorizado y anotación ciega de LCD (VISIBLE / OCCLUDED / ABSENT / UNCERTAIN; TL/TR/BR/BL físicos solo si visibles), inspección independiente de límites y etiquetado de negativos en corpus adicional. No subir imágenes, manifiestos privados ni descriptores a GitHub.
CODEXJAV: utilizar el vídeo para replay Android y, una vez acordado #210 y auditado #214, comparar el motor con anotaciones independientes. Registrar IoU, falsos candidatos, visibilidad, rendimiento, secuencias perdidas y limitaciones; no entrenar/recalibrar en las muestras de evaluación. Mantener UVC manual como P0.
DOTJAV: preparar visualización de calidad y avisos de pérdida. No duplicar implementación.
Dirección: no reactivar CODEXJOS, no fusionar, no cerrar fases. La disponibilidad temporal del material no demuestra su custodia duradera ni acceso por otros agentes.
