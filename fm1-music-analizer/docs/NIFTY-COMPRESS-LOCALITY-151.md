# NIFTY-COMPRESS-LOCALITY-151: cuánto del contexto necesita la regresión

**Fase 14 · PASS causal en casos conocidos · corrección SKIPPED.** Aplicar la variación de ganancia solo cerca de la nota omitida reproduce la pérdida de Dettato. También desplaza el final de la nota siguiente. Igualar el RMS global con una ganancia constante no reproduce ninguno de esos efectos en ese corte.

## Diseño

- Origen: [bajo aislado de NiftySardine con y sin Calf](NIFTYSARDINE-RENDER-ADMISSION-147.md), CC BY según la ficha, sin versión declarada; mismos dos cortes de 16 s que [148](NIFTY-COMPRESS-CYCLE-148-150.md). Prueba sobre fallos ya conocidos, no nueva reserva. D es la condición sin el inserto y B la renderizada con él. No se altera el máster ni se redistribuyen WAV o notas.
- Anclar una sola detección RAW de D en cada corte: en el primero, la nota que B pierde, y en el segundo, la que B prolonga. No usar tiempos de comando en la intervención. Máscara m(t)=1 del inicio al final de esa detección, 0 fuera, con 40 ms de coseno en cada margen. L = f32(D + m(B−D)); C = f32(D + (1−m)(B−D)). Es un contraste de localidad acústica: los bordes también abarcan las transiciones vecinas y no aíslan una fuente latente. En el primer corte, G escala D por el cociente RMS B/D (aprox. 1,281) sin variar tiempo. Se conservan C/L bit a bit en zonas de máscara exactamente 0/1 y sin recortar nivel. La suma complementaria coincide con D+B salvo redondeo f32 (manifiesto).
- Dettato v2.0.1 CPU PyTorch 2.7.1, misma ruta/observador y pesos que en 148; paridad con salida stock por brazo. Basic Pitch v0.4.0, ONNX 1.20.1, mismos umbrales, con/sin instrumentación idénticos. Anclas causales enlazadas por altura exacta e inicio a ≤50 ms del RAW seco. Como control adicional, métricas frente a los comandos con altura corroborada: inicio ±50 ms y extremo ±máx(50 ms, 20 % del gate), aparte de identidad y cuarentena. Ninguna referencia entra en inferencia ni es un extremo audible anotado.

## Primer corte: la pérdida es local en este contraste

| Brazo | Nota objetivo en RAW | Dettato nota completa TP/FP/FN | Desplazamiento del final de la nota siguiente en REPAIR vs D | Basic Pitch completa TP/FP/FN |
|---|---|---|---:|---|
| D, sin inserto | Sí | 4/0/1 | 0 ms | 3/5/2 |
| B, todo con inserto | No | 3/0/2 | +247,6 ms | 2/7/3 |
| L, solo ventana local | No | 3/0/2 | +241,6 ms | 3/6/2 |
| C, solo alrededores | Sí | 4/0/1 | +1,0 ms | 2/6/3 |
| G, mismo RMS de B por escalar D | Sí | 4/0/1 | +0,1 ms | 3/4/2 |

El extremo RAW de la nota siguiente varía menos de 1,7 ms en los brazos, pero cuando desaparece su vecina, REPAIR extiende ese extremo. Que coincidan los dos fenómenos no prueba aún que eliminar el token anterior los conecte directamente. El extremo movido sigue dentro de tolerancia por ser un gate largo. L también genera un GROUPED fuera del soporte del WAV, que se registra aparte y no se recorta. En Basic Pitch el efecto local no reproduce el mismo cambio agregado que en Dettato; una falsa menos en G en este recorte conocido no justifica normalizar.

## Segundo corte: el final cambia sin perder identidades

Las tres identidades Dettato se conservan en D/B/L/C; el extremo de la nota objetivo es igual en RAW, pero REPAIR lo desplaza +246,3 ms en B y +246,2 ms en L. C no lo desplaza. Tampoco basta con observar el F1 para detectar ese cambio. Basic Pitch: D/B/C 2/4/1 y L 2/3/1 en este recorte, sin transformar en método de selección. La percusión emitida por Dettato es cero en los nueve brazos, incluidas las repeticiones archivadas.

**Límite:** dos casos de una fuente no distinguen compresión de otras modulaciones ni validan una corrección acústica; no se prueba una unión de motores. Se mantienen confidence:null y BLOCKED_FOR_SELECTION. Coste Dettato de los cinco brazos nuevos: 88–94 s por cada corte de 16 s en este proceso paralelo; Basic Pitch 0,21–0,44 s por inferencia observada tras arranque.

[Manifiesto sanitizado](NIFTY-COMPRESS-LOCALITY-EVIDENCE-151.json), SHA-256 7fbf8eb9bfd4229b53c7c0d0ccbef0acf7490b0243e26714b5b162682f78b85d. Incluye hashes WAV/PCM, efectos por etapa, identidades ganadas/perdidas, precisión/sensibilidad/F1, abstenciones por soporte y parámetros.
