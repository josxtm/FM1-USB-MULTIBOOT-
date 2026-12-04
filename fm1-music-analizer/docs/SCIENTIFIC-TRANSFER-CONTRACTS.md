# Contratos científicos transferibles: FMP2 y BP-ONSET-OWNER

**Revisión 1.0, 4 de diciembre de 2026.** Alcance: especificaciones de interoperabilidad y vectores artificiales, no autorización de integración o lanzamiento. [Estado y evidencias](DOT-TO-CODEX-HANDOFF.md). Los bancos, perfiles privados, pesos, implementaciones propias y ZIP maestro quedan fuera del repositorio. Estos vectores son datos matemáticos creados para la prueba, sin audio o perfiles de terceros.

## FMP2/2 · PASS de lectura y conformance; integración SKIPPED

- **Contenedor:** cuatro bytes ASCII `FMP2` (46 4D 50 32 en hexadecimal); el identificador es también la versión. No hay un campo de versión adicional ni metadatos de instrumento MIDI. Sigue **un solo flujo zlib RFC 1950**, no gzip, ni DEFLATE sin envoltura. El escritor ensayado usa nivel 9, pero no se exige reproducir los bytes comprimidos al volver a codificar un perfil. Límite de admisión: 6 a 16.384 bytes de archivo, **11.672 bytes exactos** de salida. Límite de salida durante la descompresión: un byte por encima basta para detectar y rechazar. Comprobar fin de flujo, Adler-32 propio del zlib y ausencia de bytes posteriores. Para identidad externa, verificar SHA-256 del archivo completo; no hay firma dentro de FMP2.
- **Cuerpo:** seis matrices, en orden `48.sustain, 48.release190, 48.release720, 60.sustain, 60.release190, 60.release720`. Las alturas son MIDI; los números de release se refieren a puertas de entrenamiento de 190 y 720 ms, no a duración de la cola. Filas 200/82/82/200/82/82. Cada matriz empieza con escala `float32 IEEE 754 little-endian` finita y estrictamente positiva, seguida de `uint8` diferenciales, orden fila primero, 16 columnas de armónicos del 1 al 16. La rejilla es de 10 ms; el perfil principal representa 0 a 1,99 s con ataque de referencia en 0,100 s, y cada cola tiene tiempo relativo al final de la puerta, 0 a 0,81 s. La cola usa factores relativos por armónico, no amplitudes absolutas.
- **Codificación:** por matriz, escala = máximo de sus magnitudes o 1e-12, lo que sea mayor, almacenada como float32. Bajo −72 dB relativos, código 0; si no, redondear al entero más cercano, empates al par, `1 + 254 * (dB+72)/72` limitado a 1…255. En cada armónico, empezar en 0 y guardar `(q_actual−q_previa) mod 256`. Al leer, reconstruir `q = (q_previa+d) mod 256`; 0 → 0; en otro caso `escala × 10^((-72+(q−1)×72/254)/20)`. Reiniciar acumuladores en cada matriz. Desconocer versión, longitud, checksum o escala implica error sin resultado parcial. El contrato de admisión estricto se verificó aparte del lector histórico; no se presume que todos los lectores anteriores rechacen cada variante no canónica.
- **Compatibilidad:** lector y reproductor histórico interpretan 16 kHz, segundos de longitud 2 y zona operativa de la interfaz MIDI 40…68 / puerta 190…910 ms; fuera de los anclajes 48…60 y 190…720 el prototipo limita interpolaciones, no garantiza fidelidad. El reproductor suma senos armónicos con amplitud interpolada, recorta parciales por encima de 0,43 de la frecuencia de muestreo y aplica margen anticlipping. Una nota reconstruida no identifica un instrumento, firmware, fase o preset. No confundir FMP2 con FMP1 ni una salida WAV con el perfil.
- **Verificación y dependencias:** codificador Python/NumPy/zlib, código privado SHA-256 `7dd7000153053e6d422ff9975e362a0ef0575b98f771eaf70dbfc850de1a570f`; lector de cuerpo JavaScript `132134621bc8d82cd0107d9119518d768dbb212acbcc3d771eaf006c52b48192`; reproductor HTML offline v3, JS `2d4cc6326ec960436cf872cc58c1342f8fe620900d0c13789050b54fab217fd9`, con descompresión local Web Streams. Son implementaciones privadas propias, no se conceden ni presuponen licencias públicas sobre su código. Esta especificación permite implementar un lector independiente. El núcleo MSFA de las pruebas de dinámica es [Apache 2.0](https://github.com/google/music-synthesizer-for-android/blob/f67d41d313b7dc85f6fb99e79e515cc9d208cfff/COPYING); no es una dependencia del formato ni un preset redistribuido. 
- **Vectores de salida (índices desde cero):** mínimo: todo cero; normal: en la fila 10 de todas las matrices los dos primeros valores son `1, 0,015848931924611134`, y son cero en filas 9 y 40; complejo: matriz 2, fila 3, armónico de índice 4 → `0,48774067657986764`. En el vector de acumulación modular `base_valid`, primer par de la primera matriz en filas 0–4: `[1, 0,000251188643151]`, `[0,000251188643151, 0,015848931924611]`, `[0,967891713376021,0]`, `[0,1]`, `[0,0]`. Python y el lector de cuerpo JS anterior coinciden en todas las entradas válidas, tolerancia absoluta 1e-10. Las mutaciones se describen abajo. No se modificó el reproductor.

## FMP2-VELOCITY-GAIN · PASS acotado; integración SKIPPED

**Entradas/salidas:** perfil de nivel a velocidad 100, una velocidad MIDI explícita y curva de ganancia de la misma voz, renderer y cadena. Sin binario propio ni modificación de FMP2. Interpolar linealmente los dB respecto de `ln(velocidad)`; convertir a amplitud con `10^(dB/20)`. Devolver solo ese factor, sin alterar la forma, fase, ataque o cola. Para la equivalencia de FM1-GM emulado:

| Velocidad | Ganancia (dB) |
| ---: | ---: |
| 24 | −18,29468123014464 |
| 48 | −9,940157154807064 |
| 72 | −4,587497004882004 |
| 100 | 0 |
| 116 | +2,5648148109159408 |
| 127 | +4,1321997537930475 |

**Activación:** cadena conocida, anclajes aislados, sin recorte y residuo RMS relativo ≤0,015 tras escalar óptimamente cada velocidad frente a la forma de v100 en sustain. Abstenerse fuera de 24…127, sin velocidad explícita, con compresión o con cambio de armónicos; no trasladar la tabla a otra cadena. Controles: v48 → 0,318413991019282; v100 → 1; v116 → 1,34350949645833; v23 → fuera de rango, no extrapolar. En 180 notas emuladas de reserva, mediana 1,777 → 0,025 dB frente a ganancia lineal; cuatro controles de modulación no escalar rechazados. Dependencias de evaluación: Python/NumPy/SciPy y [FM1-GM](https://github.com/jartificer/fm1-gm) en host de prueba; no redistribuye código o datos de firmware. Este resultado no mide timbre por nota en el secuenciador ni hardware.

## FMP2-VELOCITY-SHAPE / FVS1 · PASS emulado; integración SKIPPED

**Bloque de exactamente 285 bytes, sin compresión.** Desplazamiento 0–3: ASCII `FVS1`; 4: bandera 0 (no aplicar la tabla de forma; el nivel por tramo sigue elegible) o 1 (forma y nivel elegibles si pasan las demás puertas); 5–244: 240 `int8` de cambio de forma, −127…127 y −128 reservado; 245–284: 20 `int16 little-endian` de logaritmo de razón escalar. Orden de ambas tablas: altura [48,60], velocidad [25,50,80,104,124], tramo [56–116 ms,172–252 ms] relativo al ataque; en forma hay además 12 armónicos, primero el fundamental. Logaritmos naturales, pasos respectivos `4/127` y `1/2048`. No incluye identidad, perfil base ni checksum. **Exigir asociación explícita a un perfil de la misma voz/cadena y velocidad base 80 mediante SHA-256 externo de ambos archivos**, como regla de admisión propuesta, no como campo del binario. Error de cabecera, tamaño o valores reservados → no utilizar suplemento; conservar el perfil base intacto. Los 16 armónicos FMP2 no se sustituyen por 12 de manera implícita; aún no se especifica un reproductor combinado o una transición entre los dos tramos.

**Pseudocódigo del modelo de magnitudes por tramo:** calcular norma L2 y forma normalizada de los 12 armónicos de v80 de la misma altura; interpolar linealmente las razones logarítmicas en velocidad y luego en altura; para la forma aplicar `max(0,(forma80+0,0005)*exp(log_forma)−0,0005)`, normalizar a norma unitaria, y multiplicar por `norma80 * exp(log_nivel)`. Con bandera 0 solo aplica el cálculo escalar cuando la cadena se conoce; no reutilizar la tabla v100 de la sección anterior. Admitir cambio de forma solo con velocidad explícita, perfil condicionado a v80 de la misma cadena, norma de calibración ≥0,0002 y distancia coseno máxima de calibración ≥0,004, dentro de alturas 48…60 y velocidades 25…124. En señal sin evidencia suficiente o fuera de rango, abstenerse del suplemento. **No** reconstruye fase, envolvente completa, ADSR, efectos, preset o mezcla. Prototipo de emulación y transporte privado, evaluado con MSFA Apache 2.0 y parches propios; no licencia pública para los programas de transporte propios. Transportador verificado `4e96b07e522a21105345d3fe9613ce241a9ef73bbfa230b9209885523984633f`. La prueba de 16 casos interiores (0,065633→0,000466 distancia mediana, 0 regresiones sobre 0,010) usó como entrada un perfil medido a v80 de la altura objetivo; no demuestra que pueda estimarse ese perfil desde una canción.

**Vector FVS1:** bandera 1; primeros valores de forma `[-127,127]` y último 32, demás cero; valores de nivel iniciales `[-2048,1024]` y último 4096, demás cero. Interpretación: `[-4,4,…,1,00787401574803]` y `[-1,0,5,…,2]` (el segundo valor de nivel es 0,5). El vector comprueba **lectura**, no elegibilidad de un ajuste real. Si la bandera se cambia a 0, la lectura es válida y se omite la modificación espectral.

### Bytes artificiales exactos

- **base_minimum:** `Rk1QMnja7ddBDQAACAOxOcMa0ueCB2lFXHLJTgAAAM54EACNBNBIAADAgwBoJMA/BTeqBHs=`
- **base_normal:** `Rk1QMnja7dcBCQAwDAPBTNms1XlnY7R3FgIPSermc11hsGNfAIBlfBB8ENBINBI0Eo0EAMAH8UHwQdBIjUQjmecBjpYQew==`
- **base_complex:** `Rk1QMnja7dfBZ4JxAMbxH9EtRreILq16W61tEV0S0S0iOkREh4gxNiKmxYhRiohSxCiLEaUR0RRjjEaMsYgxOoyIDrHo8P4D7fY9fq7fw8MjRMolVBqD3e0Lxa7SuUqz+6w/NBhNkvnIYj22nZye2THGGGOMMcZ4XxbbD6KVHB5/OJ64LdRaT+P3GY0wxljeSKc3EDlPZor1x/7LdP67oRHGGMsbGYxeXN+V7tuD14/vpVBpaIQxxhhjjDH+zw9yeZMtNzrDt8+fleJAKzlohDHG8kbmqw+90eRrsVaqdRanN0AjjDHe+Q9N5g3D`
- **base_valid:** `Rk1QMnja7di5DYBADATAhcKAzrjSqIuf9NCJkGhGcmBZTjZw4KSMV5dKP9f9UV7zq+7z2gcAAPgwigCg6XxqEgNA05GUQQwAAMBP9mTxywZo25LJjQRoW29mSAxn`
- **velocity_valid:** `RlZTMQGBfwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACAA+AAEAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQ`

Las demás pruebas se obtienen del vector `base_valid`: cambiar los cuatro primeros bytes a BAD2 o FMP3; eliminar el último byte; cambiar solo el bit 0 del último byte (checksum); añadir un byte cero tras el flujo; volver a comprimir el cuerpo sustituyendo el primer float32 por `0x7FC00000`; volver a comprimirlo añadiendo un cero o quitando 16 bytes. Todas se rechazan. Para `velocity_valid`: quitar el último byte, poner 2 en offset 4 o 0x80 en offset 5; se rechazan. Con 0 en offset 4 se lee y se aplica solo la ruta escalar elegible. Las mutaciones que recomprimen se generaron con zlib nivel 9; otros encoders válidos pueden producir otra huella, no otra decisión.

| Vector | Bytes | SHA-256 |
| --- | ---: | --- |
| base_bad_checksum | 93 | `b1997e5c495c213e3b6435b4f2726dbce22c874bfa776ef902aba901c895c653` |
| base_bad_scale | 93 | `f9c45c9f3e11102139a8f6149726d0a095133af3fc8acf3355fe0233f9afef22` |
| base_complex | 237 | `2921c1dd13d1fd6e087573ca51b0c8ddf7914a78005c039bd14624447a1fc7a2` |
| base_minimum | 53 | `28c686f6571fe01c96bf929fb414e4cf10e14c77805228da8a17ae6e5b5f23db` |
| base_normal | 70 | `8608635f7d23c547eaa1b33538defb7dda983a4574c50aa6e13dd48dc2266770` |
| base_overflow | 94 | `62f84b0eb67c2a536079d23a5e312b30d6223c4793ee2a65c6af86c456ec236e` |
| base_short_body | 93 | `01a1dae04eeece86adf741e173a3a000f22d576aafc1d9894150c586d737a592` |
| base_trailing | 94 | `f3a2195dde460f5c0e76a76b2484cd33f6acccc855be0aa7367337d2148d3fdb` |
| base_truncated | 92 | `07c2c56167c343b3f9edd484bb31c5d9d1671bda0f64c9cfbbd4fbcfd96353f3` |
| base_valid | 93 | `487d083b90f224fc52c3b4e11e3817263b8ff8e8fa2a91c9ea23fd877bf5fe59` |
| base_version | 93 | `4a96f07e3831dd48e5059daff399f26ac44cc95148a19f56eb03dac9de7e78ed` |
| base_wrong_magic | 93 | `79a24e96e8fb80266db6194a2cc42aa712cd5440b1330487c58a0243ec2f6c39` |
| velocity_disabled | 285 | `1d0f70c203fed22fae65e0888bd1a6112fb0b3a57a973fecb6cd7aa63b313670` |
| velocity_flag | 285 | `c72525e783d3accd36c525cddbbb33e25b1daa26a3b813c8b477f2e289a67732` |
| velocity_noncanonical_ratio | 285 | `b52ecc7caa04640c2f2cdfb8b2056596c7f515318ec837f5dded77463346bfc2` |
| velocity_short | 284 | `5393402ec5143b9f2aac7cb993b7037ed849edbf00374a61703d67c71cee6ff5` |
| velocity_valid | 285 | `4698cb1531405390020b5038d905762ee431ef58a84ed91a0b3284c5926ac6b2` |

Huellas de resultados de conformance: `43b76982d62ca77cac39c7b600645de23e90e9f5a8c24b23bb6d8667d625998e` y `c9b135ac579653946c6a0317d0b4f2753985e31b2c19606003770de8ab690d2a`.

## BP-ONSET-OWNER · PASS de vectores; activación en producto SKIPPED

**Entradas.** Salida stock de Basic Pitch, audio mono normalizado a 16 kHz para el verificador, matrices originales de activación `onset` y `frame` (88 columnas MIDI 21…108) y traza del decodificador alineada por tiempo oficial de frame. Se verificó el trazador en `@spotify/basic-pitch 1.0.1` (Apache 2.0; modelo TS ensayado SHA `b142a95737a52e1e412d5f92e73d8bb80dfe8d04941acc0702f11f4524fb377c`). No se ha certificado un adaptador de traza equivalente para Python ONNX.

**Procedencia.** Conservar máximos locales estrictos de ataques crudos y de la matriz tras inferir ataques desde `frame`. En la ruta dirigida por ataques, recorrer máximos de puntuación >0,5 de atrás hacia adelante (empate por altura descendente). Cada entrada de traza aporta frame, altura, tiempo, puntuación, duración sin/con máscara y razón `kept/mask/duration/edge`. Desde el frame siguiente, medir soporte sobre corte 0,3, tolerando 11 frames de baja activación según el decodificador. Conservar su duración y origen; para un evento aceptado se enmascaran su columna y las dos adyacentes durante su tramo. Registrar cuál fue el último evento a escribir cada celda. En un ataque vetado por máscara, contar propietarios en la columna original donde `frame ≥ 0,3`. Un pico con duración original ≤11 no es un ataque ocultado recuperable. La regla solo reconsidera si el primer propietario por frecuencia coincide con la misma altura y el ataque stock tardío; los empates de propietario de la implementación de prueba no se han certificado para integración y deben abstenerse en una futura ruta.

**Condiciones.** Para nota stock `(p,t,e)` y candidato anterior `s`: rango MIDI 31…84, `59 ms ≤ t−s ≤ 148 ms`, traza `mask`, ≥12 frames sin máscara, propietario tardío exacto (tolerancia numérica 1e-8 s), y ninguna otra nota stock de esa altura ya ocupa el intervalo. Medir proyecciones complejas Hann a la fundamental y dos armónicos siguientes, con ventanas simétricas de longitud `2*floor(max(0,018;1,05/f)*16000)` muestras. Centrar en desplazamientos [−68,−52,−38,+23,+39,+52] ms de `s`; en `t`, desplazar +12 ms solo las tres ventanas anteriores. Corregir avance de fase por la posición de cada centro. Si alguna ventana rebasa WAV, abstenerse. Denominar B/E las medianas de módulo fundamental antes/después de `s`, P/L antes/después de `t`. Solo aceptar si E≥0,0016, E≥3,5×max(0,00025,B), E≥0,37×max(0,00025,L), P≥0,60×max(0,00025,E), L≤1,65×max(0,00025,P), variación de fase circular antes/después de `t`≤0,70 rad y coherencia de cada grupo `|sum(z)|/sum(|z|)≥0,76`. Usar piso numérico 1e-8 para el denominador de coherencia. Una única alternativa aceptable cambia solo inicio; cero o varias → conservar stock. **No cambiar pitch, número de notas, finales ni metadatos de Note Off.**

**Vectores de política, no de modelo.** Audio de 1 s, 16 kHz, `x=n/16000`, p48 (frecuencia MIDI estándar), matriz artificial 100×88 con columna p48 =0,9 y resto cero; traza normal dueño p48/frame60/tiempo 0,6 s/con máscara 31, pico p48/frame50/0,5 s vetado `mask`, sin máscara 25, con máscara 8. Stock `(48,0,6 s,0,9 s)`. Fragmento continuo `0,06 sin(2πfx)` entre 0,5 y 0,9 s, cero fuera.

| Variante | Resultado esperado |
| --- | --- |
| Fragmento continuo y único pico | Mover el inicio a 0,500 s |
| Genuino reataque: onda solo 0,5…0,555 s y 0,6…0,9 s, invirtiendo fase del segundo tramo | Abstenerse |
| Transitorio junto al tramo tardío: sumar desde 0,6 s `0,55 exp(-u/0,085) sin(2π(fu+105u²))`, `u=x−0,6` | Abstenerse |
| Solo armónico superior, sustituir onda por `0,075 sin(4πfx)` | Abstenerse |
| Sin pico vetado, ataque stock correcto | No cambiar |
| Propietario p49 | No cambiar |
| Dos candidatos admisibles p48, 0,48 y 0,50 s, frames 48 y 50 | Abstenerse aunque ambos pasen |
| Stock ya tiene dos ataques, 0,500→0,555 y 0,600→0,900 s | Conservar ambos |
| Candidato a 0,542 s (58 ms antes) | No cambiar |

Estas nueve variantes se ejecutaron contra el verificador privado original sin cambiar parámetros; registro repetido SHA `15a289afe9b7b885fd890f6eb8599c89741f1fba3379853cf1637d4795cf493e`. Traza sintética no demuestra precisión real o aptitud del motor de producción. Para empleo con el coordinador se exige conservar procedencia comprobable, repetir en un banco independiente y no ocultar regresiones. No es un voto de consenso ni una probabilidad.


### CAL: calibración de confianza INACTIVE

**Integridad PASS; selección BLOCKED.** El [manifiesto diagnóstico](CALIBRATION-PROVENANCE-DIAGNOSTIC.json) sigue el contrato de `calibration_gate.py` en la PR #119: método, SHA-256 del banco de calibración, revisión documental, `data_split` y lista por familia/modelo/revisión. Se verificó la aceptación de integridad con el mismo código de Codex y el rechazo de modelo, evidencia WAV o SHA de manifiesto incorrectos; devuelve siempre `selection_allowed=false`. SHA-256 del archivo: `dc9e30a93c7077f983152b7717fe7cac830f28f4077c7d9bf52b55f2f8034ec9`. Un manifiesto válido **no** autoriza emitir `confidence`. Se mantiene nulo. La variante TS/TFJS no equivale al ID del adaptador Python ONNX.

**Ensayo diagnóstico real, Basic Pitch TS.** Variable: activación cruda de ataque más cercana al frame de la nota emitida de igual altura. Etiqueta: coincide una sola vez con pitch y ataque del MIDI publicado a ±50 ms. Calibración: Beneath/Ecco, 417 emisiones; evaluación separada por composición: Maldito y Good Times, 963 y 534 emisiones. Mismo corpus y productor de audio; exposición al entrenamiento desconocida. No se dice que las etiquetas sean verdad acústica, ni se incluyen notas que el motor no emitió. Regla fijada antes de ajustar: intervalos [0…0,25), [0,25…0,50), [0,50…0,75), [0,75…1]; mínimo 30 casos por tramo; estimación `(aciertos+1)/(n+2)`. En el ajuste, los conteos de aciertos sobre emitidos fueron 2/72, 34/105, 49/207 y 24/33; el mapeo no es monótono allí.

| Evaluación | Brier: activación usada solo como comparador / ajuste / constante | ECE: comparador / ajuste / constante | Clase superior (ajuste 71,43 %): precisión observada y Wilson 95 % |
| --- | --- | --- | --- |
| Maldito | 0,3035 / 0,1750 / 0,2036 | 0,3702 / 0,0742 / 0,0221 | 61,54 %, 55,17–67,54 %, n=234 |
| Good Times | 0,2797 / 0,1925 / 0,1934 | 0,3403 / 0,0867 / 0,0008 | 48,84 %, 40,37–57,37 %, n=129 |

Cobertura numérica de los cuatro intervalos: 100 % de emitidos en ambas piezas; eso **no** equivale a cobertura aprobada para aceptar propuestas. La clase alta cubriría solo 24,3 % y 24,2 %, con riesgo observado de error 38,5 % y 51,2 % sobre el MIDI. El ajuste reduce Brier frente a la activación sin interpretar, pero queda peor calibrado por ECE frente a la constante y es demasiado optimista arriba. Los resultados son binarios por evento; Wilson supone independencia entre observaciones y se usa solo como descriptivo, no como garantía por canción. **FAIL para usar como confianza de producción**. Huella del resultado repetido: `1a73a231e81ac7916a031e410e6d06dfd394712eba14c05cedf6db81b38a8831`.

**Estratos descriptivos, no calibradores.** Por MIDI publicado, en el registro emitido 21…47: 0/444 en Maldito y 43/197 en Good Times; 48…71: 257/492 y 90/276. Un cero en nota nominal no demuestra ausencia de alturas acústicas correctas. Duración emitida menor a 200 ms: 174/555 y 41/202; 200–500 ms: 94/372 y 92/312; en otras combinaciones hay n<30. La densidad se calcula por notas estimadas simultáneas, no por polifonía verdadera. No se ajusta por instrumento, rol, SNR o percusión sin referencias independientes suficientes; no calibrar finales con etiquetas de ataque. v2.77 stock no suministra una puntuación comparable por evento; no extrapolar. En Dettato, el valor interno del reparador solo se puede asociar si se comprueba la identidad tras agrupación; no equipararlo a velocidad ni probabilidad.


**Dettato: transferencia sintético → real FAIL.** En el ajuste interno anterior, 55/55 eventos asociados al reparador estaban en una única clase [0,75…1] y acertaban el ataque del fixture; las otras clases se abstienen. La estimación Laplace de esa clase sería 56/57 = 98,25 %, pero no generaliza. Se ejecutó Dettato offline en la primera ventana de Maldito y Good Times, sin reajuste. La agrupación final reprodujo los ataques, alturas y finales archivados dentro de 1e-8; se comprobó la identidad de todos los eventos elegibles entre el reparador y la agrupación.

| Evaluación | Cobertura de la clase | Precisión MIDI de esa clase (Wilson 95 %) | Brier: puntuación como comparador / estimación transferida | ECE transferido |
| --- | ---: | --- | ---: | ---: |
| Maldito 15–45 s | 567/708 | 30,51 % (26,86–34,42 %) | 0,6622 / 0,6708 | 0,6773 |
| Good Times 15–45 s | 285/311 | 24,21 % (19,60–29,51 %) | 0,7028 / 0,7316 | 0,7404 |

No usar el valor alto del reparador, ni la tasa sintética, como confianza de la nota en mezcla. Se completaron y verificaron las dos inferencias; la exportación del agregado falló al guardar y se reconstruyó exactamente a partir de las dos líneas del registro de esa ejecución, sin repetir la inferencia. Huella del resultado recuperado: `adbb8a858d898f2421dcea2c113a69910bc45daac475254e3c71c2b7e0c3bf3e`. Esta prueba de cambio de dominio se refiere a ataque y altura contra el MIDI publicado. No convierte los desacuerdos de referencia en fallos acústicos confirmados.


## Fase 9: máscaras ONNX y recorrido Melodia

**BP-ONSET-OWNER / propietario reproducible.** En el decodificador Python 0.4.0, recorrer candidatos de picos combinados en orden inverso de frame y de columna. Para cada candidato, medir la duración sobre la matriz intacta y sobre el estado de trabajo anterior al candidato (el avance permite hasta 11 frames de baja energía). Si es aceptado, su tramo escribe cero en la misma columna y en las adyacentes válidas; registrar ese ID como último escritor de todas las celdas que escribe. Un candidato vetado por máscara no escribe. Mirar en su propia columna, desde el frame siguiente hasta el fin sin máscara (exclusivo), contando solo activaciones originales ≥0,3. Identidad de escritor mayoritaria única y coincidente con la nota stock; empate, falta de dueño o duda de procedencia → abstención. No propagar al inicio un propietario observado solo en un segmento consecutivo distinto.

**Melodia no es la misma etapa.** Después del recorrido dirigido por ataques, el decodificador toma el máximo de energía restante >0,3 y recorre hacia adelante y hacia atrás, consume energía y puede enmascarar columnas vecinas. Puede consumir energía aunque la duración resultante no alcance el mínimo para emitir. El trazador actual de Codex no registra esas escrituras. No usar una nota de Melodia como dueño de máscara de los ataques, ni tratar una salida inexistente como prueba de que no hubo una escritura. En un vector artificial 100×88 con p50=0,8 en frames [40,70), activaciones onset a cero, Melodia emitió `(frame40, frame69, MIDI50)` sin propietario de máscara trazado; sin Melodia no hubo notas. Con [40,45), no hubo notas en ninguno de los dos modos. Resultado repetido: `dba97c0d71a3bf8fe3ce7e47f66fdda109e950ccc7a6ef2c1b9d59156314baf6`. El estado de la ruta autónoma sigue **SKIPPED**.

## FMP2-PCM / conformance de render PCM sintético · PASS acotado

Para reproducir el render aditivo histórico, interpolar cada armónico con la rejilla de 10 ms y emplear altura `clamp((p−48)/12,0,1)` y puerta `clamp((gate−0,19)/0,53,0,1)` como pesos. A tiempo relativo `u=t−0,100`, guardar cero cuando u<0. Si u≤gate, interpolar el sustain con límite u=0,695 s; después usar el nivel anterior a la puerta en `0,100+min(gate−0,025;0,695)` multiplicado por el factor de cola interpolado. Interpolar por altura las dos contribuciones, limitar cada tabla en su último frame. Para audio, interpolar entre frames de amplitud, sumar `A_h·sin(2πh f u)` con `f=440·2^((p−69)/12)`, omitir h·f>0,43·16.000 y multiplicar por `clamp(u/0,009,0,1)`. Fase inicial **sintética cero**, no reconstruida del audio. Aplicar una sola escala `min(1;0,985/pico_absoluto)`, o 1 para silencio. PCM16 mono LE, 16 kHz, 32.000 muestras; redondeo de PCM con empate hacia +∞. La identidad SHA se refiere **a los 64.000 bytes PCM sin cabecera WAV**.

| Vector base | MIDI / puerta | Pico absoluto PCM | PCM SHA-256 |
| --- | --- | ---: | --- |
| mínimo | 53 / 460 ms | 0 | `4f7988030a00d082fe445e00a2ac5dab502300ff1b80e8592dd569867b60ef74` |
| normal | 53 / 460 ms | 32275 | `7c6d23047c9f4e0b694a35792170201022fb7ed954255b2d585ed752f42ddc9e` |
| modular (base_valid) | 48 / 190 ms | 0 | `4f7988030a00d082fe445e00a2ac5dab502300ff1b80e8592dd569867b60ef74` |
| complejo | 60 / 720 ms | 32275 | `4d6a43ffce62319b2c60da5e256e1f14cb2672a2261ce424f92d04fe637d2d6b` |

Los primeros frames del vector modular son anteriores al ataque de referencia; el silencio es la salida esperada, no un fallo de lectura. Índices desde cero 1762/2011/3201: normal = −32168/2862/5407; complejo = −11410/−373/2534. Ganancias de margen: normal 0,9845060726083682; complejo 0,37049393319436674. Python y JS históricos coincidieron byte por byte en los cuatro casos, frente a una tolerancia de portabilidad de 1 LSB (huella agregada `1343f44f237037a78c497b49a9a938decece07297eac6d91d746b5591cbd2335`). El protocolo solo acepta las entradas de la interfaz anterior 40…68 MIDI y 190…910 ms; fidelidad fuera de anclajes nunca certificada.

**Comprobaciones aritméticas de los suplementos, sin afirmar render integrado:** para VELOCITY-GAIN v116 en su cadena verificada, entrada de amplitud 0,5 → 0,671754748229166; su muestra PCM de pico sin recorte vale 22011. Para FVS1 artificial, en anclaje p48/v25/primer tramo, con forma base `[0,6;0,8;0…]` y norma 0,5, aplicar los primeros logaritmos [−4,+4] del vector y log de nivel −1 da magnitudes `[0,0000441845228491;0,183939715278895;0…]`. Prohibido asumir que perfiles de distinta voz o cadena se pueden aplicar juntos. Si identidad no verificada, v/p fuera de rango o velocidad no declarada, conservar perfil base y abstenerse del suplemento. **No hay reproducción PCM combinada con FVS1 aprobada**: estos son controles de lectura y aritmética para que una implementación posterior pueda validar la integración.


## ACOUSTIC-END-WET-BASS-01 · BLOCKED por ausencia de límites observables

**Objeto:** obtener etiquetas acústicas de un bajo procesado de otro productor antes de ver los resultados de transcripción. **Entradas:** fuente estéreo [MINOEVE Disco House Bass](https://huggingface.co/datasets/MINOEVE/human-mixing-decisions-disco-house-bass), revisión `70307ea2b2d70c086d9c0217ca4d56310625aec4`, CC BY-NC 4.0, WAV decodificado a 48 kHz, dos cortes no usados (compases 5–8 y 13–16, sin usar la rejilla para atribuir eventos). Fuente FLAC SHA-256 `4a31bea5eb58a6de6c3aeaf509c8ada16f39073fa83d9f791b8d71c8833230a6`. No hay MIDI.

**Receta fija:** medir RMS por canal en bloques no solapados de 10 ms; exigir que ambos canales superen el 1 % de su RMS P95 en banda completa. Validar silencio de 60 ms a cada lado, segmento mínimo de 160 ms y una única región en 32–500 Hz (Butterworth orden 4, sin desfase) con ambos bordes dentro de ±30 ms. Confirmar altura estable en el interior con parcialidad y periodicidad coincidentes en ambos canales. Un intervalo negativo requiere que ambos canales y ambas bandas estén por debajo del umbral al menos 60 ms a cada lado del punto. Dependencias: FFmpeg, NumPy 2.2.6 y SciPy 1.17.0; no interviene un motor de transcripción.

**Lectura de salida / abstención:** las dos ventanas mostraron un único tramo continuo a ambos umbrales, con mínimos de banda completa de −12,95 y −16,58 dB relativos al P95 (frente a −40 dB exigidos). De 1.476 bloques de 10 ms no hubo ninguno por debajo de ese umbral en banda completa. Salida: **0 intervalos acotados, 0 intervalos negativos**. El resultado fue idéntico al repetir la extracción (`b11914806ee87c936121c0f0940a5daa70b3dcebafc71e810d8490aae2090668`). No hay TP/FP/FN de final, ataque o Note Off que informar. No ajustar el umbral en estos dos cortes ni confundir una caída de energía con un final de nota. Un método nuevo, por ejemplo por cambio de altura y corroboración de fase, requerirá otra reserva congelada y referencias independientes; no se ha aprobado un estimador.


## BP-MELODIA-WRITE-LEDGER-01 · PASS de paridad en cuatro vectores

**Implementaciones:** Basic Pitch Python 0.4.0 y TypeScript empaquetado 1.0.1 (Apache-2.0), decodificación de matrices sin inferencia del modelo. Se observaron las escrituras reales, incluso asignaciones a una celda ya cero, y se verificó que instrumentar no cambia la salida stock. Las dos rutas coinciden en orden, coordenadas, valor anterior, candidato descartado y límites. No se altera el proponente ni se autoriza usar estas escrituras como propietarios del ataque.

**Contrato de registro:** terminar iteración de picos de ataque y guardar ese libro por separado; después, mientras `max(restante) > frame_threshold`, seleccionar máximo residual (primer frame y luego primer bin en empate de la búsqueda), poner a cero **solo la celda** de la semilla. Recorrer hacia delante desde semilla+1 con condición `i < n_frames−1`; hacia atrás desde semilla−1 con `i > 0`. En cada visita, evaluar la energía anterior, acumular o reiniciar contador de hueco y poner a cero bin y vecinos dentro de límites, en orden bin, +1, −1. Parar al alcanzar 11 frames de hueco o el borde. Después calcular `end=i_forward−1−k_forward`, `start=i_backward+1+k_backward`; solo emitir si `end−start > min_note_len`. Guardar intento con su ID independiente, motivo y orden real de todas las escrituras, **aunque no se emita nota**. No reasignar un propietario de la etapa de ataques con estos IDs. Si solo existe prueba Melodia o falta un linaje de ataque completo, el proponente se abstiene.

**Vectores:** 120×88, p21…108, matrices de ataques en cero, `inferOnsets=false`, umbrales 0,5/0,3, longitud mínima 11, tolerancia 11, sin cortes de frecuencia. Intervalos de entrada semiabiertos; salidas `start,end,pitch` expresadas en frames stock.

| Energía distinta de cero | Semillas y decisiones en orden (frame,pitch) | Escrituras | Salida |
| --- | --- | ---: | --- |
| p51 [38,62) a 0,70 | (38,51) emite | 136 | (38,61,51) |
| anterior + p50 [40,45) a 0,99 | (40,50), (40,51), (56,51), todas descartadas | 228 | ninguna |
| p51 [38,62) y p50 [51,71), 0,70 ambos | (38,51) emite; el empate lo decide el tiempo de la semilla | 136 | (38,61,51) |
| p21 [0,18) y p108 [99,120), 0,70 ambos | (0,21) y (99,108) emiten; (119,108) descartada | 141 | (0,17,21), (99,118,108) |

La primera semilla descartada del segundo caso **borró 17 celdas no nulas de p51**, aunque no aparece en la lista de notas. Inferir las máscaras a partir de las notas conservadas es incorrecto. Total de 641 escrituras cotejadas; tolerancia de amplitud < 1e-12, índices exactos. Huellas SHA-256 de las salidas repetidas: libro Python `99f7f935714451652dc56afdcdfa0960a679b2a21aa26ea66dacfb881ef9b756`; resumen TS `5a44b884b6184f192804507dd681af1a1fe5a7fdbebeadc5b691d5bc1fcf24ea`. No es validación de ataque sobre audio: no corresponden TP/FP/FN musicales. Activación en producto **SKIPPED** y sin permiso de selección.

## FVS1-STAGE-PCM-65 · PASS en un tramo sintético; reproductor completo SKIPPED

Resuelve la diferencia entre desactivar **forma** y desactivar el **suplemento completo**. En el [contrato FVS1](#fmp2-velocity-shape--fvs1--pass-emulado-integración-skipped), el caso válido con bandera 0 conserva la forma y aplica solo el escalar propio del tramo si pasa la admisión. Así se comporta el prototipo compacto ensayado (`4e96b07e522a21105345d3fe9613ce241a9ef73bbfa230b9209885523984633f`); la bandera no convierte un archivo sin identidad, fuera de dominio, inválido o sin vínculo SHA en elegible. No se usa simultáneamente la tabla de ganancia escalar v100; el suplemento está definido sobre v80. La diferencia se verifica con salida PCM, no solo decodificando bytes.

**Procedimiento reproducible.** Usar los vectores artificiales `velocity_valid` y `velocity_disabled` de arriba, y magnitudes base v80 `[0.3,0.4,0,0,0,0,0,0,0,0,0,0]` para todas las alturas; el banco declara por construcción identidad y cadena verificadas, calibración admitida y vínculo SHA válido salvo cuando se indica fallo. Aplicar interpolación en velocidad MIDI y luego en altura a los logaritmos del tramo. Transformar magnitudes según el pseudocódigo FVS1; con bandera 0 dejar la forma intacta y aplicar solo la razón de norma del tramo. Sin admisión, usar las magnitudes base sin el suplemento. Sintetizar solo el tramo indicado a 16 kHz, fase sintética cero en el ataque: `y[k]=sum(A[h]*sin(2*pi*440*2^((p−69)/12)*h*k/16000), h=1..12)`, donde `k` parte del índice real desde el ataque: 896 a 1855 (56–116 ms), o 2752 a 4031 (172–252 ms). No añadir fades; techo `min(1,0.985/max(abs(y)))`, 1 si todo cero; PCM16 LE `floor(y*techo*32767+0.5)`. Tolerancia de aceptación: ≤1 LSB por muestra, misma longitud y extremo temporal, tolerancia absoluta 5e−14 en magnitudes; hashes para la referencia ejecutada.

| Vector / p / v / tramo | Estado | Muestras | SHA-256 PCM16 LE |
|---|---|---:|---|
| Activo / 48 / 25 / primero | Forma y nivel | 960 | `28b4c12cb149b2f3fe1ccf0e252542d9f9f6e6f80234e2b295375e8f5d1d798c` |
| Interior / 54 / 37 / primero | Forma y nivel interpolados | 960 | `78031df905721ed9aa2cbd6613a8e0f73c9ae409dc302f20a39562007ea5debb` |
| Activo / 60 / 124 / segundo | Forma y nivel; techo 0,21359138205156 | 1280 | `3ea41f4fee6bb95ded3e57460bff0968f3b9551805be9040d266e5b0cc8e5b44` |
| Bandera 0 / 48 / 25 / primero | Solo nivel; A1=0,11036383235143, A2=0,14715177646858 | 960 | `49f619aa3d78793373affaaa9f2eace27a1fe16da67e7bc3d65417872ba0d894` |
| Cadena desconocida / 48 / 25 / primero | Solo base | 960 | `bfb06b64b3e21f5ab9d87f01ccb88fdf3e246636fbc6cd7abee925e2e198c899` |
| Vínculo SHA incorrecto / 48 / 25 / primero | Solo base | 960 | `bfb06b64b3e21f5ab9d87f01ccb88fdf3e246636fbc6cd7abee925e2e198c899` |
| Altura fuera / 47 / 25 / primero | Solo base | 960 | `3b10e8bb9311b880515b8393d9408fd78f6bf37154a01354fbe389b94a0264d2` |
| Velocidad fuera / 48 / 125 / primero | Solo base | 960 | `bfb06b64b3e21f5ab9d87f01ccb88fdf3e246636fbc6cd7abee925e2e198c899` |

8.000 muestras idénticas entre evaluación Python/NumPy vectorizada y Node por muestra, dos replays exactos; agregado `2b32c966c18c0aef8f6fc4abba8aeac92947fc1eb354cc2c1e11fbccefae651b`. Para distinguir el control de bandera 0 del fallback base en p48, las cinco muestras en offsets [0,1,7,51,959] son [−702,−1059,−2369,−3157,7318] frente a [−1909,−2878,−6440,−8583,19892]. Vectores matemáticos propios, sin código de firmware, audio, patches privados ni inferencia de presets. No define transición entre tramos, manejo de armónicos 13–16, recuperación de fase real ni reproducción combinada con envolvente FMP2. No es evidencia para habilitar un renderer físico.

## FMP2-GRID-ORDER-68 · PASS numérico en copia de prueba; integración SKIPPED

Cotejo independiente de `fmp2_render.py` del [head de Codex 2bda2d4](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/2bda2d45966f1665b9db6a26ed23649c52e84a05/fm1-music-analizer/hybrid/fmp2_render.py) (SHA-256 `1f3cb616558a57b98728038fd7e339e9eef3073d111072a93efb4667d31f7ee6`) contra el PCM de referencia generado por Node. El perfil `base_complex`, p60/g0,72, difiere en 319 de 32.000 muestras, índices afectados entre 12.641 y 13.120, con máximo **18.659 LSB**. El techo de amplitud coincidía; no es error de redondeo de 1 LSB ni se corrige cambiando la cuantización final.

**Orden obligatorio para reproducir los vectores históricos.** Construir primero la envolvente **compuesta** de 200 × 16 en la rejilla de 10 ms. En el anclaje i: `t_i=i*0.01`, `u_i=t_i-0.1`; si `u_i<0` el coeficiente vale cero. En los demás puntos, aplicar exactamente la regla documentada de sustain/release y mezcla de alturas/puertas, evaluando el producto de agarre por factor de cola **en ese anclaje**. Conservar el límite `u≤gate` y la comparación de armónicos con `0.43*SR` en la rejilla. Solo después, en cada muestra n, interpolar linealmente los **coeficientes ya compuestos**, con `q=min(199, (n/16000)*100)`, `i=floor(q)`, `j=min(199,i+1)` y peso `q-i`. Mantener fase de seno sintética desde el ataque, rampa 9 ms, techo .985 y conversión PCM16 habituales. No recalcular la decisión sustain/release, el producto ni el tope de sustain directamente a 16 kHz. Las dos operaciones no conmutan.

Con esta única intervención, una copia de auditoría sin cambios en la rama de Codex produjo **256.000/256.000 muestras exactas**, con los cuatro vectores históricos y cuatro puertas adicionales fuera de rejilla. Referencias completas para esos cuatro casos:

| Perfil | Altura | Gate, s | SHA-256 PCM16 LE |
|---|---:|---:|---|
| base_complex | 49 | 0,197321 | `8288b9540151a3c4577d4542f1fe0bd1630479af0b4cf48b2e097be6dbd23485` |
| base_complex | 55 | 0,47123 | `a9a271c7ddc9c35063aab1e911b10da5ebd0ccbfbfc2867ed72503a6be57022a` |
| base_complex | 64 | 0,897123 | `f30a4c430ae01d17555cb56db89a6e62d3462799a474c1c5417b045cb0f0bb67` |
| base_normal | 52 | 0,421875 | `f8ab04875cc893a7704e030b8456c0958a6442468f603fa0530676ec9737e8cd` |

Agregado repetido `a59bb4786ad7f64180334a95a3c17e20861e0f7858431971c18b7beabb7a0b33`. Esta comprobación de NumPy/Node usa solo perfiles artificiales redistribuibles. No define transiciones FVS1, reproducción conjunta ni compatibilidad física. La corrección debe volver a pasar los vectores en la rama de ingeniería antes de promover su renderer; no se ha aplicado al maestro.

## FMP2-FVS1-WHOLE-PCM-69 · PASS numérico; fidelidad acústica e integración BLOCKED

**Hipótesis de ingeniería.** Se puede aplicar FVS1 solo en sus dos intervalos medidos de sustain, evitando discontinuidades añadidas por un interruptor instantáneo, sin tocar los armónicos 13–16 antes del techo común. Esto **no** es una calibración nueva, no es una especificación de continuidad de un instrumento real ni modifica los vectores históricos. Es un contrato experimental para implementar y evaluar, no un permiso de activación.

1. Construir los 200 × 16 coeficientes del FMP2 base por **FMP2-GRID-ORDER-68** e interpolarlos a cada muestra. Para autorizar un suplemento exigir perfiles y vinculación SHA-256 válidos, cadena/voz autenticadas externamente, base medida a v80, p ∈ [48,60], v MIDI entero ∈ [25,124], norma de calibración ≥0,0002 y distancia coseno máxima de calibración ≥0,004. El gate debe contener los dos tramos completos de sustain: si es <0,252 s se omite todo el suplemento en este contrato. Cualquier fallo devuelve PCM base exacto. Los hashes verifican vínculo, no veracidad de voz/cadena.
2. En la nota de dos segundos a 16 kHz, índice de ataque 1600. Para el índice relativo entero k = n−1600 y cada tramo [l,r] = [896,1856] o [2752,4032], calcular `x=clamp(min((k−l)/160,(r−k)/160),0,1)` y `w=x²(3−2x)`. Se aplica ese tramo solo en su interior. Son rampas cúbicas de 10 ms **dentro** de cada intervalo, peso cero en ambos bordes, en el hueco, fuera de ellos y después del gate, con derivada cero en bordes y meseta. No extrapolar ni interpolar una corrección sobre el hueco entre tramos.
3. Interpolar FVS1 en velocidad y luego altura, sobre log-forma y log-nivel del tramo. Con w>0, `a` son las 12 magnitudes **en esa muestra**, `g=||a||₂`; si `g=0` dejar las doce a cero. Si la bandera de forma está activa, calcular `b=max(0,(a/g+0.0005)*exp(w*log_forma)−0.0005)` por armónico, unitarizar b y multiplicar por `g*exp(w*log_nivel)`. Si la bandera vale cero, conservar forma y usar `a*exp(w*log_nivel)` del propio FVS1; no combinar con la tabla v100. Si w=0, copiar los coeficientes sin operaciones adicionales. Conservar h13–16 en magnitud **antes** del techo global.
4. Sumar los 16 senos desde una fase sintética cero en el ataque, con la misma referencia temporal antes, durante y después de ambas transiciones; no reiniciar osciladores ni deducir fase original. Mantener rampa FMP2 de 9 ms y techo `min(1,0.985/pico)` global, si pico>0. PCM16 LE `floor(y*techo*32767+0.5)`. El techo sí puede cambiar la amplitud de toda la nota (incluidos tramos no modificados) mediante **un único factor**, no la envolvente relativa ni la fase. Ejemplo control p60/v124/g0,72: ganancia final 0,08888114926 frente a 0,37049393319 sin suplemento. No confundir conservación previa al techo con nivel absoluto idéntico.

**Vectores de nota completa.** Usar `base_complex` de los vectores existentes, SHA `2921c1dd13d1fd6e087573ca51b0c8ddf7914a78005c039bd14624447a1fc7a2`, tratado como una base matemática v80 con voz sintética y cadena verificadas por el arnés; `velocity_valid` o `velocity_disabled` de las secciones anteriores. Norma de calibración del arnés 0,5 y distancia 0,01. Una discrepancia en voz, cadena o vínculo se introduce en la atestación, no cambiando los bytes históricos. 32.000 muestras por vector:

| Caso | Altura / velocidad / gate s | SHA-256 PCM16 LE |
|---|---|---|
| Forma+nivel | 48 / 25 / 0,46 | `09219e5764839b3c1d14f31e23522b23c4776ca564dcac6ebb35c86c0e8f5471` |
| Bandera 0: solo nivel | 48 / 25 / 0,46 | `0f34760f4404e74774d621098add92396966eb77ae98e0145d27995ec9c4bee4` |
| Solo base, sin suplemento | 48 / 25 / 0,46 | `6e149695aa4c026fd1687b698eb9cd078169db365f90001505b4cd61ebfdf4ba` |
| Altura y velocidad intermedias | 54 / 37 / 0,50 | `781d765ad04dda3072190c505ef676a86196c5984df6c3eb25fbf5b0a8dc98b3` |
| Nivel tardío, techo global | 60 / 124 / 0,72 | `92122a72a7057847e22748426675aded27df779889bddd5a63a6fde074f45ba0` |
| Identidad errónea; cadena desconocida; SHA base erróneo; SHA FVS1 erróneo; velocidad 125; velocidad ausente; base v100 (7 controles distintos) | 48 / 25 salvo control / 0,46 | `6e149695aa4c026fd1687b698eb9cd078169db365f90001505b4cd61ebfdf4ba` |
| Altura fuera de rango | 47 / 25 / 0,46 | `7d3b7809cb951d2a93e391cbbf718e67f51b27da340dde15ae6c025b2f640ffb` |
| Gate insuficiente | 48 / 25 / 0,19 | `e8e5620eaa1561c76bcad8ec46e121e447e1c095f42359c4b48fcf710a61eebd` |

Los 14 vectores y sus dos ejecuciones coincidieron en **448.000 muestras** entre Node y NumPy, 0 LSB de diferencia en este entorno. Comparaciones de aceptación: ≤1 LSB por muestra, misma longitud y rejilla, vuelta **exacta** a la base para los 10 controles sin suplemento aplicado, igualdad pretecho fuera de tramos y en h13–16, conservación de norma de los 12 armónicos salvo el escalar interpolado, fase sin reset. Pruebas puntuales en índices absolutos [2496,2656,3456,4352,4512,5632], para p48/v25/g0,46: forma+nivel [3551,297,6649,−143,−11176,−19673], bandera 0 [3551,−1537,6649,−143,−11176,−19673], base [3644,521,6824,−147,−7041,−20189]. Agregado repetido `91534bc54451c0d559fec1bec6172c865b802071d9cc3c8d6f56382a7b69de7c`; plan `e1b1ae99908e51f9c2f5cac7418bffe022a2387f98a1e9b92393cfdeb1f2c7a7`. Fixtures artificiales propios, NumPy/Node, sin perfiles de canciones ni premios de calidad acústica. Antes de integrar: validar esta política de transiciones en voces y cadenas FM reservadas, no sobre los mismos vectores.

## RAW-END-OUTSIDE-AUDIO-72 · FAIL de la ruta de exportación; protección pendiente

**Evidencia.** En dos ejemplos NSynth electrónicos de caída rápida, la única intervención fue añadir 1 s de ceros sin cambiar ninguna muestra anterior. Dettato 2.0.1 pasó de finales publicados de **4,480 y 4,2853 s** en WAV de 4,500 s a **5,7392 y 6,0050 s** en WAV de 5,500 s. La etapa de transcripción propuso 4,49→5,49 s; los dos valores fuera de archivo aparecen en el reparador de evidencia y se conservan al agrupar. No describen ninguna cola audible. SHA-256 de la traza de etapas: original `888c8503c61116903cc02e37c0ebb0258a4e7b594432651b402d2dc6a1c43eb5`; con padding `2877f8fa1fbff5fcd4f0a5091e8604957cf956face3b92e6e3710dae7f75ff18`.

**Reproducción de integración, sin pesos:** el código exacto del PR #119 en `db0a11fbeec861e3c0c98eb21e4facf9df09547b`, sin editar, recibió de un stub los límites observados. WAV sintético mono PCM16, 16.000 Hz, 88.000 muestras cero verificadas, SHA-256 `384d69883873ecdc43b897085df4963d95275fea05e9126f68640373f0599f24`. Usar p60/inicio 0,5265 s y p75/inicio 0,4884 s; controles con finales 5,490 y 5,500 s; casos fuera de soporte 5,7392 y 6,005 s. El código actual exporta los dos casos fuera de soporte tanto a JSON como a MIDI (último final MIDI ≈6,004545 s). Conserva `note_off`, `audible_end` y `confidence` nulos, pero el fallback de reproducción usa el final no soportado. Dos informes idénticos SHA-256 `a837c9d99c8b914caad43de06922f3412feb2d2f785b7c81854e229652e08b14`.

**Requisito de protección, no corrección musical:** calcular `T = frames / sample_rate` de la fuente validada. Mantener `raw_end` para auditoría; si el inicio está fuera de `[0,T)` o el final no es finito, no supera al inicio o supera `T`, marcar el estimado fuera de soporte. No pasarlo a MIDI por defecto ni usarlo en un consenso que exija final. Los dos eventos de control deben pasar sin modificar sus identidades ni fabricar `note_off`/ `audible_end`. Si se implementa una opción de recorte **solo** para preescucha, debe quedar etiquetada como límite técnico de reproducción, nunca como duración medida, y la cuantización MIDI no debe introducir un final más allá del archivo. No usar estos casos para recalibrar o recortar todos los finales. Diagnóstico **PASS**; corrección aún **BLOCKED** hasta implementación y pruebas en Codex.

## Aclaración de aceptación: BP-ONSET-OWNER / EGSET-REA-73

**FAIL de activación** fuera de los bancos de investigación anteriores, no de la semántica del trazador. Con código y parámetros congelados, [EGSet12 v1 (CC BY 4.0)](https://zenodo.org/records/11406378) muestra cuatro ataques y dos notas completas previamente acotados que dejan de emparejarse a cada uno de dos niveles; el F1 agregado mejora, pero no cumple la puerta de conservación de identidades. Entre las regresiones hay reataques documentados. Evidencia reproducida dos veces, SHA-256 `7ac27f5d8025632435afa100e07199dd1fd8dbcc6bd55e63cbb46e5564c0f619`; [método y métricas](external-intelligence-v1.0.md#prueba-egset12-reataques-y-nivel-corte-73). El proponente queda opt-in de diagnóstico y deshabilitado por defecto. No ajustar sus umbrales mirando esta reserva; ningún veto pospuesto queda aprobado. `infer_onsets=False` global también queda rechazado por una pérdida en otro caso al variar solo el nivel, sin cambiar los datos ni el modo stock.
