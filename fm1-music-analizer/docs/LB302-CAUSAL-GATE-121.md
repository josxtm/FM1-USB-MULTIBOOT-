# LB302-CAUSAL-GATE-121 · el borde de comando altera el audio, pero no es el final de la cola

**Estado: PASS para QA causal en una voz LB302 de Xcalibur; SKIPPED como corrector.** Misma cadena y productor que el corte 120; no es una segunda reserva. Sin cambios de motor, configuración, firmware ni maestro.

## Hipótesis y protocolo

En la voz aislada y seca S de [A song made with only LB302](https://lmms.io/lsp/18587), ¿se puede observar una diferencia de audio causada únicamente por alargar el comando? La fuente pública acredita a Xcalibur y señala Creative Commons (by), versión no especificada. El experimento es distinto de una predicción de Note Off con audio sin referencias.

- En copia de S sin tocar el original, alargar los comandos de seis ticks +2 o +6 ticks (16,67 ms o 50 ms a 150 BPM, 48 ticks por negra). Exigir dos ticks mínimos hasta el siguiente comando. Los otros campos y el patch LB302 se conservan; 100/100 comandos del proyecto cumplen la geometría para cada brazo. Para evaluar, usar solo las 50 posiciones del intervalo congelado de 14 s.
- Dos renders LMMS 1.2.2 por brazo, 44,1 kHz f32 estéreo. Ambos pares son idénticos en PCM. Recipe y hashes en [corte 120](XCALIBUR-LB302-ISOLATED-120.md) y [manifiesto conjunto](XCALIBUR-LB302-ISOLATED-120.json).
- Detectar el primer bloque de 32 muestras con RMS de diferencia >0,01 % del pico local del render de control, en ventana desde 15 ms antes del final de comando original hasta 100 ms después del final alargado o el siguiente ataque, lo primero que ocurra. Abstenerse si un cambio anterior ya afectó la onda antes de esa ventana. El sello del bloque no es tiempo exacto de la primera muestra: el inicio del bloque puede preceder a esa muestra.
- Contraste adicional prerregistrado de cinco índices uniformemente separados (4, 14, 24, 34, 44, cero-basados); cada uno modifica un único comando por +6 ticks. Comparar prefijo acumulado, primera muestra distinta y el mismo umbral de bloque. Esto prueba la intervención sin heredar modificaciones de un comando anterior.

## Resultados

| Contraste | Diferencias localizables | Abstenciones por cambio previo | Primer bloque, mediana relativa al final original |
|---|---:|---:|---:|
| +2 ticks; todos los comandos | 36 / 50 | 14 | +3,85 ms |
| +6 ticks; todos los comandos | 28 / 50 | 22 | +3,15 ms |
| +6 ticks; un solo comando en cada uno de cinco renders | 5 / 5 | 0 | +1,70 ms |

En los cinco contrafactuales aislados, el prefijo entero previo al comando fue idéntico. La primera **muestra** que cambió ocurrió a +0,63…+4,63 ms del final original; no es la última muestra de la nota. La discrepancia temprana de un bloque de −0,50 ms en el ensayo agrupado no prueba pre-eco ni anticipación. Las diferencias que ya estaban presentes antes del borde en 14/22 casos agrupados impiden estimar de forma limpia ese evento en ese brazo. Conservar, no esconder, los casos de interacción entre comandos.

En esta voz, el cese operativo de la cola (umbral por separado en 120) llega una mediana de +107,60 ms tras el comando. El borde de intervención causal, la cola acústica operacional y MIDI Note Off son tres cosas diferentes. El hallazgo debe trasladarse como un vector de QA para que un cambio de final de audio no reescriba por defecto el comando MIDI. No mide TP/FP/FN de un transcriptor ni identifica el algoritmo de un preset; ninguna identidad stock fue modificada. No generalizar a otros patches, FX ni mezclas.

## Dependencias y reproducibilidad

LMMS [v1.2.2 fijado](https://github.com/LMMS/lmms/tree/94363be152f526edba4e884264d891f1361cf54b), NumPy y SciPy para PCM. SHA-256 del plan de intervención agrupada `8cad29e4796d9a2b9c22821751286cc3441ef2196457e175173b5ae9c40f9a94`; plan de intervención individual `0dfd07f655220707172628b1ebc9520384f58bba8d60f9abc7b0683a201945b1`. Resultados privados completos `9e6c69559dd0e26168e2b820db5cf329c2b97e75aa3fe0613b6bf272ebdc5e69` y `c85d75d183a24075b9299e09855a8523f9720dbf4acfe5d2a17a0829a8f6e73e`. Solo receta y métricas agregadas se transfieren.
