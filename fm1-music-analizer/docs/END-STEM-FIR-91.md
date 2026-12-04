# END-STEM-ORACLE-91 / FIR-DRY-WITNESS-91: referencias acústicas bajo colas de efecto

**04/12/2026 · PASS acotado como método para preparar y comprobar referencias, no como corrección del motor.** En una mezcla, restar la toma con una nota retirada no siempre aísla esa nota. El test exige corroboración con una tercera toma de la misma nota aislada: las tres versiones deben repetir PCM exactamente y cubrir las mismas muestras, y la discrepancia RMS relativa a la toma aislada debe ser ≤0,001. No elegir referencias por el éxito de un transcriptor.

## Banco y protocolo reproducible

[LMMS 1.2.2 x86_64](https://github.com/LMMS/lmms/releases/tag/v1.2.2) y [receta de render](LMMS-RENDER-REPRODUCTION.md); fuente `94363be152f526edba4e884264d891f1361cf54b`. [Licencias originales](https://raw.githubusercontent.com/LMMS/lmms/94363be152f526edba4e884264d891f1361cf54b/data/projects/demos/LICENSES.TXT): Greippi / Second Flight CC BY (versión no especificada), Settel e Impulslogik Artistic 2.0. No se distribuye ningún audio, proyecto, MIDI o peso.

| Etapa | Fuente, pista XML (base cero) | Ticks LMMS de selección | SHA del MMPZ original |
|---|---|---|---|
| A | Greippi, Second Flight Remix / Saw Bass SID, 3 | [6144,6912), BPM 132 | `e818772255e19d88903b7663ab9625675cdfa249b6759905c5e1410041f7eb4d` |
| A | Settel, InnerRecreation / Buzz ZynAddSubFX, 3 | [3072,4608), BPM 148 | `625aa7019b777c62f0b74060c66934a5f789343627e67d144d0ebc11ded8539b` |
| B | Otra frase de la misma pista SID | [6912,7680), BPM 132 | mismo MMPZ |
| B | Impulslogik, Zen / TripleOscillator, 2 | [6912,7296), BPM 140 | `c4bb45ad37792b38cc57d91997f7bbecd9eae7e8db2e87b69cacb9c45be4ed34` |

De cada pista: tomar los comandos no silenciados en los intervalos, conservar altura, velocidad, panorámica, longitud y automatización por nota, mover todos los inicios a `192 + tick_absoluto − inicio_del_intervalo` (PPQ 48), y enviar directamente el instrumento al máster sin FX del mezclador. Generar toma completa, toma sin el comando i y toma solo con i, dos renders por condición. En B se añade un track independiente de TripleOscillator sin volumen ni niveles de oscilador, con nota de 192 ticks desde `longitud_intervalo+576`, para forzar la misma extensión de render sin rellenar a posteriori para aprobar la prueba. Se exigen PCM float32 estéreo a 44.100 Hz, sin clipping, compresión ni normalización. Se registra SHA de PCM; no es necesario que el metadato RIFF PEAK coincida. No se requiere conocer un tiempo MIDI para medir el soporte una vez que la contribución está certificada.

### Resultados del testigo

- **A, SID:** 4/14 cumplen todas las puertas. Los otros diez dan discrepancia relativa como máximo 1,89×10⁻⁹ tras alinear con ceros, pero no se certifican porque el render aislado termina antes. En los cuatro válidos, el soporte seco termina +3,931 a +8,322 ms frente al comando; con los taps de prueba, +453,886 a +458,277 ms.
- **A, ZynAddSubFX:** 0/5. Las tres tomas son reproducibles, pero la diferencia no aísla la nota (discrepancia relativa 1,310–3,906). Repetibilidad por sí sola no certifica el testigo.
- **B, SID:** 0/13. La pista silenciosa iguala extensiones, pero persisten diferencias entre réplicas y discrepancia de 0,00333–0,05053. En dos casos hay además cambios entre tomas antes del comando retirado. No adoptar la certificación de la frase A para cualquier otro fragmento del mismo instrumento. No se atribuye la causa de la variación.
- **B, Zen:** 12/12. Discrepancia relativa 0–3,17×10⁻⁸. La última ventana RMS centrada de 5 ms ≥−45 dB del pico propio termina +167,358 a +174,558 ms después del comando en seco, y +554,841 a +563,288 ms con los taps. Se mide **soporte operativo**, no audibilidad ni MIDI Note Off. Repetir con −35 y −55 dB para reportar dependencia del criterio.

Manifiesto A `d93bd4f644ed4c1e92a0814faebc8dc8264b83e30ab117064741fc567344e568`, informe `b20db17ea5f0c8c079d376dc2d27af981e8b4416333b0b3ff071dd9a15fe4d36`. Manifiesto B `aef74ab57228f609ad579597f80045f31e51cd2b1ccaea509c2fddd1e34f10fa`, informe `cd86a97862347fc323d7d680f7a6e2098db2530809804048c26de81e345d477c`. Solo testigos PASS generan referencia de final en mezcla; casos fallidos no se vuelven referencia corrigiendo la etiqueta.

## FIR-DRY-WITNESS-91: inversión causal de una cadena atestada

Estéreo de canales independientes, ganancia directa 1, retardos expresados en muestras, condiciones iniciales de reposo y señal completa. Vector: L `[(0,1),(6615,.38),(10584,.15),(18963,-.11)]`; R `[(0,1),(8159,.33),(11907,.16),(19845,.09)]`. Acumular en float64 y almacenar el WAV húmedo en float32. Requerir fuente/orden de canales, frecuencia, coeficientes y cronología conocidos por metadatos externos; rechazar mono, valores no finitos, retardo no entero o no positivo, falta de prefijo y suma de magnitudes sin tap directo ≥1. No estimar la atestación a partir del residuo de volver a filtrar.

```text
Para cada canal y cada índice n, en orden creciente:
    x[n] = y[n] − suma(g[d] * x[n−d] para retardos d > 0)
    x[n−d] = 0 si n−d < 0
```

Con la frase Zen húmeda se reconstruyó el **bus seco** con error RMS relativo de 2,95×10⁻⁸, por debajo de 10⁻⁶. En las 12 contribuciones aisladas certificadas, la cola húmeda añadió 17.088 o 17.143 muestras y la reconstrucción devolvió el soporte final seco dentro de **0 muestras de error** bajo el criterio del ensayo. La prueba de atestación incorrecta (17 muestras de error en el primer tap L y +0,02 de ganancia en el primer tap R) produjo 24,40 % de error RMS relativo: sin parámetros verdaderos no se supone que el resultado sea correcto. Las pruebas sin atestación, entrada mono o filtro no contractivo se abstuvieron. Informe `4bf5f55d1a01897be6191e42c0800fa75323297357e7c0c1e2642a6ad8452844`.

No activar separación global, invertir reverberación desconocida, identificar notas por múltiplos de delay ni sustituir eventos musicales. Este PASS verifica una referencia seca para una cadena experimental, no una estimación de finales, de interpretación, de presets ni de fidelidad global.

## Medición musical independiente en Zen

Se ejecutaron los tres motores de referencia sobre la frase seca y húmeda con la misma extensión. Plan congelado `a4dc6210565d64e89a867c0c9eb57e63a21af827f0dc84fc4ef6fa698634f9c3`, audio seco `e4d34f746de370b1619274cc8065781e78876b2bbb3889e1c63307137cf757e9` y húmedo `3d6f07ad306c347c452e0b1f9469012f1b3b8c97ec5eed922955e55323793864`. Identidad del testigo acústico: altura dominante por FFT Hann aislada en ventana de +20 a +105 ms limitada por la duración del comando (resolución por sí sola no certifica el pico; se verifica cada nota). Predominan alturas 24/36; las etiquetas de comando son 48/60 y quedan intactas. Horarios acústicos del soporte de cada nota aislada, no extraídos de la predicción. Contraste uno a uno y revisión de cardinalidad con mir_eval 0.8.2, margen 50 ms de inicio y final (también se auditó el margen del 20 % del soporte; las notas completas no aumentaron). Así se separan dos problemas: qué altura decide emitir el motor y a qué evento físico asocia sus finales.

| Motor | Altura/inicio acústicos TP/FP/FN, seco → húmedo | Nota completa acústica TP/FP/FN, seco → húmedo | Error mediano de final en ataques emparejados, seco → húmedo |
|---|---|---|---|
| Dettato 2.0.1 | 12/4/0 → 11/1/1 | 0/16/12 → 0/12/12 | −226,14 → −618,11 ms |
| Basic Pitch 0.4.0 ONNX | 8/0/4 → 8/4/4 | 0/8/12 → 0/12/12 | +88,18 → −543,75 ms |
| v2.77 | 0/18/12 → 0/36/12 | 0/18/12 → 0/36/12 | sin ataques coincidentes |

Para diagnosticar únicamente tiempos (con altura acústica congelada y **horario de comando** como referencia) las completas son Dettato 4/12/8 → 3/9/9, Basic Pitch 3/5/9 → 5/7/7 y v2.77 sin aciertos; esto **no** es precisión de MIDI original ni precisión de soporte acústico. Con altura y horarios de comando originales, el único resultado no nulo es v2.77 en húmedo (5/31/7 ataque, 4/32/8 completas). Los resultados no autorizan cambiar octavas ni finales por defecto. Coste en CPU, sobre la ventana extraída y colas: Dettato 79,28–81,24 s y ~1608 MiB; Basic Pitch 0,31–0,36 s y 241–257 MiB; v2.77 11,20–11,63 s y 379–411 MiB. Inferencia Python/NumPy 2.2.6, SciPy 1.17.0, Torch 2.7.1/ONNX Runtime 1.20.1 según motor, parámetros del kit LMMS, BPM fijo 140 en v2.77, offline en la inferencia. Informe de métricas `7126c7c116651a509da87ae7033b62fae562af287ef6f9c88f97dc9c821573e9`. Sin cambio de calibración ni selección.
