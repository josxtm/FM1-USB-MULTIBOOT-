# TEMPLATE-PATCH-TRANSFER-93: límites al cambiar de voz o sintetizador

**04/12/2026 · FAIL para trasladar el estimador a otro instrumento por simple recalibración. PASS en los controles de abstención para duración indistinguible.** Se reutilizó sin modificar el algoritmo del [corte 92](ZEN-TEMPLATE-DURATION-92.md), SHA `7abb729babcd8e6b07d485cd87d60807a17bd6bc0069cf987fea7b9161b210ac`, así como sus límites numéricos de aceptación. No hay corrección activada ni ajuste a posteriori.

## Fuentes y reproducción

[LMMS 1.2.2 x86_64](https://github.com/LMMS/lmms/releases/tag/v1.2.2), revisión `94363be152f526edba4e884264d891f1361cf54b), renders sin FX de canal/mezcla, WAV estéreo float32 a 44,1 kHz y promedio de canales para ajustar. Procedimiento del [kit LMMS](LMMS-RENDER-REPRODUCTION.md). [Licencias originales](https://raw.githubusercontent.com/LMMS/lmms/94363be152f526edba4e884264d891f1361cf54b/data/projects/demos/LICENSES.TXT): Popsip / *Electric Dancer* CC BY-NC (sin versión indicada allí) y Jousboxx / *BuzzerBeater* CC BY-SA 4.0. No se distribuye ningún audio, proyecto, peso o maestro.

- **BitInvader** de *Electric Dancer*, pista 9, SHA MMPZ `71488d94ca0ea4892e95a60db3e41020bca0ea8aef4803d4867e47026bed67de`. Preservar el patch, desactivar sus FX y mandar la pista a máster directo. Calibrar 51 plantillas: claves XML 41,43,45 (alturas de este patch 29,31,33), 6 a 54 ticks cada 3, 125 BPM/48 PPQ, ataque en tick 48, velocidad 100 y panorámica 0. No leer la frase para ajustar tiempos. Referencia nativa: patrón en tick 4032, 23 comandos intactos, con preroll de 192 ticks desde el inicio del patrón y automatizaciones por nota intactas. Los tiempos se comparan contra comandos, no contra final audible.
- **Controles BitInvader**: lista de (altura, tick de inicio, duración en ticks) `[(29,191,9),(29,202,15),(29,221,15),(31,319,18),(31,337,12),(33,441,18),(33,461,18)]`. Canales y ganancia como en calibración. Añadir 37 muestras al comienzo de otra copia del mismo PCM, sin cambiar el contenido; esto prueba desplazamiento no múltiplo de tick sin mover la rejilla del sintetizador.
- **Kicker** de *BuzzerBeater*, pista 8, SHA MMPZ `7ad6909f877a605823280b9b1583bdb401ed05c582a1c3f5a56eaa2bb8eb8e93`. Calibrar clave XML 66 en 6 a 48 ticks cada 3, 128 BPM/48 PPQ, ataque en tick 48, velocidad 100 y panorámica 0, generador de acordes nativo conservado. Usar la clave como identificador de comando, no como etiqueta de todas las voces acústicas del acorde. Probar gates de 12, 36 o 72 ticks, y dos de 36 que empiezan en ticks 48 y 84, todos a velocidad 100.

Para ambos usar dos renders por condición, comparando PCM, no metadatos de cabecera. Los límites de residuo, búsqueda, margen y colisión no se ajustan; solo se cambian las plantillas, el tempo para interpretar sus comandos y el nivel de calibración. El tiempo de referencia no entra en el estimador. Plan `066aa115bffd2069202ecf65ec17009336f4a7baaee112c05d5253d2ab52f9e4`.

## Resultados y diagnóstico causal

- **BitInvader, no hay salida aprobada.** La frase nativa produce 28 candidatos crudos y residuo RMS relativo 23,82 %, superior a la puerta de 5 %. El control de siete comandos produce seis candidatos crudos y residuo 17,76 %. Tras desplazar 37 muestras, cada uno de los seis candidatos se mueve exactamente 37 muestras y el residuo no cambia. Esto confirma la búsqueda sin encaje obligatorio a una rejilla, no la detección correcta de todas las notas.
- **Por qué no basta recalibrar:** se aislaron los 30 comandos en sus posiciones originales, sin cambiar los bytes de sus notas en la frase. En ambos grupos, la suma mono de tomas individuales coincide con la toma completa (RMS residual 0) y las tomas se repiten exactamente. Por tanto no es un fallo de aditividad de este render. Aun dando al diagnóstico los horarios verdaderos, el mejor ajuste local de plantillas nominales arroja 29,64 % de residuo en la frase nativa y 7,86 % en el control. En los siete comandos sin automatización, casi toda la discrepancia está en el cuerpo tardío, no en el ataque ni en la cola después del comando. Un ejemplo nativo con automatización da 98,38 % de residuo individual. Esto acota causas (forma y estado de la nota, no mera falta de una pista) sin identificar un mecanismo interno único. No subir el límite para ocultarlo. Diagnóstico `7c3ddcfd75004e65845ebaba0892a21912c6825ffbe7b6011d7ba5736af328d0`, ventanas `0785c0a4ded5be8722be5cff2ae7bcba030f736163e7fbcdccfaef57b4bc3a98`.
- **Kicker, abstención correcta de duración.** Gates 12, 36 y 72 tienen el mismo PCM. El ajuste crudo devuelve un candidato, pero el error de una duración alternativa es idéntico: no se confirma fin. Con dos ataques el PCM sí cambia, el ajuste encuentra dos ataques crudos y el residuo queda en 0,853 %, pero las duraciones siguen con alternativas de igual error. No convertir esas detecciones crudas en notas completas ni aprobar una salida de ataque independiente sin controles adicionales.

Mantener estimación de final audible, final de comando y procedencia por separado. Sin cambio en el maestro, consenso ni calibración (`confidence:null`, `BLOCKED_FOR_SELECTION`).

## Comparación de comandos con los motores originales

TP/FP/FN en altura e inicio, y en nota completa, con ventanas de 50 ms de inicio y final. Altura de comando mapeada por la configuración conocida del patch de *Electric Dancer* (no prueba atribución instrumental ni altera el original). Cardinalidad uno a uno comprobada con mir_eval 0.8.2. La tabla distingue candidatos crudos no seleccionados y cualquier salida que pase las puertas del estimador.

| Motor | Dancer nativo, inicio / completa | Control desplazado, inicio / completa |
|---|---|---|
| Dettato 2.0.1 | 22/0/1 · 22/0/1 | 7/0/0 · 7/0/0 |
| Basic Pitch 0.4.0 ONNX | 17/0/6 · 8/9/15 | 4/1/3 · 2/3/5 |
| v2.77 | 0/70/23 · 0/70/23 | 0/14/7 · 0/14/7 |
| Plantillas, **crudo** | 22/6/1 · 22/6/1 | 6/0/1 · 5/1/2 |
| Plantillas, después de abstenerse | 0/0/23 · 0/0/23 | 0/0/7 · 0/0/7 |

Nadie sustituye ningún evento. El crudo no mejora la referencia de Dettato y agrega falsos positivos; las puertas evitan promoverlos. En Kicker, el control de dos ataques obtuvo 2/0/0 en el ajuste crudo de inicio, 0/2/2 en completas y 0 emisiones aceptadas. No se comparó Kicker con los demás motores en este corte: se utilizó como negativo de duraciones indistinguibles, no como banco de transcripción. En Dancer, tiempo de ajuste ~18,80 s nativo y 1,86–2,42 s para el control (CPU, dos hilos, sin renders); Dettato 61–79 s pico 1541–1598 MiB, Basic Pitch 0,34–0,43 s pico 210–241 MiB, v2.77 6,62–12,54 s pico 407–420 MiB. Entorno como en el corte 92, sin conexiones durante la inferencia. Informe de resultados `16e44767fd476832d2a6c951b1e70c81914898858b2ef50b4325269a9cb0ebaa`; prueba del desplazamiento de 37 muestras `ddc655b567a5af17b81a6901acbc66b5f47854b6da1bd25326f76e27d7b679e9`.
