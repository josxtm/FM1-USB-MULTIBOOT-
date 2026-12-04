# TECTONIC-BELL-CONTEXT-89: omisiones de una voz bajo mezcla

**04/12/2026 · PASS como diagnóstico causal; FAIL como regla de ganancia.** Se pusieron a prueba el nivel aislado y la interferencia de otras voces por separado. Sin ajuste de parámetros de los motores, sin nuevas etiquetas, sin sustitución de fuentes. Esta prueba usa una composición ya conocida, no una reserva independiente ni una canción comercial.

## Reproducción

Origen: *Farbro-Tectonic*, CC (BY) según el [inventario de licencias](https://raw.githubusercontent.com/LMMS/lmms/94363be152f526edba4e884264d891f1361cf54b/data/projects/demos/LICENSES.TXT), sin versión indicada allí. [Kit LMMS 1.2.2](LMMS-RENDER-REPRODUCTION.md); AppImage y revisión fijadas. Antes del render de cada solo, mutear las otras pistas no automatizadas de la contenedora principal; no editar notas, reloj, envío ni ganancias nativas. Conservar todo el contexto previo al recorte. Después, recortar las tramas 604.800 a 1.209.600, extremo excluido, estéreo float32/44,1 kHz. Como se comprobó en el corte 88, no se presupone que cualquier render nuevo tenga PCM idéntico: validar los hashes y, si difieren, congelar una réplica nueva, sin mezclar los resultados. No se distribuye el audio.

Hashes de los WAV de solo **antes** del recorte, en orden pista 7/8/9: `f77c511d4870a4859d7c92f099e02539864e614c001104014b145a9cc2088261`, `9cd061c25b88590c4019a925e895dc6da0bc4ff68541ee2a492fa357c3fd1191`, `b3f4ca822b121075074377dd76b1c09700cbb0494e2b258cf0efe691654e2245`. Para cada condición, calcular suma en float64 sobre los solos, escribir float32 sin saturar, sin panoramizar ni normalizar otra vez. Guardar contexto `C=S7+S8` a ganancia unitaria; Bell `B=S9`. Ensayo factorial: B, 2B, C, B+C, 2B+C. No es el bus original; no pretende reproducir efectos de mezcla ni percusión. El cambio entre ambas sumas deja C intacto, con error de redondeo RMS de la diferencia respecto a B <10⁻⁸. Picos de la suma: 1,4330, y 1,6245 con Bell al doble; no limitarlos. Referencias de las pistas incluidas, partiendo del SHA congelado `84c2c7a60ed73e096b4d1545a1f16e2b2e6a0f2834264a4a81f9acc957b76386`; 59 comandos Bell, 115 acompañamiento, 174 combinados tras guardas. No hay alturas Bell compartidas con las otras dos pistas, por lo que un acierto dentro de la tolerancia de altura no puede reasignarse a esas pistas. Fin evaluado respecto al comando, no al final audible.

| Entrada | SHA-256 WAV recortado |
|---|---|
| B | `3372ecf470b0380927b98187d92f32f14cb0a244e73a17ea1c4fa1da25dca205` |
| 2B | `28269e5f494f57b7015415fdfc70fe152e2d4afabd960994cb86cf08b2d01a55` |
| C | `df359a7a4974176344c8d55e0a8928c073dbdfb269a55a5f43abcde8ec820730` |
| B+C | `dd52984154d75ff82bd2f9805e38cc804211fd47e0a828fcf14ef16a12c6c816` |
| 2B+C | `ac242be7fee96b3820b81f6ae96ebf49a36874e11004a9c2f26b63fc9b5e8e5b` |

Puntuación: ventana, guardas y emparejamiento uno a uno del kit, con contraste de cardinalidades mediante mir_eval 0.8.2, margen 50 ms de inicio y final ≤ máx(50 ms, 20 % del gate). Dettato 2.0.1/Torch 2.7.1 CPU, Basic Pitch 0.4.0/ONNX Runtime 1.20.1 CPU, v2.77 de referencia con BPM 140. Dependencias de cálculo Python 3.12.16, NumPy 2.2.6 y SciPy 1.17.0; misma preparación que kit. Inferencia sin conexiones de red (guardia Python, no aislamiento del SO). Registra para Dettato transcriptor crudo, reparación y agrupador, sin cambiar sus decisiones.

## Resultados

Orden TP/FP/FN. Se informa el universo completo de comandos según la entrada, no se define precisión a partir de las 59 identidades Bell.

| Motor | B inicio / completa | 2B inicio / completa | C inicio / completa | B+C inicio / completa | 2B+C inicio / completa |
|---|---|---|---|---|---|
| Dettato | 59/0/0 · 59/0/0 | 59/0/0 · 59/0/0 | 115/12/0 · 115/12/0 | 142/17/32 · 142/17/32 | 174/25/0 · 174/25/0 |
| Basic Pitch | 59/3/0 · 55/7/4 | 59/3/0 · 55/7/4 | 94/13/21 · 61/46/54 | 143/19/31 · 104/58/70 | 137/14/37 · 107/44/67 |
| v2.77 | 6/1/53 · 0/7/59 | 6/1/53 · 0/7/59 | 34/42/81 · 11/65/104 | 41/34/133 · 13/62/161 | 20/36/154 · 7/49/167 |

- **Dettato:** Bell aislado 59/59 al nivel nativo y al doble. En la primera suma, Bell queda en 28/59 tanto al inicio como al final, cercano a los 30/59 de la mezcla nativa. En la suma de ganancia relativa doble, recupera 31 identidades Bell y una del acompañamiento, ninguna pérdida en ese alcance, pero genera ocho FP netos adicionales. Precisión de nota completa en suma 89,31 % → 87,44 %, sensibilidad 81,61 % → 100 %, F1 85,29 % → 93,30 %. El 100 % aquí solo es sensibilidad en esa mezcla intervenida, no exactitud del motor.
- **Etapas de la primera suma:** en Bell, 42 ataques y 37 notas completas en crudo, 28/28 tras reparar y tras agrupar (−14/+0 identidades de inicio; −10/+1 completas frente a crudo). De los 42 ataques con pareja en crudo, cinco tienen final >50 ms demasiado temprano. La reparación tampoco debe desactivarse globalmente: sobre las 174 referencias reduce FP de ataques 50 → 17, y en C mejora las notas completas 112/50/3 → 115/12/0. Esto orienta a estudiar correcciones selectivas, no a escoger un estadio completo.
- **Basic Pitch y v2.77:** con +6,02 dB de Bell en la suma, Basic Pitch cambia +7/−13 identidades de inicio y +17/−14 completas; v2.77 +10/−31 de inicio y +4/−10 completas. En Basic Pitch, dentro de los Bell con ataque emparejado, el sesgo pasó de seis finales tempranos/dos tardíos a ninguno temprano/tres tardíos. Tampoco se corrigen finales con un desplazamiento universal.
- **Testigo acústico solo diagnóstico:** proyección Hann de f0 y armónicos 1–4 sobre el audio separado, ventanas a +10…60 ms y +75…145 ms del inicio de referencia y −60…−10 ms del final. En el cuerpo, la mediana de la razón Bell/acompañamiento para los cuatro armónicos es 6,97 dB en las 31 identidades que se pierden y 17,49 dB en las 28 conservadas. Es un análisis retrospectivo que usa los tiempos del banco: no es predictor ni umbral de selección. La fundamental tiene una mediana Bell/acompañamiento positiva incluso en las pérdidas (+12,01 dB en el cuerpo).
- **Coste observado, 13,714 s y concurrencia local:** Dettato 84,29–91,80 s, 1612–1618 MiB de pico; Basic Pitch 0,33–0,48 s, ~262 MiB; v2.77 12,41–16,61 s, 403–420 MiB. No se mide atribución instrumental ni percepción del final.

Se abstiene de transferir una regla de ganancia: requiere stems conocidos, introduce errores y las ganancias no se generalizan entre motores. No mezclar detecciones ni inferir notas a partir de la medición por ventanas. Sigue `BLOCKED_FOR_SELECTION` con `confidence:null`. Plan `8f5a7e11764af7532b71624af9a649e0f56feea1eca71e1b23c8d09670d9027f`, evaluación `dcd8e2f2766a4d228dd152439d413156a98ea4740bcc1f502efb62679353402c`, diagnóstico separado de finales `c548bd9f3d6215807fb5fffbe545c9d4fec0249bc27b9f2711e764d649a99f08`. Sin cambio a v2.77 ni al prototipo de Codex.

**Repetición independiente en el mismo PCM:** `2B+C` con Dettato produjo los mismos eventos y emparejamientos en los tres estadios, excluyendo tiempos/RSS del informe. SHA canónico `858e362dcd891cc9ff1b8098b1a5c215b678582a2d46b10c735f9666ac155ec3`, comprobación `022ad095d4a5cf32e28515f092cb8f4718be17040780a0d6e6cd1b9947b3549c`. Esta repetición no representa una reserva adicional.
