# BP-SHORT-BOUNDED-SUPPORT-162: evidencia de los dos bordes de una nota corta

**Fase 14 · FAIL como recuperación.** Quedó intacto el mínimo de duración de Basic Pitch. El contraste separa una señal breve de una sostenida en casos sencillos, pero una envolvente de efecto puede producir el mismo residuo. No se convierte ningún rechazo en una salida musical.

## Hipótesis y protocolo

Entradas: PCM de procedencia aislada, candidato real de la etapa de descarte (altura, inicio, final), notas stock simultáneas. Salida de diagnóstico: evidencia de apoyo acotado o abstención, no inferencia de comando MIDI. No se utiliza la referencia en la decisión, no se alarga el intervalo ni se modifica el motor.

1. Rechazar si hay nota stock de igual altura en el intervalo o con margen de 35 ms, menos de tres ciclos posibles, frecuencia fuera de p26–81 o duración fuera de 52–125 ms. Conservar 72 ms de señal antes y después; abstenerse en bordes. Exigir RMS de al menos 0,0008 FS dentro.
2. Considerar hasta dos notas vecinas de otra altura que cubran al menos el 40 % del candidato. Si su fundamental o los cuatro primeros armónicos caen a ≤36 cents de la fundamental que se intenta recuperar, etiquetar procedencia compartida, no separar por fuerza.
3. En PCM mono a 8 kHz, ajustar modelos anidados: otros tonos solamente, más el candidato sostenido, y más el candidato acotado. Este último usa una rampa de 8 ms de entrada y salida. Evaluar en bloques alternos de 5 ms no utilizados por el ajuste y una rejilla de −18/0/+18 cents, con tres armónicos. Matriz mal condicionada >100 implica abstención.
4. Exigir una mejora del residuo total ≥0,28 frente al modelo sin candidato, ≥0,45 dentro del intervalo, y ≥0,10 del residuo original frente al modelo sostenido. Fundamental ≥0,0012 FS. Ninguno de estos índices es una probabilidad.

## Controles reproducibles y alcance musical

Los ensayos procedurales incluyen 24 realizaciones por familia, semilla 162613, fronteras conocidas por construcción para medir la cobertura de la regla, no propuestas de motor. **72/72** verdaderos apoyos acotados de tres familias (seco, tono competidor no armónico, envolvente con AM). Pero **48/120** falsos apoyos de nota: 24 ecos cuyo primer evento queda fuera de la grabación observada y 24 notas sostenidas con cambios de ganancia que revela temporalmente la portadora. El control de eco y la nota breve imprimen exactamente el mismo PCM corto. Las notas sostenidas sin ese cambio, el candidato que trunca una nota más larga y el solapamiento armónico se rechazaron. No usar la forma temporal visible como prueba suficiente de que hubo otro comando.

En los WAV congelados [Farhad T y M](FARHAD-RETRIGGER-MERGE-161.md), **cero propuestas**, por lo que todas las métricas por eje se mantienen:

| Caso | Descartes observados | Menos de 52 ms | 52–125 ms | Más de 125 ms | Propuestas |
|---|---:|---:|---:|---:|---:|
| T | 312 | 285 (260 de un solo frame) | 24 | 3 | 0 |
| M | 300 | 271 (249 de un solo frame) | 25 | 4 | 0 |

Dentro del intervalo de la prueba, en T hay 10 conflictos de propiedad armónica, ocho solapes con nota stock y seis sin evidencia suficiente; en M, nueve, ocho y siete, más un caso sin ciclos suficientes. No se afirma que los cientos de descartes sean notas genuinas. Se conserva la reserva externa para otro método. La captura conocida de Farhad aporta controles diagnósticos, no aprobación automática, ni equivalencia de extremo audible con Note Off.

[Manifiesto sanitizado](BP-SHORT-BOUNDED-SUPPORT-EVIDENCE-162.json) · SHA-256 472911b16a65855a02941c22b79ee9523c3417da41655d97c14fcc6ebfc07d10. Dependencias, licencias, parámetros, SHA de vectores f32le, métricas e identidades. Sin WAV, eventos detallados, código privado, pesos ni cambios en PR #119. confidence:null / BLOCKED_FOR_SELECTION.
