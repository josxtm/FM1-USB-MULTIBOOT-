# H01 — referencia medida y puerta de paridad

2026-12-13. Referencia privada del propietario: grabación de pantalla, 510×732, 1083 frames, 30 fps, 36.1 s; audio 36.081678 s. No se publica el vídeo ni audio. El contenido visual ocupa aproximadamente x64–447; lienzo de comparación 384×525 a partir de y64, excluyendo interfaz externa y atribución. No es copia de fuente ni del audio.

## Evidencia temporal

Se decodificaron todos los frames con OpenCV. Umbral de luminancia >160 en región de título x110:401/y94:131, similitud coseno con nueve plantillas del propio vídeo, ventana estable de siete frames y puntuación >0.6. Son primeros frames de clasificación estable, no onset de audio ni inicio de transición. Incertidumbre adicional por fundidos.

| Estado | Frame | segundos |
|---|---:|---:|
| Unison | 0 | 0.000 |
| Am | 172 | 5.733 |
| Am(maj7) | 277 | 9.233 |
| Am7 | 382 | 12.733 |
| Am6 | 487 | 16.233 |
| Fmaj7 | 607 | 20.233 |
| E7sus4 | 727 | 24.233 |
| E7 | 832 | 27.733 |
| Am9 | 967 | 32.233 |
| reinicio Unison | 1074 | 35.800 |

A 7 s, centros brillantes x197:207: y212,226,249,267,280,303,335,389. A3=57 en y281 y separación aproximada 4.55 px/semitono: inferencia C5,A4,E4,C4,A3,E3,A2,A1. Se corrige el registro superior, Fmaj7 y bajos E7. Marcadores superpuestos se infieren del acorde, colores y teclado; no son MIDI extraído. Se ajusta playhead a x138 relativo, teclado 27 teclas blancas E1–C5, escalado uniforme 384×525 y ciclo 35.8 s. Interpolación de 0.65 s, colores, velocidad horizontal, audio sintético y tiempos internos siguen siendo candidatos.

## Protocolo de aceptación PREDECLARADO (no ejecutado)
- 25 puntos: secuencia de etiquetas, duración de ciclo y tiempos (diferencia absoluta <=1 frame de referencia por evento para pasar).
- 25 puntos: concordancia de posiciones y colores de ocho voces a 30 muestras/s, tolerancia 2 px normalizados y error cromático DeltaE00 <=5; correspondencia por identidad, incluyendo unísono y solapamientos.
- 20 puntos: teclado, notas activas y geometría (coincidencia exacta de teclas, error <=2 px).
- 15 puntos: composición (encabezado, posición fija, guías, progresos, bounding boxes <=2 px; texto de marca propio excluido).
- 15 puntos: comportamiento temporal, transiciones y bucle (trayectorias, seek, pausa y reinicio; desviación <=1 frame, sin saltos no previstos).
Cada componente aporta peso por fracción de comprobaciones válidas; no eliminar fallos ni muestras no observables del denominador sin declarar cobertura. Requiere >=99/100 y sin fallos críticos de bloqueo, notas/etiquetas o sincronía. El audio requiere evaluación separada de afinación, eventos, latencia y timbre; no afirmar paridad de sonido ni comportamiento interactivo no observable en el vídeo. Capturar APK en teléfono y tablet, render a resolución normalizada, comparar logs de reloj, frame timestamps y estado; objetivo 60 FPS medido aparte. Fuente de referencia privada, no adjuntar a GitHub.
