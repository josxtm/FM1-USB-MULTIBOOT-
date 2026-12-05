# NIFTY-PRE-RAW-ONSET-154–156: por qué desaparece el ataque y qué lo recupera en el laboratorio

**Fase 14. PASS del mecanismo en casos conocidos, selección BLOCKED.** El detector conserva un máximo de ataque p35 en la grabación comprimida, pero cae por debajo del umbral. En un brazo, elevar ese máximo aisladamente solo genera un fragmento de 20 ms. Corregir también una celda del comienzo del cuerpo permite reconstruir la nota con evidencia de la propia grabación comprimida, sin trasplantar el vector del render seco.

## Datos y política de prueba

- [NiftySardine 148](NIFTY-COMPRESS-CYCLE-148-150.md) y [localización 151](NIFTY-COMPRESS-LOCALITY-151.md), mismo proyecto aislado, misma voz ZynAddSubFx, licencia CC BY según ficha sin edición. D0 sin inserto y C0 con inserto solo en alrededores conservan p35. B0 con inserto en todo el corte y L0 solo cerca de p35 la pierden. Son cuatro condiciones de un ejemplo conocido, no cuatro productores ni una reserva. El máximo a inspeccionar se elige a ≤60 ms de una detección RAW de D0, no de un comando. Ese anclaje de laboratorio no es un detector independiente.
- Dettato v2.0.1, PyTorch 2.7.1+cpu de dos hilos, mapas nativos de dos voces y pasos de 20 ms, PCM exacto a 16 kHz SoXR. Se reprodujeron RAW y REPAIR anteriores antes de modificar copias. Umbrales stock: ataque 0,25/0,30 por voz, cuerpo 0,40, final 0,30, dos frames bajos cortan el cuerpo y NMS de ataque de tres frames. No se modifican esos umbrales, el agrupador, salida productiva ni maestro.
- Puntuación posterior: cinco comandos completos con altura corroborada, inicio ±50 ms y extremo ±máx(50 ms, 20 % del gate). No se emplean en la intervención ni certifican bordes audibles. Se mantienen los recuentos de salidas fuera del WAV y comandadas censuradas.

## 154: variar una sola celda de ataque

| Brazo | Máximo de la voz 1 | Resultado stock para la identidad |
|---|---:|---|
| D0 | 0,4097 | Presente |
| C0 | 0,4029 | Presente |
| B0 | 0,1717 | Ausente |
| L0 | 0,2192 | Ausente |

El máximo ya está en la misma celda de 20 ms en los cuatro casos. En B0, un solo cambio de ataque genera 20 ms de RAW: los frames posteriores quedan por debajo de 0,40 antes de un cuerpo que vuelve a estar activo. En L0, el ataque solo ya permite 1,210 s de RAW con evidencia original del cuerpo. La voz 2 tiene un máximo inferior a 0,001, no una corroboración: forzarla genera un fragmento artificial de 20 ms y también puede mover el final de una vecina en REPAIR. No convertir una sensibilidad del reparador en aprobación musical.

## 155: evidencia independiente de periodicidad por signo

Normalizar solo a signo conserva una parte de la estructura periódica bajo ganancia positiva, salvo degradación de muestreo/ruido. Se probaron 48 puntos de fase en cuatro ciclos, 5 afinaciones entre −25 y +25 cents, similitud a uno y dos periodos ≥0,72 y separación ≥0,12 respecto al medio periodo. Ventanas a pasos de 5 ms, 115 ms sin soporte antes y 180 ms de soporte estable después, RMS mínimo 0,001 FS, ataque compatible a ±48 ms. No altera audio ni acepta captura sin procedencia aislada declarada.

**FAIL como test de nueva nota.** 72/72 positivos procedurales por tiempo (24 cada uno: desde silencio, con ganancia dinámica positiva y con cambio de altura). Frente a 144 negativos, activa en 48: 24 ecos cuyo inicio anterior queda fuera de lo observado y 24 cambios de timbre de una nota sostenida que exponen su octava. El par de eco/reimpresión comparte PCM exactamente. No activa ante ganancia sola o el otro control de cambio de forma; cuando la procedencia no está verificada se abstiene. En D0, B0, C0 y L0 devuelve “sin transición única”; no ofrece ancla para 156. Semilla 155621; 216 pruebas en aproximadamente 3,38 s, sin cómputo de un transcriptor. La periodicidad observable no certifica una nueva orden musical.

## 156: puente mínimo de cuerpo, receptor sin donante

1. Solo voz 1 y máximo local en [0,12, 0,25). El valor de cuerpo en el ataque debe ser ≥0,32. Admitir como máximo tres frames bajos inmediatos, todos ≥0,32, seguidos de cuatro altos consecutivos; abstenerse si hay un final ≥0,30 en la zona de resguardo.
2. En la copia, poner el ataque apenas sobre su umbral y elegir una sola celda baja cuyo paso apenas sobre 0,40 rompa todas las parejas bajas consecutivas. Si no se puede con una celda, abstenerse. Mantener todos los demás valores exactos. Reaplicar la decodificación stock, exigir un único evento nuevo a la altura esperada y ningún cambio de eventos RAW existentes. Cuerpo provisional mínimo 180 ms y apoyo dentro del WAV.
3. Volver a calcular las 769 características del candidato desde los mapas y las características ocultas **no alterados** del WAV receptor. Se conserva la puntuación del máximo original, no la que se inyectó en la copia. Las filas de evidencia de los demás eventos permanecen idénticas. Ejecutar REPAIR stock. En control separado, probar el valor del umbral como puntuación para comprobar si influye. No ejecutar GROUPED en el contrafactual.

| Caso orientado | Intervención | RAW notas completas TP/FP/FN | REPAIR notas completas TP/FP/FN | Identidades completas REPAIR ganadas/perdidas |
|---|---|---|---|---|
| B0 | Stock | 3/0/2 | 3/0/2 | 0/0 |
| B0 | Solo ataque | 3/1/2 | 3/1/2 | 0/0 |
| B0 | Ataque + una celda de cuerpo | **4/0/1** | **4/0/1** | **+1/−0** |
| L0 | Stock | 3/0/2 | 3/0/2 | 0/0 |
| L0 | Solo ataque | **4/0/1** | **4/0/1** | **+1/−0** |
| L0 | Puente | Se abstiene: sin valle compatible | No ejecutado | No aplica |

Los dos rescates corresponden a **la misma identidad musical en dos condiciones**, no dos notas distintas ni productores independientes. En B0 el ataque solo sí suma un comienzo RAW correcto, pero no la nota completa; tras REPAIR no gana ningún ataque y añade una falsa. Con el puente, el ataque y nota completa quedan correctos según la referencia de comando. Ni en B0 ni en L0 se pierde una identidad previa que contaba en esa métrica, pero sí cambian tiempos de otros eventos; por eso no se sustituye la salida entera. Se registran cuarentenas (en L0, de dos a una de REPAIR por un extremo vecino que vuelve a quedar dentro del WAV, aunque ese comando cortado sigue censurado). Tiempo de la auditoría con reejecución del motor: ~88 s por WAV de 16 s, pico 1.575–1.582 MiB.

En B0 las dos celdas bastaron para una propuesta RAW de 1,207 s. REPAIR conservó la nota con la evidencia de B0, retrajo el final de p34 241,5 ms y no necesitó el token de D0. No se deduce que convenga recortar la nota anterior, ni se promete un Note Off exacto. Los controles de matrices sí rechazan un cuerpo inestable, umbral original demasiado bajo, valle profundo, final en conflicto y borde. Sin embargo, también aceptarían un valle provocado por modulación si las matrices fueran las mismas: falta una condición de validez acústica independiente.

**Activación BLOCKED.** No es bajar umbrales globales ni se puede activar a partir de puntuaciones. El paso previo a una integración es conseguir el máximo y la confirmación acústica sin el ancla seca, validar otras cadenas y productores y conservar todas las identidades anteriores y ganancias reales de REPAIR. Se mantiene confidence:null.

[Manifiesto sanitizado](NIFTY-PRE-RAW-ONSET-EVIDENCE-154-156.json) · SHA-256 26b083e3f786eb620171671c33067ba835110129d49ffd8b32e8c0d6ae71aa7d. Contiene parámetros, métricas e identidades agregadas, hashes y controles, sin publicar mapas, tensores, audio, pesos ni notas.
