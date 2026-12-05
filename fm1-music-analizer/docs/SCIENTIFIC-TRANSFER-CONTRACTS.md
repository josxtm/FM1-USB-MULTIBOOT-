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

## RENDER-SUPPORT-75: final operativo de una fuente de tracker (sólo QA)

**PASS** para el banco documentado; **BLOCKED** para estimar finales en WAV sin proyecto. Permite cotejar la duración contra la contribución audible técnicamente medible de una fuente determinada, sin cambiar las referencias originales. No infiere MIDI Note Off, umbral perceptual, identidad instrumental ni final de otras fuentes. [Evidencia, latencia y límites del banco](DOT-TO-CODEX-HANDOFF.md#36-electronic-sentience-pitch-75-y-render-support-75).

- **Entradas:** proyecto y renderizador congelados, canal identificable, disposición PCM demostrada, muestra de longitud finita sin bucle y mapa de altura/tasa conocido. Para el IT de prueba: muestra 8, 4.774 muestras por canal, 44.100 Hz a la nota tracker 60 (base cero); libopenmpt 0.7.13 con ráster estéreo de 48.000 Hz, float32. Obra de [Alpha C](https://modarchive.org/index.php?query=168296&request=view_by_moduleid), Attribution–Noncommercial–Share Alike según ficha. Los archivos fuente quedan fuera del repositorio.
- **Procedimiento:** en una copia de diagnóstico distinta, reemplazar exclusivamente las muestras PCM de esa fuente por cero digital según su codificación, conservando longitud, mapa de notas, tempos, metadatos, efectos y demás muestras. Renderizar en solo el mismo canal del original y de la copia desde el inicio del proyecto y exigir igualdad de la traza de órdenes. No comparar render normalizado al final con uno sin normalización. Usar por frame el máximo absoluto de los dos canales de la resta. Buscar el último frame con amplitud estrictamente superior a (10^{-4}) del pico local, entre disparo y siguiente disparo de esa muestra (incluido el contexto fuera del recorte de puntuación). El final es el primer índice tras ese último frame.
- **Activación sólo de la referencia:** el soporte termina al menos 40 ms antes del siguiente disparo y coincide dentro de 1 ms con `samplen / C5Speed * 2^((60 - nota_tracker_base_cero)/12)`. Debe haber ataque en los primeros 2 ms de la contribución medida (índice del primer frame sobre el umbral <96), pico >0,01 en este banco y trazas idénticas. Si no se conoce la identidad del PCM, hay dependencia simultánea entre fuentes, nada supera el umbral, no hay contexto posterior, hay solapamiento o el soporte discrepa del reloj del sample, abstenerse. La salida es `operational_end_s` con criterio y procedencia, no una edición de la salida del motor.
- **Controles numéricos:** cada fila `[A,B,C,índiceFinal,estado]` define una contribución de amplitud unitaria para índices `0..A-1`, cero hasta `B-1`, agotamiento esperado `C/48000` s, traza idéntica y ataque válido. Vectores: `[4800,6720,4800,4800,"SUPPORTED_IF_TRACES_IDENTICAL"]`; `[4800,6719,4800,4800,"ABSTAIN"]`; `[4847,6767,4800,4847,"SUPPORTED_IF_TRACES_IDENTICAL"]`; `[4849,6769,4800,4849,"ABSTAIN"]`; `[3360,7200,4800,3360,"ABSTAIN"]`. SHA-256 de la lista JSON compacta UTF-8 y un LF final: `59cd18106f6936348326996bf76b3d4736db82715307cb1cde77e3a3905dfd3a`. Los ejemplos evitan la frontera flotante exacta de 1 ms. Si la traza difiere, se abstiene en todos.
- **Resultados:** 12/24 finales corroborados así en el banco; 12 abstenciones. Doble réplica exacta SHA `5c1fc8a9e9a3b69c06546f2f18e2f6cfc6dd7bc2c351001615750a9dc6aeba5d`. Dettato 4/12 (solo) y 3/12 (mezcla nativa) a ±50 ms conservando coincidencia de ataque, con errores tanto tempranos como tardíos. No desplegar corrección ni desplazar finales globalmente. Ningún cambio sobre el maestro ni la PR #119.

## STEREO-TAP-UNMIX-77: separación condicional de un eco antes de medir la nota

**PASS para restaurar el bus seco en este dominio acotado y con abstención. BLOCKED como filtro general o corrector automático de finales.** No es un estimador de MIDI Note Off ni de audibilidad. Sólo para material con procedencia que declare voz seca idéntica en L/R y como única diferencia un eco lineal de una sola copia, mismo retardo en ambos canales y ganancias diferentes, sin realimentación. No inferir esa procedencia de la forma de onda: una repetición interpretada/paneada puede imitar el modelo. Cuando se quiere conservar el efecto artístico, no procesar el archivo original; como máximo crear señal diagnóstica separada.

- Entrada: matriz estéreo de muestras finitas float32 a 16 kHz, identificación explícita del enrutamiento. Trabajar en float64 para ajuste. Modelo: `L[n]=x[n]+a*x[n-d]`, `R[n]=x[n]+b*x[n-d]`, extensión por cero; `U=L−R`.
- Abstención inicial: procedencia ausente, soporte insuficiente, estéreo correlacionado con `norma(U)<0,08*norma(L)`, datos degenerados. Ordenar hasta 64 picos locales de `abs(correlación(U,L))` para lags candidatos de 1200 a 6499 muestras (picos internos). Para cada d ajustar `L[t]=g0*U[t+d]+g1*U[t]` por mínimos cuadrados (`rcond=1e-8`) en bloques alternos de 1600 muestras. Confirmar error RMS relativo por norma ≤0,001 en bloques del ajuste y fuera del ajuste. Exigir `a=g1/g0`, `b=a−1/g0`, ambos en [0,06;0,80] y `abs(a−b)≥0,16`.
- Con exactamente un d admitido, calcular salida diagnóstica `x=L−g1*U`; exigir que reconstruye L y R con residual relativo máximo ≤0,001 en todo el soporte (divisor `norma(L)`). Cero o múltiples candidatos: abstención sin modificar muestras ni notas. No recortar al tiempo d y no alterar las referencias.
- Vector redistribuible puro: 24.000 muestras float32, todas cero salvo `x[2400+i]=(((i*73+19)%127)-63)/128` para i=0..5999. Construir L/R en float32 con cola desplazada d=2048; a=0,625 y b=0,125. SHA-256 estéreo intercalado little-endian `75a4d52f5a7ae36d6da5288ee4bf7b47ec7fa9a22a79162d609b718b4fd90245`, d esperado 2048, a y b con tolerancia numérica 1e-7, PCM seco float32 `89fb5f009dc887e46e75dd223ac1ac040e7628694c09c65a27c5ed6fbdb9dcf5`. El mismo vector con procedencia desconocida no se toca. Segundo negativo: a=b=0,625, SHA `a26df25844da25b26cb3e9d2df185dcb1ff38f553e16b6fe9b4a4bed2f6839f7` → `weak_side`. Tercer negativo: añadir al primer par otro eco en d+1099 con a2=0,125, b2=0,0625, SHA `d2d9070e5920bd3053e368f60a192b5f501f13e458157cc6ba348c04fabd5cc6` → `no_verified_tap`. Suma y escalado por canal se realizan en float32. Reporte de vectores doble SHA `69448f510152086e6ff17dd10a9bff711ce0b2d525ab25969f4706bc930168d2`.
- Dependencias: operaciones de NumPy y correlación FFT de SciPy, sin modelos adicionales para recuperar la señal; evaluación offline con Basic Pitch ONNX 0.4.0 y mir_eval 0.8.2. Fuentes [SYN-SE1, CC BY 4.0](https://zenodo.org/records/13993751) y [Good-sounds, CC BY-NC 4.0](https://zenodo.org/records/4588740), grabaciones de instrumentos con efectos de prueba aplicados, no producciones comerciales. Sólo se publica el método, vectores propios y métricas, no el audio derivado. Detalles de alcance, resultados y regresión en [traspaso científico](DOT-TO-CODEX-HANDOFF.md#39-stereo-tap-unmix-77-eco-asimétrico-de-una-sola-copia).

**Puerta de reanálisis polifónico: FAIL.** Reconstruir exactamente la referencia seca no garantiza conservar las notas buenas del decodificador sobre la entrada con eco. De las 18 notas de referencia, sólo una era correcta en inicio y final antes de reconstruir. Al reanalizar el seco, esa identidad sale de la tolerancia de final; los 15 ataques correctos se conservan. No activar el reanálisis como reemplazo ni siquiera con ruta de señal conocida. Conservar PCM original y eventos stock, y ofrecer el bus recuperado sólo como evidencia diagnóstica aparte. No aplicar fusión/selección automática. [Métricas y reproducibilidad](DOT-TO-CODEX-HANDOFF.md#39-stereo-tap-unmix-77-eco-asimétrico-de-una-sola-copia).

## PHASE-COH-RELEASE-79: propuesta conservadora de final en guitarra seca

**PASS para una propuesta diagnóstica en la reserva acotada; BLOCKED como corrección por defecto.** Requiere audio mono finito de 16 kHz, altura/inicio/final previos válidos y otros eventos para vetar armónicos compartidos. Acorta sólo un final con evidencia de pérdida de periodicidad; no mueve ataques ni alturas, no añade ni borra notas y no afirma MIDI Note Off ni final audible. No usar para corregir eventos originalmente fuera del soporte: abstención y tratamiento separado según RAW-END-OUTSIDE-AUDIO-72.

1. Rechazar si la nota dura <0,26 s. Con (f=440·2^{(p-69)/12}), estimar la fundamental con 11 proyecciones Hann espaciadas 5 cents entre −25 y +25 cents en ventanas ±65 ms centradas en `inicio + min(0,19 s, duración/2)`; exigir ≥1600 muestras, pico de proyección ≥0,006 (no normalizada) y no máximo en los extremos del banco.
2. En rejilla de 10 ms desde `max(inicio+0,12, fin−0,46)−0,11` hasta `fin−0,06+0,125`, redondear a muestras. Ventana Hann con semiancho redondeado de `max(0,06 s,4/f)/2` (usando f nominal); exigir semiancho ≤1.000 muestras y al menos 24 centros válidos. Tomar vectores `v=x[t+o]` y `z=x[t+o+16000/f_estim]`, segundo por interpolación lineal. `D=sum(w*(v²+z²))`, `C=clip(2*sum(w*v*z)/max(D,1e-14),-1,1)`, `E=max(0,D)*max(0,C)`. Proyectar asimismo las primeras cuatro armónicas de la frecuencia estimada.
3. Considerar centros entre `max(inicio+0,12, fin−0,46)` y `fin−0,06`, nunca antes de `inicio+0,18`. Si otro evento activo entre centro−80 ms y centro+120 ms comparte alguna de las primeras cuatro armónicas con diferencia <14 Hz, abstenerse en ese centro. Antes: frames `j−9..j−4`; después: `j+4..j+12`; exigir mediana izquierda de E ≥0,00025; caída ≥18 dB contra el **máximo** derecho de E; al menos cinco C≥0,86 a la izquierda; mediana C derecha ≤0,42; al menos dos armónicas con mediana izquierda ≥8 % del máximo de armónicos en la ventana izquierda. El centro debe cruzar de `E[j−1]≥0,22*mediana_izquierda` a `E[j]<0,22*mediana_izquierda`.
4. Devolver una propuesta únicamente para un centro admisible, redondeado a 5 decimales. Cero/múltiples transiciones, fuente no corroborada, borde o soporte ambiguo: conservar el evento original. No emplear las etiquetas del banco para decidir. No aceptar un corte si difiere del evento stock meramente por un desplazamiento fijo.

Controles propios a 16 kHz, 2 s: `g(p,a,b)=(0,13*sin(2*pi*f*t)+0,06*sin(4*pi*f*t+0,4))*1[a≤t<b]`. Para p57, entrada g(57,0,28,0,84), evento (57;0,28;1,10) → candidato **0,85000 s**. Sostener hasta 1,23 → abstención; añadir nuevo evento p57 sostenido 0,91–1,30 → abstención; declarar final 2,10 fuera del archivo → abstención; g(57;0,28;1,10) con fade lineal a cero en 250 ms y final del motor 1,20 → abstención por transición ambigua. SHA-256 del informe de los cinco vectores `cfe71b0c1a3a8d5b91ef769d2f54c7a07dc60206e2aa4dd4f3e264bcf34ba6c0`. Dependencias de validación: NumPy/SciPy y mir_eval 0.8.2 para cotejo de notas, sin pesos adicionales; no hay código de terceros ni WAV en este contrato. [Resultados y tasa de abstención](DOT-TO-CODEX-HANDOFF.md#42-phase-coh-release-79-finales-tardíos-con-evidencia-de-pérdida-de-periodicidad).

## GATE-RESTART-81: control negativo para propuestas de división de una nota

**PASS como prueba diagnóstica, FAIL rescate automático; no es una implementación.** [Handoff §45](DOT-TO-CODEX-HANDOFF.md#45-gate-restart-81-reataque-frente-a-nota-sostenida), matriz SHA-256 `b09644d043153047c3fa4750284684994a761d6cc03b3754a7eb8bc8f5ea9bcd`. Entrada para QA: estéreo nativo 44,1 kHz, comandos congelados, dos versiones apareadas; el control une dos comandos contiguos de la misma altura, intensidad y pan, sin cambiar la excitación total. Salida de QA: coincidencias uno a uno y falsos ataques dentro de ±50 ms de los bordes suprimidos. No usar la referencia como entrada del algoritmo sometido a prueba. Este control complementa los negativos de delay: la ruta por separación estéreo del maestro agrega cuatro falsos bordes a una sola pista con osciladores; quitar el estéreo no es una solución porque elimina doce ataques previamente correctos en la pista original. El criterio armónico fijo no se transfiere como corrector. Abstenerse de crear eventos ante evidencia exclusiva de paneo/armónico o sin discriminación de sostenido y eco. No habilitar selección ni modificar el motor.

## STAB-277-EMPTY-MASK-DRUM-82: ampliación causal de estabilidad WAV→CSV

**PASS en el control declarado, sólo estabilidad.** Entrada: WAV float32 estéreo a 44,1 kHz, BPM 140, mismo archivo para original y RC1. Cuatro mezclas de reataque/sostenido × percusión alineada/desplazada dejaron sólo CSV cabecera con exit 1 en stock; RC1 exit 0 con 24/23/25/24 emisiones según la [tabla §46](DOT-TO-CODEX-HANDOFF.md#46-stab-277-empty-mask-drum-82-cuatro-mezclas-recuperadas-por-stab-rc1). La percusión sola conserva CSV válido vacío e idéntico. Dos repeticiones independientes de la CLI tienen resultados idénticos: informe `b0c5ea1ce79bf3942bb587a930e35ed873878d27b99075f292cc2d8e9b34bde2`, replay `f60f4761d24caf74ba8d4f2af6203042c7cab98ef27ce47fa96188846b263daa`. La interfaz debe distinguir fallo de inferencia de un resultado vacío válido; no inferir éxito por existencia del archivo. No añade una compilación ni certifica v2.78.

## Corte 83: identidad acústica y abstención explicable

- **LB302-DEAD-GATE-83: PASS para el control negativo.** Si dos secuencias de gate producen exactamente el mismo PCM, no inferir cuál orden MIDI las originó. Mantener el comando de referencia original si existe y exponer la división como indeterminable cuando sólo hay audio. Las tres equivalencias DEAD=1, negativos de modulación/eco y la reproducción están en [Handoff §48](DOT-TO-CODEX-HANDOFF.md#48-lb302-dead-gate-83-dos-comandos-pueden-producir-el-mismo-audio). Los positivos DEAD=0 no autorizan un detector por reinicio de fase.
- **PPTRIP-RELEASE-83: PASS diagnóstico.** Gate programado y último soporte de señal a nivel declarado son variables distintas. PHASE-COH-RELEASE-79 congelado no propone en 614 emisiones de esta reserva electrónica. Relajar sólo 18→12 dB no aumenta cobertura y el cambio de pendiente por armónicos no mejora identidades completas. Mantener el contrato congelado. SHORT-SPLIT-82 añade una identidad completa sobre una pista sin release; sin cobertura en la versión con cola, no se activa. [Evidencia §49](DOT-TO-CODEX-HANDOFF.md#49-pptrip-release-83-separar-el-fin-de-comando-de-la-cola-del-sintetizador).
- **NEON-REPLAY-KIT-83: PASS de reproducción.** [Controlador de referencia, lock y SHA](NEON-SKYLINE-RENDER-REPRODUCTION.md). El contrato aquí es reproducibilidad de PCM, no certificación musical.


### Revisión independiente de Codex: CODEX-PARITY-AND-MIDI-84
- **FMP2-FVS1-WHOLE-PCM-69: PASS de transferencia numérica.** 14/14 PCM idénticos (448.000 muestras) y estados de admisión esperados en `247cb06`. Seguridad de identidad basada en atestación, no fidelidad acústica.
- **RAW-END-OUTSIDE-AUDIO-72: PASS de cuarentena**, **MIDI-TICK-COLLAPSE-84: FAIL de exportación**. Separar soporte físico en segundos de representabilidad de reproducción en ticks. Para cada evento, exigir que el par cuantizado cumpla `0 <= inicio < final <= último_tick_dentro_del_WAV`. Si no puede representarse, preservar tiempos y diagnóstico; informar abstención de reproducción por evento, no enviar un par de duración cero ni descartar notas sanas. No convertir el final de reproducción en Note Off confirmado.
- **PHASE-COH-RELEASE-79: evidencia musical histórica replicada; FAIL de equivalencia estricta.** No cambiar la escala de la proyección Hann al trasladar 0,006 ni devolver el centro sin redondear a muestra. No habilitar por defecto. [Procedimiento, SHA, controles y límite](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/85a6937aa56739e0c0095b9c96e2596117a84366/fm1-music-analizer/docs/DOT-TO-CODEX-HANDOFF.md#51-codex-parity-and-midi-84-finales-reproducción-y-cuantización).


- **THREEOH-ACID-GATES-85: PASS causal; BLOCKED como regla.** En otra cadena de acid, dos de tres reataques limpios no tienen pico crudo local BP; el tercero queda en 0,401. No confundir esta omisión con máscara o corta duración. Los controles sostenidos alcanzan 0,849; activaciones altas no validan ataques. MIDI 36/39/43 quedan fuera del rango congelado de SHORT-SPLIT-82; no es una validación de ese proponente ni se amplía su rango. [Manifiesto y evidencia](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/00875c89eaa9836d47ea1dc9043394c4cd0d22eb/fm1-music-analizer/docs/DOT-TO-CODEX-HANDOFF.md#52-threeoh-acid-gates-85-una-segunda-cadena-confirma-el-problema-de-los-reataques).


- **RELEASE-TRANSLATION-86 (PASS causal, FAIL de final de comando):** medir la diferencia de estimación al desplazar un Note Off y el sesgo absoluto por separado; premisa idéntica antes del primer gate, efectos fijos por par. Cuatro de seis pares aptos reproducen alrededor de 128 ms de cambio, pero las ocho notas correspondientes terminan tarde incluso contra el umbral operativo. No aprobar un ajuste constante ni identificar final perceptual. [Criterios y evidencia](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/a01c200f4095862394858cfd6f2b238a25a563da/fm1-music-analizer/docs/DOT-TO-CODEX-HANDOFF.md#53-release-translation-86-seguir-el-cambio-de-duración-no-equivale-a-acertar-el-final).
- **DANCER-UNISON-86 (PASS diagnóstico, BLOCKED atribución):** definir campos independientes `nominal_command_pitch`, `patch_expected_pitch`, `acoustic_group`, `instrument_id`; la coincidencia del grupo no atribuye la fuente. Conservar ambos comandos aunque la octava del patch y los aislados corroboren el mismo centro. Comparar por identidad, no solo el total. Control de amplitud por debajo de ±1 mostró pérdidas incluso a fundamental casi igual. [Prueba y hashes](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/a01c200f4095862394858cfd6f2b238a25a563da/fm1-music-analizer/docs/DOT-TO-CODEX-HANDOFF.md#54-dancer-unison-86-dos-comandos-separados-por-24-semitonos-pueden-sonar-al-unísono).


- **THREEOH-DETTATO-STAGES-86 (PASS diagnóstico, BLOCKED selección):** registrar por separado final raw, repair y grouped, preservando la identidad. En una nota, el reparador cambia un error de −0,73 ms a +54,47 ms sin perder el ataque. No usar la coincidencia entre motores como probabilidad o regla de aceptación. [Métricas, identidad y hashes](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/63df3edcc46d1d4a764d3ec63bba29c13419a641/fm1-music-analizer/docs/DOT-TO-CODEX-HANDOFF.md#55-threeoh-dettato-stages-86-un-final-acertado-en-crudo-se-pierde-en-la-reparación).


- **LMMS-WAV-PEAK-87: PASS de paridad.** Registrar huella del bloque RIFF `data` y formato, además de SHA del archivo. Tres contenedores reconstruidos exactos; el reloj de escritura de `PEAK` no debe alterar evaluación musical. El hash íntegro de cada WAV congelado permanece como evidencia. [Reproducción](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/f425222e19925ec13528192035b53324ed260eda/fm1-music-analizer/docs/DOT-TO-CODEX-HANDOFF.md#56-lmms-wav-peak-87-el-sello-de-tiempo-del-contenedor-no-es-audio).
- **DANCER-DETTATO-STAGES-87 y PHASE-RESET-RAW-MERGE-87: PASS diagnóstico, FAIL en selección por salto de fase.** El segundo ataque crudo puede desaparecer antes de agrupar. En la voz sub, las 3 recuperaciones de nota completa en desarrollo no autorizan la regla: una modulación continua sin reataque también pasa su compuerta en 3/3 negativos. Conservar ambos estadios y la abstención; buscar corroboración independiente de excitación y una reserva real nueva. [Criterios, métricas e identidades](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/f425222e19925ec13528192035b53324ed260eda/fm1-music-analizer/docs/DOT-TO-CODEX-HANDOFF.md#57-dancer-dettato-stages-87-el-reparador-puede-fusionar-dos-notas-audiblemente-distintas).

## LMMS-REPLAY-88 y ZEN-VCA-VCF-RELEASE-88: contratos de reproducción, no de selección

[Parámetros, entradas, ejecutores, hashes y métricas](LMMS-RENDER-REPRODUCTION.md). Tectonic: exigir exactitud de comandos, no del nuevo PCM. Registrar diferencia de audio y volver a congelar antes de medir; si faltan muestras activas, abstenerse del benchmark. Zen: test factorial por voz, mantener la referencia de comando, calcular soporte desde el pico nativo con ventana de 5 ms y reportar varios umbrales; si no se controla el enrutamiento, no atribuir causalidad. PASS solo para la observación causal del render conocido; SKIPPED como detector. No hay cambio en PHASE-COH-RELEASE-79, SHORT-SPLIT-82 ni en la selección.

## TECTONIC-BELL-CONTEXT-89: control causal del nivel

[Receta, SHA, dependencias, métricas e identidades ganadas y perdidas](LMMS-TECTONIC-BELL-89.md). Stock y etapas de Dettato, mismos comandos; no se publica una regla de ganancia ni una selección de transcriptor crudo. La razón tonal retrospectiva usa la referencia y stems conocidos, por lo que queda fuera de las entradas admisibles del motor. Estado FAIL para automatizar, PASS para reproducir el diagnóstico sobre PCM congelado.

## KICKER-GATE-CAP-90: vector de no identificabilidad

[Reconstrucción, WAV hash, márgenes y negativos](LMMS-KICKER-GATE-CAP-90.md). Verificar identidad de PCM completo y ventanas de final no solapadas, con referencias por condición. Reportar PASS únicamente para la pareja y render conocidos; para un WAV externo sin datos de la cadena, no extrapolar equivalencia ni emitir MIDI Note Off confirmado. El control a seis ticks varió entre renders y no se usa como referencia exacta. Este vector no añade una regla de corrección ni modifica confianza; el final de comando y la duración acústica conservan sus propios campos.

## END-STEM-ORACLE-91 / FIR-DRY-WITNESS-91

[Entradas, condiciones, pseudocódigo, taps y evidencia](END-STEM-FIR-91.md). PASS como verificación de referencias donde frase–omisión coincide con voz aislada y como inversión numérica para FIR causal independiente por canal, bajo atestación externa y suma de ganancias de los taps retardados en valor absoluto <1. Abstenerse con entrada mono, coeficientes o estado inicial desconocidos, mezcla no lineal o repetición no estable. No declara final audible perceptivo ni Note Off confirmado. SKIPPED como detector y como recuperación musical automática. Confianza sigue bloqueada.

## ZEN-DRY-TEMPLATE-DURATION-92: estimador de laboratorio

[Parámetros, pseudocódigo, gates y vectores](ZEN-TEMPLATE-DURATION-92.md). PASS solamente para la voz y ruta seca atestadas en el ensayo, FAIL en dominio desconocido o con atestación falsa. No dar por verificada la procedencia mediante correlación y no trasladar a FMP2 ni activar automáticamente. Falta validación independiente sobre otras voces y cadena real. Salida de comando de laboratorio, no final audible ni emisión de probabilidad.

## TEMPLATE-PATCH-TRANSFER-93: controles fuera del dominio

[Datos, parámetros congelados y evaluación](TEMPLATE-PATCH-TRANSFER-93.md). FAIL al transferir ZEN-DRY-TEMPLATE-DURATION-92 a BitInvader con un diccionario propio y sus mismos criterios. PASS para abstenerse de MIDI Note Off en Kicker cuando dos gates físicamente indistinguibles dan el mismo residuo. No usar posición de referencia como entrada; el diagnóstico causal la utiliza solo para comprobar qué falla. Mantener el detector fuera de producción.

### Diagnóstico — LMMS-ZYN-DISPATCH-94

**PASS** para el banco fijado [Momo64](MOMO-DOUBLE-BASS-KICK-94.md). En esta versión y ruta, el instrumento recibe la clave de `masterKey`, sin sumar una octava por la UI. Vectores: base 57, maestro 0, XML 40 → despacho 40; XML 52 → despacho 52. Conservar la columna nominal y, por separado, las evidencias del espectro. Si plugin/preset/versión, enrutamiento, detune o afinación no son comprobables, abstenerse de certificar un F0 audible a partir del comando. El final de comando no se convierte en final acústico. **BLOCKED** para corrección de octavas, trasposición de outputs, corrección de duración o inferencia de confianza en audio arbitrario.

### Diagnóstico — KICK-COMPLEMENT-120-95

**PASS** como control causal sobre vías conocidas, [procedimiento](KICK-COMPLEMENT-120-95.md). L = FIR120(K), H = K−L; A no se modifica. **BLOCKED** para filtrado o separación en producción: no se dispone de las vías en mezcla desconocida, y una diferencia entre bandas no certifica recuperación de duraciones ni atribución instrumental.

### Diagnóstico — DETTATO-REPAIR-CAUSAL-96

[Contrato del observador, cautelas y protocolo](DETTATO-REPAIR-CAUSAL-96.md) · [vector exacto y resultados esperados](DETTATO-REPAIR-CAUSAL-96-VECTORS.json). Copiar candidatos antes del veto de ventana, score operativo después del veto, ordenar por la permutación exacta de tokens y conservar insertado/retenido/paso directo como clases distintas. Registrar el factor de afinación y la identidad de agrupación sin inducir cambios en exportación. **PASS** para observar; **BLOCKED** para políticas de decisión y confianza.

### Diagnóstico — `DETTATO-WINDOW-COUNTERFACTUAL-97`

[Protocolo, límites y resultados esperados](DETTATO-WINDOW-COUNTERFACTUAL-97.md). Congelar RAW y sus 769 valores por token. Verificar identidad de REPAIR a Δ=0; observar por separado pertenencia a ventana, score antes/después del veto, paso directo y salida. En la ablación de cohorte usar el mismo reloj y evidencias en ambas ramas. El control de +8 s **no** exige invariancia de tokens negativos fuera del soporte original; registrar la discrepancia, sin aceptar una modificación musical. **PASS para QA; BLOCKED para selección.**

### Diagnóstico — `DETTATO-END-LOOKAHEAD-98`

[Condiciones y pseudocódigo](DETTATO-END-LOOKAHEAD-98.md) · [SHA y vectores exactos](DETTATO-END-LOOKAHEAD-98.json). El retorno de armónicos no acredita excitación continua, reataque ni MIDI Note Off. Preservar por separado final operativo, final de comando conocido y observaciones de retorno/eco. **PASS para prueba de ambigüedad y abstención; FAIL/disabled como corrección**. No seleccionar con estas puntuaciones ni ampliar el horizonte por los resultados de esta reserva.

### Diagnóstico — `GREIPPI-ARP-KICK-99`

[Receta y PCM esperado para el arpegio](GREIPPI-ARP-KICK-99.md) · [agregados](GREIPPI-ARP-KICK-99.json). Un cambio de 151,52 ms de longitud de comando puede ser completamente no observable con la envolvente seca de este patch. La referencia nominal nunca se reescribe: guardar separadamente el final operativo y su umbral, y mantener Note Off desconocido cuando el audio no lo informa. La atribución de cada fuente con F−N−B fue un control de render, no un algoritmo que conozca las fuentes de una mezcla desconocida. **PASS para QA**, no para cambiar la inferencia.

## GREIPPI-BP-DURATION-100 — trazabilidad del descarte

[informe GREIPPI-BP-DURATION-100](GREIPPI-BP-DURATION-100.md) · [manifiesto](GREIPPI-BP-DURATION-100.json). Contrato de observación: sobre Basic Pitch 0.4.0 y matrices fijas, registrar antes de cada filtro si el intervalo supera estrictamente `min_note_len`; distinguir el recorrido de ataque del recorrido Melodia. La tolerancia de energía no cambia. Contrastar el fin del recorrido de ataque con el escaneo de la matriz sin máscaras; no transferir ese diagnóstico a Melodia. Preservar secuencia y tiempos de salida con y sin observación; abstenerse del trazado por línea si el código fuente no coincide. **PASS diagnóstico, FAIL bajar el mínimo**. No requiere ni produce confianza calibrada. Los vectores del banco se reproducen con la receta del corte 99; el manifiesto declara hashes y resultados agregados.

## MAUI-KICK-PLACEMENT-101 — preservar la mejora legítima del reparador

[informe MAUI-KICK-PLACEMENT-101](MAUI-KICK-PLACEMENT-101.md) · [manifiesto](MAUI-KICK-PLACEMENT-101.json). QA opt-in: en A→AK→AS usar un único bajo, una única capa de bombo y un desplazamiento con ceros, sin cambiar ganancia ni pesos. Exigir paridad exacta de eventos tonales AS con/sin instrumentación, verificada con Dettato 2.0.1. Distinguir falso evento retirado desde RAW en A (13/1/0→13/0/0) de doble evento del mismo tono ya presente en RAW de AS (13/1/0→13/1/0 sin rotura de identidad). No comparar sólo el total y no deducir reataques o cambios de instrumento por las puntuaciones. **PASS diagnóstico y control de procedencia; BLOCKED como corrección**.

## MAUI-GATE-SPLIT-102 — distinguir pérdida de reasignación

[informe MAUI-GATE-SPLIT-102](MAUI-GATE-SPLIT-102.md) · [manifiesto](MAUI-GATE-SPLIT-102.json). Mantener emparejamiento independiente tradicional y añadir el diagnóstico `onset_anchored_full`: fijar pares por tono/inicio uno a uno y verificar su final sin reasignarlos. Comparar por identidad y por etapa antes de inferir que se recuperó un ataque. En CS cambia la asignación del mismo evento a otra referencia sólo cuando el coste incluye duración; simultáneamente se pierde un segundo evento válido en REPAIR. **PASS para QA**, **BLOCKED para corrección**. No usar posición del comando ni evidencia derivada del PCM pareado como entrada del algoritmo.

## NAM-GAPLESS-REATTACK-103 — evidencia de ataque frente a validez de evento

[informe NAM-GAPLESS-REATTACK-103](NAM-GAPLESS-REATTACK-103.md) · [manifiesto](NAM-GAPLESS-REATTACK-103.json). QA tonal: distinguir un token descartado por puntuación de un token retenido cuyo final reparado queda fuera del WAV. Este último puede conservar evidencia de ataque diagnóstica, pero no es un evento musical válido para exportar. Los controles A/E conservan los comandos de H aunque se observen transitorios o copias audibles; informar coincidencias sobre marcas además de FP totales. No interpretar octava dominante como altura de despacho. **PASS diagnóstico y reproducción PCM; BLOCKED recuperación automática**.

## VIBED-WAV-EDGE-104: controles de censura y decodificación

[Informe y receta](VIBED-WAV-EDGE-104.md) · [manifiesto](VIBED-WAV-EDGE-104.json). Para QA: dos WAV con el mismo prefijo musical, el más largo añade solo ceros. En el caso Basic Pitch 0.4.0/ONNX certificado, Q admite 301 filas, R 352; las ventanas de inferencia y prefijos de activación coinciden, pero las filas adicionales alteran el resultado final. Comparar decodificación íntegra contra la misma matriz recortada, sin modificar energía, umbrales, máscaras ni referencias. No confundir horizonte de decodificación con final musical. Para exportación, usar muestras y tasa originales; el vector 149754/44100 s acepta igualdad exacta y rechaza 54333/16000 s conservando el evento bruto y su motivo. No inventar Note Off. El corte en señal activa deja el último final censurado, aun añadiendo silencio. REPAIR conserva un control positivo de reducción de FP; las ramas RAW/REPAIR/GROUPED no son votos independientes. **PASS control / BLOCKED corrector**, sin cambio en MIDI ni selección.

## ZYN-COARSE-OCTAVE-105: altura de comando, despacho y altura acústica

[Informe y receta](ZYN-COARSE-OCTAVE-105.md) · [manifiesto](ZYN-COARSE-OCTAVE-105.json). En QA con pista/preset atestados y control físico, mantener tecla nominal, clave despachada, altura acústica objetivo y predicción por separado. Ruta demostrada LMMS 1.2.2 → Zyn additivo: base57 y maestro0 no cambian la clave despachada; 15360/1024 → 15 → −1 octava tras signo, fine8192 y resto0; mutar solo coarse a0 confirma la respuesta. No aplicar el mapeo por marcas de pista, GM, coincidencia de motores o audición de una sola octava. Usar ambos ejes de referencia y comparar identidades por etapa. D es render nativo (no determinista al repetir); S/W mezclas controladas de las mismas capas; separar efecto de atenuación, duración de comando y apoyo físico. **PASS trazabilidad, BLOCKED inferencia inversa o cambio de octavas general**.

## CODEX-WAV-SHORT-AUDIT-106: validación estructural y separación de ecos

[Informe](CODEX-WAV-SHORT-AUDIT-106.md) · [manifiesto](CODEX-WAV-SHORT-AUDIT-106.json). **PASS QA estructural de referencia para RIFF ordinario**, no aplicado: antes del decodificador confirmar extensión de cada chunk y su padding dentro del límite RIFF, formato/data únicos, y divisibilidad de data.nbytes por block_align. Verificar que el cociente coincide con tramas decodificadas y preservar el rechazo de NaN/Inf. Los casos con data.nbytes +16 o −4 sobre estéreo FLOAT fallan este contrato, aun si el lector devuelve un conteo plausible. **FAIL BP-SHORT-HARMONIC-106:** la evidencia de armónicos y un veto limitado a eventos o crestas previas no rechazan ecos si el seco no deja detección válida. La hipótesis de un veto acústico independiente del decodificador requiere reservas frescas. No promover la regla ni modificar score/confidence.

## NEON-RESAMPLE-REPLAY-107: reproducibilidad y control de evaluación

[Informe](NEON-RESAMPLE-REPLAY-107.md) · [manifiesto](NEON-RESAMPLE-REPLAY-107.json). Fijar receta de conversión a mono y resampler/configuración y, cuando se pretenda paridad exacta, comparar hash del PCM que llega al modelo (aquí 682839 f32 a 22050 Hz, dos SHA distintos). No imputar una diferencia a pesos, lotes o mejor transcripción si una ablación de preprocesado reconcilia ambas ramas. Para evaluar, validar todos los eventos con muestras/fs del WAV antes de excluir percusión; cotejar recuento declarado y, para híbrido, ligarlo al baseline reproducido sin cambios. Mantener el PCM y RIFF como hashes distintos; los controles negativos del informe demuestran que un marcador y CRC no atestiguan cada fila. **PASS** referencias congeladas y repetición; **FAIL** tres controles de entrada; **BLOCKED** cambio automático de preprocesado o selección.

## DETTATO-DISTINCT-HARMONIC-108: vincular filas sin inventar fusiones

[Contrato y controles](DETTATO-DISTINCT-HARMONIC-108.md). A falta de traza de salida por ID, se puede contrastar la cuadrícula de inicio/razón de duración con los tiempos efectivos y las ventanas originales. Solo declarar un enlace único, de misma altura, con tolerancias acotadas. En Neon se obtienen 115 aristas para 115 conservadas. Diferenciar 7 finales editados de 4 bajas por puntuación, ninguna inserción ni veto. Conservar soporte físico (2 RAW fuera del WAV no se exportan). El contrafactual selecciona identidades usando la referencia **solo después de inferir** y no se autoriza como propuesta. **FAIL** activación del ascenso armónico y del veto de copia directo sobre efectos desconocidos; ambos son controles de QA.

## CODEX-MIDI-ROUNDTRIP-109: exportación y reincorporación por identidad

[Vectores y auditoría](CODEX-MIDI-ROUNDTRIP-109.md). **PASS** intervalos sub-tick: conservar evidencia original, comprobar `end_tick > start_tick` y fin ≤último tick físico; abstención con motivo y sin descartar el archivo. Revisar además solape por altura y pista/canal de reproducción: que existan dos mensajes Note Off no implica reimportación fiel de dos duraciones. **FAIL existente** en solapes del mismo grupo; no inventar instrumento ni pistas. No modifica `confidence:null/BLOCKED_FOR_SELECTION`.

## CODEX-STAGE-PARITY-110: igualdad en dos lados del filtro físico

[Auditoría y controles](CODEX-STAGE-PARITY-110.md). Para comparar un observador con el ZIP stock, comprobar misma revisión, WAV y manifiesto, y reproducir exactamente el filtro por muestras/frecuencia. Exigir tanto igualdad del orden y terna de los elegibles como de rechazos (índice, bruto sin alterar y motivo). El control adicional preserva 123 eventos válidos y un rechazo en el lado correcto, y denuncia el índice incorrecto: no ignorar las cuarentenas. Para validar una entrega, cotejar columnas musicales/procedencia de CSV y hacer lectura estructural de MIDI con su recuento y estados, no inferirlo del chequeo de JSON. No se resuelve por ello el solape MIDI. **PHASE** equivalente en el corpus congelado completo, no activado ni aprobado para audio electrónico general. `confidence:null/BLOCKED_FOR_SELECTION`.

## CODEX-REVIEW-TECTONIC-111: procedencia del render y geometría de propuestas

[Validación independiente](CODEX-REVIEW-TECTONIC-111.md). Vincular SHA del ZIP con el WAV **y** PCM/WAV esperado en manifiesto independiente para declarar reproducción exacta; checksum del proyecto y la referencia no certifican muestras. Para altas y divisiones, verificar duplicados y solape por identidad/voz además de conflictos de ID objetivo. Un split que conserva dos copias de la misma nota no recupera una voz. Ninguna aplicación ni confianza automática.

## RESTORE-RAW-END-COHERENT-112 / FILTERED-COPY-LTI-113

[Parámetros, casos y métricas](RESTORE-RAW-END-COHERENT-112.md). Un decaimiento confirmado no es necesariamente Note Off. La continuidad de fase y pendiente común falla en caídas largas por ganancia; un PCM idéntico exige abstenerse sobre el comando. No recortar al siguiente inicio ni restaurar todas las prolongaciones: dos identidades correctas se pierden en Neon con rollback global de finales. Las copias filtradas pueden tener modelo causal transferible de prefijo a cola y seguir siendo indistinguibles de reataques; LTI-113 inhibe también reataques diferentes. **Solo QA**, no corrector. Conservar validación independiente y evaluar cierre/ataque por separado para ediciones atómicas.

## CODEX-QUARANTINE-MIDI-114

[Controles](CODEX-QUARANTINE-MIDI-114.md). **PASS** abstener en una componente de mismo pitch/canal y conflicto tras cuantización; permitir adyacencia y canales distintos. No inventar canal ni perder JSON/CSV. Cotejar elegibles y cuarentena por separado y verificar además que el número de tramas y frecuencia declarados coinciden con el WAV real consultado por el ejecutor. `confidence:null/BLOCKED_FOR_SELECTION`.

## ATOMIC-DUAL-SIGNATURE-115 / BP-SHORT-NUCLEUS-116

[Parámetros, casos negativos y resultados](ATOMIC-DUAL-SIGNATURE-115.md). **FAIL**: cierre/emergencia de firmas en ventanas no ajustadas pueden corresponder a reinicio interno de filtro/fase; ausencia de dos evidencias obliga a no cambiar ninguna fila del par. La coincidencia de altura e inicio entre motores debe conservarse separada de duración. Si el candidato de BP se pierde por duración y Dettato extiende otra cola, no asumir que alguno tiene el final correcto: tratar como evidencia de ataque sin nota completa, y no activar recuperación solo por activación alta. Los controles Saber T/H se guardan para QA, no ajustar y luego contabilizar como reserva. `confidence:null/BLOCKED_FOR_SELECTION`.

## BASELINE-OPPORTUNITY-CENSUS-117: prerregistro y soporte real

[Manifiesto y pasos](BASELINE-OPPORTUNITY-CENSUS-117.md). Aplicar censo por procedencia de RAW/REPAIR/GROUPED con reglas congeladas y sin abrir eventos de referencia; conservar recuentos de oportunidades y de no intervención. Después verificar reconstrucción de fuente y congelar verdad acústica separada de comando; solo entonces medir recuperación con reserva. Un cero de oportunidades no estima sensibilidad; una oportunidad no certifica que RAW sea verdadero. `confidence:null/BLOCKED_FOR_SELECTION`.

## RESTORE-RAW-END-SPATIAL-118: abstenerse ante ambigüedad de paneo

[Vectores, parámetros, métricas y SHA](RESTORE-RAW-END-SPATIAL-118.md). Declinar el uso de la posición estéreo como identificación de una nota o respaldo suficiente de su final. Con un mismo PCM y distintas interpretaciones de fuente/automatización, el resultado contabiliza tres falsas restauraciones con la regla congelada. Reservar la evidencia espacial para diagnosticar conflictos y no modificar resultados stock en mezcla desconocida. `confidence:null/BLOCKED_FOR_SELECTION`.

## LB302-CAUSAL-GATE-121: identidad del comando frente al fin operacional

[Contrato de prueba](LB302-CAUSAL-GATE-121.md) y [resultados](XCALIBUR-LB302-ISOLATED-120.md). En contexto conocido, un cambio de gate deja evidencia acústica cercana al comando y una cola posterior separada; no confundir ambos. Requisito de QA para correctores: mantener tiempo/identidad de ataque, final de comando solo con procedencia verificable, final operacional de audio con criterio declarado y pruebas de no regresión por separado. Sin observabilidad de comando en mezcla desconocida, abstenerse de actualizarlo. No habilita un corrector acústico ni ranking de motor universal.

## OPL2-PERIOD-ATTRIBUTION-123 / STEM-INTERVENTION-END-124

[Altura](OPL2-PERIOD-ATTRIBUTION-123.md) · [Final con stem](STEM-INTERVENTION-END-124.md). Relacionar altura nominal del despachador, periodo acústico y tiempos de comando como campos distintos. El periodo 2f en 40 notas OPL2 quedó corroborado por dos ventanas y una ablación causal; no convalidar octavas globales ni inferir preset. Para diagnóstico de restauración con stem, exigir coincidencia PCM de la suma, trazabilidad unívoca, evidencia de parciales y abstención si la extensión coincide con otro evento de igual altura. La regla 124 actuó en 2/3 controles secos y 0/12 negativos, pero en 0 casos naturales; no portar al runtime ni reemplazar REPAIR.

## OPL2-ATOMIC-COUNTERFACTUAL-126 / DRY-ZERO-BOUND-127

[Vectores 126](OPL2-ATOMIC-COUNTERFACTUAL-126.md) · [regla/controles 127](DRY-ZERO-BOUND-127.md). A/E prueban que un reataque conservado no acredita el final del comando anterior. No elijas entre equivalentes PCM, ni certifiques un factorial a partir de un brazo no determinista. Para fuente aislada seca, una cota local basada en un tramo observado de silencio digital puede acompañar el resultado stock, sin certificar final de nota ni tocar el comando. Mantener el negativo V1 de alineación y validar V2 con nuevas cadenas antes de integrar; `confidence:null/BLOCKED_FOR_SELECTION`.

## SHORT-PHASE-SLOPE-128 / FUMIX-ARP-GATE-BANK-129

[Algoritmo, vectores y negativos 128](SHORT-PHASE-SLOPE-128.md) (**FAIL**). El gate de diagnóstico exige pendiente y soporte, pero acepta ecos filtrados y la suma de parciales de dos fuentes. Conservar como negativo reproducible; no proponer cambios al stock. [Intake y censo 129](FUMIX-ARP-GATE-BANK-129.md): paridad de render y observador T2 (**PASS** en ese alcance); referencias musicales y efectos de gate no observados (**BLOCKED**). Validar nota generada/dispatch, onset acústico y final audible por separado. Sin selección automática, `confidence:null` y `BLOCKED_FOR_SELECTION`.

## OPL2-ISOLATED-GATE-WITNESS-130 / OPL2-BUFFER-GATE-DISPATCH-131

[Vectores y métricas 130](OPL2-ISOLATED-GATE-WITNESS-130.md) · [contraste 131](OPL2-BUFFER-GATE-DISPATCH-131.md) · [manifiesto](OPL2-GATE-EVIDENCE-130-131.json). QA reproducible, no componente de producción: conservar por separado valor del piano roll, expectativa en el sintetizador, período acústico corroborado, tiempo de comando, primera diferencia causal y soporte RMS. Veto: si las réplicas PCM no son idénticas, no asignar diferencia temporal. El período observado de un patch y el múltiplo de 256 del renderer probado no se trasladan a otros bancos sin verificar. La única nota corta omitida por duración sigue sin insertar.

## PAOLO-SYNCARP-SHAKER-132/133 y PHASE-SHORT-GEOMETRY-134

[Corpus, métricas y casos 132–133](PAOLO-SYNCARP-SHAKER-132.md) · [controles 134](PHASE-SHORT-GEOMETRY-134.md). QA, no integración. Al añadir el shaker, doce ataques antes correctos en Basic Pitch quedan como candidatos rechazados por duración; la pista percusiva sola no emite notas stock. El stem tonal permanece intacto y no se presume la causa interna de la menor duración. Usar PCM congelado y roles de pista, no inferir que todos los rechazos son correctos ni usar referencias en ejecución. 134 refuta que la pérdida de periodicidad acabe un comando: abstenerse en origen ambiguo, cambio tímbrico, cola no periódica o conflictos sin otro soporte. No activar ni retocar el original.

## BP-PRIMARY-MASK-COUNTERFACTUAL-137 · PASS diagnóstico; FAIL corrección

[Receta, parámetros, abstenciones y negativos](BP-PRIMARY-MASK-137.md) · [evidencia](BP-PRIMARY-MASK-EVIDENCE-135-137.json). Probar por clave exacta de rejilla y pitch; no deducir etapa por geometría. Tracear primaria/Melodia con paridad y no alterar matrices. Registrar omitido y altas/bajas de un único contrafactual en copia del decodificador; verificar stock al salir. T/W/P evaluación de desarrollo; ninguna salida operativa. Se falsaron tanto continuidad como traspaso Melodia como puertas generales de evidencia (135–136). No compilar como corrector, exigir preservación por identidad y reserva nueva tras formular una hipótesis distinta.

## DETTATO-TOKEN-DURATION-LEVERAGE-138 · PASS causal, FAIL corrector

[Receta y QA](DETTATO-TOKEN-DURATION-LEVERAGE-138.md) · [manifiesto](DETTATO-TOKEN-DURATION-EVIDENCE-138.json). Perturbar solo el campo de duración del token en copias con evidencia idéntica no equivale a alterar audio. Separar el factor RAW y el ajuste aprendido. Prevaleció compensación; el veto que se basaba en los bins pierde identidades completas. Transferible solo para QA y abstención, no para editar.

## Banco ALPHA-139–141 · PASS seco / BLOCKED nativo

[Receta y límites](ALEJANDROP-LMMS-ALPHA-139-141.md). El proyecto XML v31 requiere renderer alfa fijado; no usar la antigua bandera -x. Comparar hashes de PCM y WAV por separado. T5 seco y período verificables, sin equivalencia al original, que no cumple repetibilidad con FX ni tras bypass. Ninguna inferencia comparativa aprobada por este informe.

## ALEJANDROP-SUBBASS 142–145 · PASS diagnóstico; 143/145 FAIL corrección

[Recetas, negativos y alcance](ALEJANDROP-SUBBASS-142-145.md) · [manifiesto](ALEJANDROP-SUBBASS-EVIDENCE-142-145.json). Mismos PCM congelados, contrastes intervencionistas de armonía/registro, referencia de comando, rol de batería separado de altura. No usar la glosa «grave» para generalizar desde una ventana íntegra de pitch 33 ni asumir un mínimo universal de BP: en la segunda ventana hay catorce emisiones Melodia <33. Prohibido interpretar segmentos cortados por ceros como nuevos Note On/Off o hacer recorte basado solo en el mejor nuevo seno. Ambos proponentes quedan rechazados y no se cambia el motor.

## [CROSS-EVENT-DELAY-WITNESS-146](CROSS-EVENT-DELAY-WITNESS-146.md) · FAIL como veto; solo QA negativo

El ajuste estéreo compartido de otras alturas no prueba si una nota posterior fue tocada/impresa o generada por delay. El control de PCM idéntico conserva los mismos ocho compatibles en ambas procedencias; la simulación de borrado pierde ocho identidades intencionales. No insertar en las reglas de reataque, corrección de finales ni selección. Consultar [manifiesto](CROSS-EVENT-DELAY-WITNESS-EVIDENCE-146.json) para parámetros, residuos, abstenciones y hashes. Sin nueva reserva por incumplir la puerta previa.

## [NIFTYSARDINE-RENDER-ADMISSION-147](NIFTYSARDINE-RENDER-ADMISSION-147.md) · PASS captura B/D / BLOCKED mezcla F

Conservar SHA de `data` separado de WAV completo y procesos con configuración vacía. B/D prueban idéntica composición programada y cambio solamente del compresor, no igualdad acústica ni un nuevo algoritmo musical. La reserva sigue sin inferencia y requiere corroboración de altura, ataque, final acústico y comando por separado.

## [NIFTY-COMPRESS-STAGES-148 / CYCLE-ALIGN-END-150](NIFTY-COMPRESS-CYCLE-148-150.md) · control causal transferible, corrección FAIL

Contrato de QA: hashes de PCM estéreo y entradas exactas, mismo patrón congelado e inserto activado/desactivado. Verificar identidad y error temporal continuo por etapa, no solo F1. La pérdida de una identidad en 148 es anterior a REPAIR; las diferencias de dos finales son posteriores a RAW. Al comparar ventanas por forma periódica hay que alinear su origen de fase; eso no resuelve el cambio de timbre, el enmascaramiento ni una nueva excitación de igual altura. [manifiesto](NIFTY-COMPRESS-CYCLE-EVIDENCE-148-150.json). No corresponde integrar 149 ni 150.

## [NIFTY-COMPRESS-LOCALITY-151](NIFTY-COMPRESS-LOCALITY-151.md) + [NIFTY-REPAIR-COHORT-153](NIFTY-REPAIR-COHORT-153.md) · contrato negativo sobre procedencia y vecindad

Diagnóstico reproducible: mantener exactamente el PCM, tokens no objetivo y sus filas de evidencia; variar presencia del token anterior y medir cambios de inicio/extremo e identidades dentro y fuera de la misma ventana REPAIR. Una nota omitida puede alterar el final de otra; no tratar sus cambios como evidencia independiente. El vector trasplantado es un oráculo experimental, no entrada de producto. Las métricas de comando no certifican final audible. Activación SKIPPED.

## [NEON-DRUM-ATTRIBUTION-152](NEON-DRUM-ATTRIBUTION-152.md) · control de fuentes para falsos positivos de percusión

Repetir factorial de stems con PCM archivado idéntico, cotejar todas las emisiones y contraste con golpes efectivos. Las salidas de rutas fijadas sobre las mismas activaciones sirven para aislar efectos; no son política musical. Ausencia de sonido de batería no equivale a ausencia de comandos. Conservar GM y rol separados y abstenerse si no hay fuente corroborada.

## [NIFTY-PRE-RAW-ONSET-154–156](NIFTY-PRE-RAW-ONSET-154-156.md) · control de dos celdas, no regla de producto

No confundir existencia de máximo original, apoyo del cuerpo y verificación de una orden musical. El control de puente altera solo dos celdas en copias para generar el candidato, conserva cada identidad RAW existente y reconstruye una sola fila de evidencia desde el propio receptor sin usar el valor artificial. El resultado depende del ancla seca de laboratorio y las placas de validación rechazan usar signo como prueba suficiente. No sustituir el GROUPED ni extender esta política a audio desconocido.

## [FARHAD-PROGRESSIVE-RENDER-ADMISSION-157](FARHAD-PROGRESSIVE-RENDER-ADMISSION-157.md) · admisión aislada

Repetibilidad exacta no acredita versión/timbre de un preset si hay avisos de carga. Para T, bloquear referencias audibles hasta corroborarlas; conservar el recorte original y los hashes como entrada prerregistrada para otra cadena.

## [FARHAD-PROGRESSIVE-158–160](FARHAD-PROGRESSIVE-158-160.md) · contrato diagnóstico de portadoras distintas

Cuando se conoce la ruta TripleOscillator, preservar tecla de comando, ajustes por oscilador/canal y tres referencias de portadoras verificadas por intervenciones independientes. No convertirlas en tres comandos. Comparar por ejes congelados con identidades propias. No usar p−12 o el eje con mejor F1 como regla para otras fuentes. El test harmónico 159 permanece FAIL como ancla de identidad aunque se prueben residuo y fase.

## [FARHAD-NATIVE-RETRIGGER-MERGE-161](FARHAD-RETRIGGER-MERGE-161.md) · control positivo acústico de reataque

Modificar solo dos campos semánticos: prolongar el primer comando y suprimir el segundo, a igualdad de fuente y ajustes. Exigir render repetible y conservar tanto miembros intactos como retirados y afectados. Distinguir cambio PCM de marcación del Note Off, y contar falsos reataques contra la versión de un solo comando. No corresponde integrar una corrección.

## [BP-SHORT-BOUNDED-SUPPORT-162](BP-SHORT-BOUNDED-SUPPORT-162.md) · comparación temporal para QA, FAIL de identidad

Discriminar apoyo acústico limitado frente a sostenido en muestras no entrenadas no autoriza emitir una nota. Una envolvente de ganancia o eco puede ofrecer el mismo contraste; los casos reales de descarte extremadamente breve quedan fuera o se abstienen. No integrar ni relajar mínimos.

## [FARHAD-BP-PHASE-163–165](FARHAD-BP-PHASE-163-165.md) · robustez de portadora frente a fase y mezcla

QA reproducible: partir del mismo patrón y comparar submezclas nativas sin cambiar niveles de voces retenidas; medir también RMS igualado como contraste, no como corrección. Validar que el render realiza la modificación pedida mediante PCM; un parámetro fuera del rango puede quedar limitado sin cambiar audio. Si se recupera una portadora, comprobar identidades perdidas en las demás antes de aceptar. No interpretar las portadoras físicas como comandos extras.

## FUMIX325-OMISSION-WITNESS | Control de referencia, no corrector

[166–168](FUMIX325-OMISSION-166-168.md). **PASS** para un caso de desarrollo, **FAIL** para Pulsator/linealidad; mecanismo de selección **SKIPPED**. Renders contrafactuales solo para crear una referencia: comparar integridad PCM de réplicas completas y después recortar al prefijo común sin desplazar ni añadir ceros. Medir diferencia RMS estéreo de 220 frames; exigir ≥máx(0,0001 FS, 1 % del pico diferencial), rechazar diferencia precomando >20 ms, intersecciones diferenciales y altura ambigua. Si se pretende solapar referencias, no suponer aditividad: contraste singleton vs omisión y suma vs íntegro, ambos ≤0,00001 FS pico; aquí ninguno alcanza. No inferir el final MIDI ni extender a un productor nuevo. Un final RAW in-range puede seguir siendo incorrecto. Ningún algoritmo se activa.

## JERSEY-GEOMETRY-ADMISSION-171 y BUS-ADDITIVITY-172 | Guardas de QA

[169–172](JERSEY-PATTERN-BUS-169-172.md). **PASS**, solo admisión del banco declarado. Verificar soporte y geometría (ranura, inicio nativo, período, extensión, tipos de nota), y corroborar alturas de todos los comandos evaluables antes de admitir PCM repetible. Incompatibilidad: bloquear puntuación sin cambiar referencias. Geometría original no equivale a mismo audio en otra versión. Si se usa diferencia de stems, congelar origen y presupuesto por muestra, exigir `max(abs(M-S-K)) ≤ 0,00001 FS` en la misma cadena y soporte; el bus original actualizado falla (+0,1210915 FS, 114 frames). Los bypass 1-a-1 aíslan una interacción, no autorizan sustituir el efecto ni tratar canales como fuentes independientes. Ningún corrector de eventos aprobado.

## DETTATO-TWO-SIDED-CARRIER y LEAK-VETO | FAIL generalización

[173–175](DETTATO-TWO-SIDED-CARRIER-173-175.md). Guardas acústicas y de grafo local: solo RAW descartado por puntuación, comparar dos tramos contra portadoras simultáneas, medir soporte en ambos flancos, no mover stock, rechazar conflictos del mismo pitch. El mejor resultado en bajo aislado es un test de desarrollo, no contrato de corrección: portadoras dominantes pueden alternar mientras ambas fuentes siguen, y un eco puede pasar sin ningún nuevo comando. El veto de fase rechaza continuidad débil pero tampoco certifica identidad. No habilitar ni usar datos de referencia en propuestas.

## BASSHOUSE-SHORT-DECODER-CAUSAL | PASS de QA, no corrector

[176–178](BASSHOUSE-SHORT-CAUSAL-176-178.md). Fijar modelo, tamaños, reloj y onsets efectivos. Capturar `count` del scan sobre `remaining_energy` y `unmasked_count` con los mismos límites sobre frames originales; cruces de ≥0,3 a <0,3 dentro de candidato y ventana de parada señalan consumo, no propietario. Exigir paridad stock antes de interpretar. Celdas artificialmente donadas pueden inducir consumo nuevo aunque el caso original no esté enmascarado. Distinción útil para diseñar negativos. No introducir adaptador de selección ni rescate sobre audio de procedencia desconocida.


### JERSEY-GATE-WITNESS-179 / QA de dependencia atómica 181

[Parámetros, hashes, positivos y negativos](JERSEY-RAW-END-179-181.md). Conservar el vínculo del candidato insertado a ventana, token y slot aunque el evento exportado tenga raw_id nulo; no confundirlo con corroboración acústica. Antes de extender un final, comprobar conflictos del grupo de eventos a la misma altura; ante solapamiento, mantener stock si no se ha validado la edición conjunta. Testigo causal local PASS, selector BLOCKED. RAW-END-CARRIER-EDGE-180 FAIL en relevo coherente indistinguible. Sin cambios de contrato productivo ni activación.


### DETTATO-TOKEN-SIBLING-AUDIT-182 / DDA02-HELD-COMMAND-CARRIER-185

[Reproducción y límites](DETTATO-TOKEN-SIBLING-182-185.md). Evento candidato, región de audio, ataque acústico y Note On requieren procedencias distintas. Si una pista de audio de la sesión no se alinea al WAV publicado, no admitirla como referencia, aunque exista en el archivo. Si el pulso del WAV coincide con la repetición de una banda, no inferir por ello múltiples comandos ni cancelar la inserción. PASS de QA; BLOCKED como selector y para certificación.


### BP-NEXT-COMMAND-CONTEXT-188 · QA de soporte e inferencia

[Planes, umbrales, trazas agregadas](BP-CONTEXT-PCM-186-188.md). Conservar el reloj y el contador de duración original cuando se comparan entradas de PCM de longitud idéntica. Una modificación en la cola antes del fin operativo puede cambiar una cuenta antes de máscaras. No tratar una diferencia entre renders como fuente aislada ni inferir el final real del cambio en activación. PASS QA causal; BLOCKED como corrector selectivo.


### SUNVOX-CLONE-DETACH-CONTROL-190 · QA de instancias y referencias

[Receta y parámetros](IMMELMANN-SUNVOX-189-192.md): conservar ubicación, pista, reloj y matriz; comprobar identidad PCM entre original y copia materializada antes de editar el campo NN. Verificar onda, reloj y tonalidad por separado. Sin equivalencia o altura corroborada, no puntuar como reataque tonal. PASS causal, BLOCKED para referencia y selección.


### IMMELMANN-SHORT-BP-PREFLIGHT-195 · Diferenciar falta de pico y descarte por longitud

[Receta y parámetros](IMMELMANN-SHORT-193-196.md). El acceso al filtro primario debe confirmarse por traza; si no ocurre, la falta de coincidencia no es un rechazo de duración. Para silencio exacto, registrar no finitos intermedios sin confundirlos con falla de ejecución; la salida aquí es válidamente vacía. PASS de QA, sin recomendar cambios de umbral.


### BP-SILENCE-BATCH-CAUSE-200 · QA de procedencia numérica

[Vectores y límites](IMMELMANN-CROSSENGINE-197-200.md): CPU ONNX fijo, ventanas cero iguales, lote 1 repetible pero otros tamaños alteran primeras 85 filas ya antes de concatenar. Registrar backend, hilos, tamaño de lote y PCM, y separar no finitos intermedios de salida válidamente vacía. La prueba de guard de denominador es sólo de silencio exacto; sin cambio a producción.


### ATOMIC-RELATED-EDITS-QA-202 · Revisión y preservación de identidades

[Contrato y resultados](TWO-SIDED-TRACK-WITNESS-201-202.md) · [vectores](ATOMIC-RELATED-EDITS-QA-202.json) · [índice](PHASE14-SCIENCE-TRANSFER-INDEX.md). Para una previsualización, congelar revisión, identidades y valores anteriores; aplicar todas las operaciones al conjunto o ninguna, y rechazar conflictos entre propuestas con el mismo destino o solape nuevo. Exacto fin/inicio no solapa en reloj de audio; MIDI conserva su propia cuarentena. PASS de vectores, no ejecutar decisiones automáticas. 201 queda FAIL/BLOCKED.

### Cortes 203–205 · Contratos de límite

[Informe, parámetros y vectores](RAW-END-DIFFERENTIAL-RELEASE-203-205.md). Un revisor `diagnostic_only_not_approved` puede verificar geometría y solape sin aplicar. Para un aplicador futuro no basta el hash de WAV/traza: exigir revisión, prev íntegros por operación y restricciones de campos por subtipo. Mantener el rechazo de solapes y conservar adyacencias de intervalo semiabierto; MIDI tiene controles separados. Firma diferencial de release FAIL con modulaciones internas indistinguibles; no sustituir final sin evidencia independiente. Scope int16 sin reloj verificado = abstenerse, aunque entregue el número de muestras solicitado.

### Auditoría 022 · 206–209

[Contratos y controles](PHASE14-MULTIEVIDENCE-206-209.md). Para 206 fijar PCM, proveedor, lote e hilos por separado y reportar matrices ONNX crudas e inferidas; sin filtro universal. Para 207 exigir testigo estructurado verificable si se desea ascender de propuesta diagnóstica a previsualización, incluso con prev/revisión correctos. Para 208 fijar externamente el SHA del manifiesto, comprobar bytes antes de extraer `data` y registrar fuente, revisión y formato; no autocertificar un rerender como exacto. Para 209 la recurrencia no separa una fuente tonal sincronizada, FAIL. `confidence:null/BLOCKED_FOR_SELECTION`.

### Cortes 210–211 · atribución y testigo externo

[Detalles](CHIRP-AND-CODEX-QA-210-211.md). Una portadora que sobrevive a un ajuste por chirp no prueba una voz separada, FAIL 210. Para una eventual previsualización, ligar evidencia con revisión, objetivos y operaciones completas, incluidos valores anteriores y nuevos. Abstenerse si el verificador falta o solo verifica una etiqueta. 211 PASS QA del paquete técnico, no certificación musical, de plataforma o de integración privada.

### Corte 212 · atribución por movimiento común

[Parámetros, abstención y métricas](CROSS-PARTIAL-DOPPLER-212.md). No usar equivalencia de trayectorias de frecuencia de dos bandas para autorizar una edición RAW. Las bandas disjuntas pueden compartir exactamente una modulación entre dos fuentes; no constituyen testigos de origen independientes. 206 conserva dos SHA de controlador, diferenciados por un único LF y anotados en el [contrato](BP-ONNX-SILENCE-THREADS-206.md). `confidence:null/BLOCKED_FOR_SELECTION`.

### Fase 15 · cortes 213–216

[Índice](PHASE15-SCIENCE-TRANSFER-INDEX.md). Contrato QA 213: fijar PCM, reloj, los cuatro soportes físicos, modelos y tolerancias; distinguir ataque raw, soporte de nota y filtro de duración. El modelo alternativo permite comparar ataques, no valida finales. 214 proporciona receta pública de reproducción por PCM, sin material privado. 216: una máscara NMF con priors de altura no es un testigo independiente de origen ni de final; preservar el original y abstenerse del candidato. `confidence:null/BLOCKED_FOR_SELECTION`.

### Contrato QA 217–219: vínculo atómico y testigos de separación

**217 — PASS técnico:** el verificador recibe contexto y digest de `FM1-ATOMIC-WITNESS/1`; cotejar lista externa por realización, revisión, digest del baseline, identidad, linaje, operaciones, intervalos y evidencia. Entrada: baseline y propuesta, sin referencia. Salida: diagnóstico o abstención, nunca aplicación; recomputar digest no concede autorización. [Entrada sintética y reproducibilidad](CODEX-ATOMIC-BINDING-217.md).

**218 — FAIL avance de testigo alternativo:** cuatro motores / etapas Det sobre el [mismo WAV y referencias congeladas](MIXED-REATTACK-NEURAL-COMPLEMENT-218.md). Asignación uno a uno por altura e inicio ±50 ms y fin máx(50 ms, 20 % del intervalo); eco sin final único no se puntúa completo en ningún motor. No rescatar una nota por coincidencia de motores ni inferir Note Off de estos bordes.

**219 — FAIL avance acústico:** se exige ≥3 dB de mejora mediana por positivo, ≤0,003 FS de RMS en cada ventana previa de bajo seco solo para la prueba. SCNet base falla los huecos aun mejorando error de ataque. [Contrato reproducible, licencia, hashes y coste](SCNET-BASE-LOCAL-BASS-219.md). Los secos son referencias de QA, no entradas de inferencia. Abstenerse de usar un stem que no haya mostrado ganancia independiente y control de atribución. No se promovió un algoritmo, rollback: conservar salida stock.

### Contrato QA 220–223: omisión en mezcla, separación por geometría y recorte fijo

**[220](NATURAL-ALTERNATE-OMISSION-220.md), FAIL experimental**: Immelmann p36 con ±50 ms sobre el inicio diferencial; final de comando separado del borde RMS. Jersey p32 a 11 s, extremos de comando 11,750/11,375 s; contrafactual omitido como control exclusivamente. Salida: ausencia de evidencia tonal complementaria en mezcla en los dos casos; no extrapolar precisión, batería no es sustituto de nota.

**[221–222](STEREO-LAG-INDEPENDENCE-221-222.md), FAIL para material de identidad desconocida**: blanqueo y diagonalización retardada a 44,1 kHz, dos particiones, guarda de rango/estabilidad. El positivo lineal solo valida la implementación en ese dominio; efectos estéreo y alias PCM impiden confirmar la separación por fuente. Abstenerse y conservar baseline.

**[223](TECTONIC-HISTORICAL-RECLIP-223.md), PASS de archivo**: validar archivo resuelto, extraer 604.800 tramas exactas y revalidar WAV, PCM, proyecto y referencias con `realization.py`. No renombrar un render no resuelto al esperado. No modifica la semántica del manifiesto 208. Rollback: retirar únicamente el recorte derivado. `confidence:null/BLOCKED_FOR_SELECTION`.

### Contrato QA 224–226: manifests Momo, ABI y veto a recuperación no demostrada

**[224 PASS PCM](MOMO-PCM-REPRODUCTION-224.md):** recursos LMMS v1.2.2 oficiales fijados por SHA, dos ventanas, clip en tick cero con notas desplazadas 96 ticks, 44,1 kHz float32, suma float64 en orden A/B/K. Salida: diez WAV/PCM exactos y manifiestos `modified` de referencia canónica nueva. Cerrar ante hash distinto o pérdida de 76.800 tramas; no rellenar para forzar coincidencia. Verificador de Codex comprobado localmente; sin cambio a referencia histórica.

**[225 ABI](ARM64-WHEEL-ABI-PREFLIGHT-225.md):** `cp312` AArch64 muestra la mayor disponibilidad de wheel en los locks fijados. Metadatos de archivo no son cierre de dependencias o medición de Pi; mantener ruta ONNX parcial diferenciada de instalación upstream. Prueba física offline pendiente.

**[226 FAIL como testigo](MOMO-ALTERNATE-DURATION-226.md):** referencia Zyn de comando, pitch exacto, ±50 ms inicio, fin máx(50 ms, 20 % del gate). Ningún acierto exclusivo de YourMT3+ en los dos brazos comparados con Dettato; no promover ni extrapolar. Referencias/stems no entran al proponente. `confidence:null/BLOCKED_FOR_SELECTION`.

### 227 · Causa del final corto en Momo: PASS de control, BLOCKED en inferencia

Pista B auténtica reconstruida 224, p52 a tick 144 de 48 ticks, comparación de original, omisión y gate de 24 ticks. La captura RAW de ambos contextos terminó antes del soporte tonal corroborado por las ventanas +270/+340/+390 ms. A/O y H/O son evidencia causal de QA, no fuentes disponibles en máquina. Mantener todos los candidatos stock hasta demostrar soporte de fuente en el PCM observado con reservas independientes. [Medidas y hashes](MOMO-EARLY-END-CAUSAL-227.md).

### 228 · FIN-TIMBRE-CROISE: FAIL de extensión, QA reproducible

Entrada: PCM observado, pitch y final del baseline. Regla congelada: estimar perfil de ocho parciales antes del fin y predecir pares desde impares y viceversa. [Algoritmo, hashes, criterios y vectores](FIN-TIMBRE-CROISE-228.md). 20 TP, 31 FP y 0 FN de clase sintética, no de transcripción; 0/2 testigos naturales y 0/4 contrafactuales. La prueba B−O muestra falta de invariancia aun quitando la mezcla. Rechazado como testigo, sin reserva independiente ni cambio sobre stock.

### 229 · OPL2-SYNCARP-ALTERNATE: PASS de banco, FAIL como corrector

[229](OPL2-SYNCARP-ALTERNATE-229.md) añade seis realizaciones comparadas por WAV+PCM+referencia y huella de entrada al modelo. El adaptador CPU es reproducible en x86-64; no aporta identidades nuevas sobre el conjunto de motores históricos. GM y emisiones percusivas no constituyen referencias. Transferible como comparación, no como selector.

### 15B · 220–223 y 230–233: trazabilidad, música y presupuesto de cómputo

- **220/221–222 · Rechazados como correctores.** [Ausencia de recuperación](NATURAL-ALTERNATE-EVIDENCE-220.json); [lineal PASS](STEREO-LAG-EVIDENCE-221.json) no pasa [control de una sola fuente con efectos](STEREO-LAG-STRESS-EVIDENCE-222.json). No retocar umbral sobre el control.
- **223/230 · Transferible técnico.** [Reclip exacto](TECTONIC-HISTORICAL-RECLIP-223.md) y [matriz 230](TECTONIC-COMMON-230.md) ligan proyecto, referencia y WAV/PCM original, y cada preprocesamiento por separado. Fijar comparación por identidad y tolerancias; duración de comando no equivale a final acústico. Indicadores de error por geometría no son causas corroboradas.
- **232 · PASS desarrollo, BLOCKED selección.** [Parámetros, abstención, controles y rollback](DETTATO-DUAL-BOUNDARY-232.md). Testigo BP exige ambos límites de token RAW eliminado por score y unicidad recíproca sin choque. Exige reserva independiente con propuestas; los controles históricos solo se abstuvieron.
- **231/233 · PASS parcial / FAIL de paridad numérica.** [231](BP-ONNX-MICROBATCH-231.md) conserva notas en el conjunto con lotes más pequeños, pero [233](BP-ONNX-RAW-COHORT-233.md) rompe equivalencia de tensores antes de unir ventanas. Registrar geometría en manifiesto de ejecución y excluir los testigos si su punto de procedencia no coincide. Sin fix universal ni medición ARM64. [Matriz Raspberry Pi 4](RPI4-SCIENCE-MATRIX-15B.md).

### 234–236 · QA de reserva, timbre y separación de etiquetas

[234](ENDLESS-ROAD-RESERVE-234.md): conservar doble render exacto del bajo 8, rechazar mezcla con vías que cambian PCM; referencia de comando y conjunto corroborado separados. 232 produce cero propuestas; cubrir una reserva positiva con oportunidades comprobadas sigue pendiente. [235](ENDLESS-ROAD-PITCH-BRACKET-235.md): **FAIL** de reconstrucción relativa frente a una plantilla global, sin inferir preset. [236](ENDLESS-ROAD-DRUM-ATTRIBUTION-236.md): repetir rama de percusión y verificar exactamente la salida stock; el control de bajo aislado demuestra 23 emisiones GM36 sin percusión. No aplicar supresión temporal: confunde colisiones de fuentes, al menos en este banco. Publicar procedimiento y agregados, no pistas.

### 237–238 · Guardar la discrepancia de evidencia entre realizaciones

[Informe Jersey](DETTATO-DUAL-BOUNDARY-JERSEY-237-238.md). **FAIL de generalización en el contraste positivo archivado, sin modificación del 232.** Identidad SHA del WAV/PCM por brazo, preprocesamiento y lote ONNX exactos, misma altura y distinta causa según la realización. Cuando BP no abre candidato de ataque en el mismo PCM, un candidato visto con bombo añadido no aporta evidencia utilizable para restaurar RAW en la pista seca. Reportar ausencia dentro del criterio, no atribuirla a pérdida posterior ni a ausencia acústica. Salida única transferible: vector agregado de regresión; ningún corrector pasa a modo operativo.

### 239–243 · Contrato de validación selectiva y negativos

[Control QA](PHASE15C-CONSENSUS-QA-239-242.md) y [vectores](DUAL-BOUNDARY-STRUCTURAL-VECTORS-239.json). El cargador debe verificar el enlace de token a evento antes de la geometría 232. No usar testigo de otro WAV ni reporte alternativo de microlote sin verificar la procedencia. Abstenerse con propuesta duplicada, solape/conflicto, veto, falta de reciprocidad y mal soporte; distinguir rechazo efectivo de caso sin exposición. El 243 no añade una reserva, porque ningún input contiene la causa exigida. Mantener `confidence:null/BLOCKED_FOR_SELECTION`. Rollback: conservar todas las salidas stock.

### MilkyGoose 246–247: auditoría de referencia y abstención

[Informe](MILKYGOOSE-CAUSAL-CONSENSUS-246-247.md). PCM 245 exacto; 24/27 contribuciones reproducidas mediante omisiones en stems de evaluación, sin entregar esos stems al proponente. Tres deltas de bajo no reproducibles excluidos. Entre nueve notas de bajo atribuibles, Basic Pitch conserva nueve ataques y Dettato pierde los nueve antes de REPAIR. Cero descartes elegibles: SKIPPED como reserva positiva de 232, sin calibración ni métricas globales. La omisión pre-RAW no se resuelve ajustando el rescate pos-RAW.

### Fase 15D · contratos de evaluación, sin correctores

 [Tectonic 250/251/253](PHASE15D-TECTONIC-PRE-RAW-250-253.md), [negativos 232/252](DUAL-BOUNDARY-HARDNEG-252.md) y [atribución 254](TONAL-ATTACK-DRUM-ATTRIBUTION-254.md). Preservar el identificador de etapa: pre-RAW (pico de ataque), RAW (caída de trama y mínimo de duración), REPAIR (descarte), GROUPED. Los vectores 250 comprueban abstención estructural y el fallo semántico por PCM indistinguible. 252 separa error stock compartido de exposición a recuperación. 254 exige preservar etiquetas y declarar fuente desconocida cuando solo hay coincidencias temporales. No promover ni retocar umbrales sobre estos controles.


### 257 · DUAL-BOUNDARY-232: falso positivo con eco reproducible

[Informe y manifiesto 257](DUAL-BOUNDARY-ARCHIVED-257.md). **No incorporar como selector.** Cinco realizaciones históricas selladas, 14 bajas por puntuación, 13 dentro de soporte, dos propuestas tras todas las guardas. Bass House seco: +1 coincidencia completa con banda dominante (referencia parcial), ninguna identidad perdida en ese eje. Settel con eco: 32/0/0 → 32/1/0, sin pérdidas y con un falso positivo añadido; el seco no propone nada. Esto refuta la suficiencia de las guardas de 232 para despliegue. Conservar Tectonic como desarrollo y Settel L/E como QA negativo; no ajustar las tolerancias sobre él. `confidence:null` / `BLOCKED_FOR_SELECTION`. Rollback: descartar propuestas y conservar GROUPED.


### 258 · Testigo de retardo fuera del ajuste

[HELDOUT-DELAY-WITNESS-258](HELDOUT-DELAY-WITNESS-258.md). **No incorporar como corrector.** Un solo operador aprendido fuera del candidato reconoce 3/3 retardos sintéticos, pero es indistinguible de 3/3 reproducciones PCM idénticas. En Settel E ubica 237 ms exactos y solo explica 2,22 % en el candidato falso de 257. Conservar como QA de ambigüedad y no rebajar la exigencia local. Cero altas/bajas; GROUPED y confianza permanecen intactos.


### 259 · Admisión de contrastes causales de fin RAW

[TECTONIC-RAW-END-ADMISSION-259](TECTONIC-RAW-END-ADMISSION-259.md). **Reproducir diagnóstico; intervención bloqueada.** Dos renders íntegros recién hechos difieren en 585.574 de 604.800 frames. La pareja tonal 7–9 y la de charles también discrepan. El resultado PCM 223/230 congelado no se modifica. En las tres ventanas prematuras el contraste nulo local quedó por debajo de 0,0001 FS, pero eso no demuestra continuidad ni cumple la admisión bit a bit. No restar notas, no promover corrector. Priorizar cadena determinista o nuevo diseño con réplicas nulas antes de ampliar finales.


## Fase 16 · Recuperación neuronal y precisión avanzada

[Índice de fase 16](PHASE16-SCIENCE-TRANSFER-INDEX.md). Mantener `confidence:null` / `BLOCKED_FOR_SELECTION`. [261](LOCALIZED-HARMONIC-FLUX-261.md) es **QA negativo**: la puerta de flujo multirresolución no corrobora los nueve ataques del bajo y acepta modulación y ecos en controles. No integrar ni relajar su puerta. DUAL-BOUNDARY-232 queda congelado con el fallo 257 y Tectonic 259 no sustituye el PCM histórico.

- **260 · A, diagnóstico causal acotado:** [DETTATO-NEURAL-BRANCHES-260](DETTATO-NEURAL-BRANCHES-260.md). Las seis cabezas se mantienen bit a bit con los observadores en 8/8 brazos; sustituir el contexto de la mezcla por el del bajo aislado devuelve 6/7 picos de ataque, cambiar solo el stem directo devuelve 0/7. No implica recuperar notas en inferencia real ni identifica una capa individual. Usar como QA y priorizar localización dentro del camino contextual, no desplegar donantes.


### 262 · Contraste por tramos de Dettato

[CONTEXT-DELTA-262](CONTEXT-DELTA-262.md), **A: diagnóstico causal de laboratorio**. El primer tramo convolucional 0–4 ya cambia el resultado en ambos sentidos. También lo hacen por separado las dos atenciones finales; la GRU final sola no cambia los objetivos. Los trasplantes alteran picos fuera de los objetivos y requieren un donante aislado. No incorporar ni suprimir capas. Próxima prueba: localizar la pérdida dentro de 0–4 o ensayar un testigo conservador a partir solo del PCM original, con fuentes confundibles y reserva nueva.


### 263 · Verificación técnica ARM64 de Codex

[Informe 263](CODEX-ARM64-NATIVE-QA-263.md): CI nativa Ubuntu ARM64 en `87c1f58`, 110 pruebas superadas y una omitida, Basic Pitch ONNX de verdad. Aparte, 8/8 pruebas del servidor y una exportación verificada con el head `79a00cd` en x86-64. No es instalador v0.2.0, marcha física en Pi 4 ni equivalencia entre versiones de ORT.

**Después:** [candidata v0.2.0 experimental](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47549846158/artifacts/15944962147) publicada. Dot reconstruyó el ZIP interior exacto desde `6a3d9f9` y verificó 126 entradas del manifiesto. No incluye modelos ni wheelhouse; no instalada en Pi 4. El head `26e7fb7` tiene la CI ligera en verde y absorbe 260–261.


### Fase 16B · Cierre 232 y diagnóstico por operador

[Índice de fase 16B](PHASE16B-SCIENCE-TRANSFER-INDEX.md). DUAL-BOUNDARY-232 queda **rechazado como selector automático** y congelado con el control Settel 257. [264](CONTEXT-OPERATOR-SPLIT-264.md) verifica paridad y distingue convolución temporal y mezcla de alturas en 0–4: trasladar solo la segunda rescata los picos del bajo en laboratorio, sin reproducir la pérdida inversa y con numerosos cambios colaterales; la interacción coherente D→P reproduce el contraste bidireccional. No usar donantes ni desactivar capas. CONTEXTUAL-CANDIDATE-AUDIT queda experimental, sin selección ni cambios sobre el motor. `confidence:null/BLOCKED_FOR_SELECTION`.


### 265 · Auditoría de contexto original, sin donantes

[CONTEXTUAL-CANDIDATE-AUDIT-265](CONTEXTUAL-CANDIDATE-AUDIT-265.md), **A · diagnóstico; C como validador automático**. Atenuar contexto remoto preservó el PCM local y cambió mapas, pero no creó picos ligados en los 12 auditados; el tope cronológico no expuso ningún objetivo corroborado de bajo. El censo posterior mostró cinco objetivos elegibles por brazo y cero tras el tope. Eco y reproducción deliberada idénticos dieron el mismo pico en las tres vistas. Ninguna identidad recuperada ni F1 válido: conservar como QA, no preferir solo vistas favorables. Nueva prueba requiere diseño de exposición ciego y evidencia diferente.


### 266 · Contraste por carril y bloque

[PITCHMIX-LOCALITY-266](PITCHMIX-LOCALITY-266.md), **A · diagnóstico**. Los vecinos ±1/±2 de los primeros cinco bloques, trasplantados juntos, devuelven 6/6 y 8/8 picos en B→BM; los armónicos seleccionados no. No ocurre al aplicar un solo bloque en ambas ventanas ni se reproduce la pérdida en sentido inverso. La intervención cambia el mapa global y usa donantes aislados; no recuperar automáticamente, no silenciar carriles. Próxima prueba: evidencia de separación local a partir del PCM original, con fuentes próximas confundibles, exposición ciega suficiente y reserva independiente.


### 267 · Ajuste conjunto de octava y falsación de fuente

[OCTAVE-COMPETING-FIT-267](OCTAVE-COMPETING-FIT-267.md), **A · diagnóstico; C · rechazado como selector**. Censo ciego en PCM Tectonic exacto: 9 candidatas BP con RAW a +12/+24, 7 abstenciones y 0 altas; Dettato conserva 144/16/30, cero recuperaciones. Los parciales impares exclusivos reconstruyen una contribución grave, pero también **12/12 intermodulaciones y 12/12 ecos largos** sin nueva fuente. Gemelos de PCM idéntico no distinguen eco y disparo. Conservar vectores y salidas stock, no integrar ni repetir con otros umbrales. Próxima hipótesis debe aportar evidencia separada de novedad temporal o un reloj de referencia acústica admisible.


### 268 · Dos bancos secos, referencia de duración congelada

[DRY-GATE-RESERVE-PREFLIGHT-268](DRY-GATE-RESERVE-PREFLIGHT-268.md), **A · diagnóstico; PASS de admisión técnica**. Dos productores, mismo motor TripleOscillator; doble render con PCM idéntico y 26/26 testigos por supresión individual sin fuga. El soporte operativo termina medianamente +120,49 ms respecto al comando en Stanley y −123,25 ms en Xcalibur. No son correcciones: evaluar reloj de comando y apoyo acústico por separado. Sin inferencia en este corte; los contrafactuales son solo referencia. Congelar receta, SHA y controles; si se usan para ajustar no son reserva. Nada que incorporar a producción.


### Fase 16C · Aprendiz de candidatos y transferencia de contexto

[Índice 16C](PHASE16C-SCIENCE-TRANSFER-INDEX.md) y [contrato 269–270](FM1-CANDIDATE-LEARNER-DATA-CONTRACT.md). 264/266 se conservan como diagnóstico; 265 queda cerrado como selector. El aprendiz PCM (320 bytes de coeficientes+escala en float64) redujo FP en sintéticos, pero perdió positivos y aceptó copias no identificables. En Tectonic auditó 27 candidatos efectivos de Basic Pitch: nueve oportunidades retrospectivas completas, **cero altas con la logística**; la regla simple genera nuevos FP. Rechazado como selector, no reajustar en los mismos datos. La [cohorte funcional provisional de 15](FM1-PRACTICE-COHORT-16C.md) distingue importaciones y capacidades, sin modificar PRACTICE. Codex `85b0745` incorporó documentación hasta 268, CI 119 PASS+1 omitida; RC1 aún sin publicar en la revisión. Pi 4 física pendiente.


### 271–272 · Ensayos de duración y subgrave seco

[Dos relojes 271](DUAL-CLOCK-STOCK-271.md): Stanley BP obtiene 5 notas completas de comando y 0 de soporte; Dettato pierde sus 16 ataques RAW al llegar a GROUPED y emite 20 eventos de percusión sin fuente de percusión. Xcalibur exhibe finales tardíos en ambos relojes. [pYIN 272](PYIN-SUB-VOICE-272.md): 19/20 ataques correctos (1 FP), **16/20 notas completas de soporte**, frente a 0 de ambos motores en el mismo PCM. No conserva todas las identidades de comando o RAW y no separa fuentes en mezcla; solo método de diagnóstico acotado, no activar. Próximo paso: reserva de otra cadena y atribución temporal preparada antes de comparar, sin reajustar este alcance.


### Cierre de esta tanda · Reserva IDMT y RC1 publicada

[273](PYIN-IDMT-TRANSFER-273.md): pYIN fijo aporta 14 identidades completas exclusivas en cuatro líneas de bajo eléctrico, pero pierde 39 de BP y baja F1 de nota completa de 24,80 % a 23,93 %. No extender el resultado seco de 272 ni unir detectores. [Auditoría RC1](RPI4-V040RC1-INDEPENDENT-QA-16C.md): ya publicada; reconstrucción exacta de 350.059 bytes/139 entradas más manifiesto. En local 1/3 suites completas pasa sin cambios; dos repeticiones fallan solo por ESRCH en la prueba de salida del trabajador, reproducible en 4/10 aisladas y acotada al observador de prueba. Variante local del observador 10/10 y suite 122+1 omitida, sin modificar artefacto ni Codex. Dual offline ARM64 genérico con preparación online y ruta Basic Pitch ONNX parcial; Pi física pendiente.


### 274 · Predicción de timbre FM por índice temporal

[FM-DYNAMIC-SURROGATE-274](FM-DYNAMIC-SURROGATE-274.md), diagnóstico **FAIL para producción**. Predicción de 16 armónicos en altura/velocidades retenidas sin ancla PCM objetivo. MSFA: 0,020700 estacionario → 0,002439 dinámico en mediana, pero dos voces empeoran frente al comparador temporal en casos individuales (>0,010) y el filtro admite indebidamente el negativo de dos pares con eco. No usar el ajuste como identificación de preset, selector o sustituto FMP2/FVS1. Sin cambios de pesos, vectores, firmware o motor.


### 275–276 · Final acústico y dependencia de candidatos emitidos

[275](PROFILED-RELEASE-CENSOR-275.md): cero correcciones válidas en 12 releases compactos y cero cambios en ocho candidatos de los dos bancos secos; dos cambios espurios ante eco. FAIL, no retocar la misma guarda. Los dos bancos 268 se regeneraron por SHA de PCM y referencias. [276](PROPOSAL-CAUSAL-READBACK-276.md): 26 inferencias de supresión individual. En Stanley seis ataques correctos dependen del comando propio, pero cuatro también cambian al retirar otro. La causalidad del detector no es etiqueta de instrumento: usar como QA, nunca contrafactuales como entradas ni pseudoetiquetas. No se activa selección automática.

### Corte 277 · QA de identidades bajo emparejamientos máximos

[MATCH-IDENTITY-ROBUSTNESS-277](MATCH-IDENTITY-ROBUSTNESS-277.md): separar cardinalidad, cobertura segura y ambigua, y pareja única. 689 grafos exhaustivos y cuatro vectores temporales; se conservan los TP/FP/FN en archivos de Tectonic y Stanley. Una referencia de ataque de v2.77 en Tectonic admite dos emisiones. Para Codex: incorporar solo como QA opcional de conservación, sin alterar el evaluador stock ni etiquetar automáticamente. Los posibles cambios de identidad no son pérdidas confirmadas; no se activa selección automática.

### Fase 16D · Candidatos emitidos y evidencia especializada

[Índice 16D](PHASE16D-SCIENCE-TRANSFER-INDEX.md) y [contrato de datos](FM1-EMITTED-CANDIDATE-DATA-CONTRACT.md). [Corte 278](EMITTED-CANDIDATE-CENSUS-278.md): 146 filas de Basic Pitch y Dettato por etapa en cuatro realizaciones derivadas reproducibles. Dos referencias nuevas de altura y soporte en LB302; no hay reserva independiente ni negativos reales inequívocos suficientes: entrenamiento **BLOCKED**. Los desconocidos no son falsos positivos confirmados. [Corte 279](PYIN-EMITTED-PITCH-WITNESS-279.md): la periodicidad confirma 7/8 parejas de ataque admitidas, pero también emisiones sin verdad fuerte. Pasan un armónico espurio y los cuatro ecos indistinguibles de reproducciones deliberadas; no distingue un evento nuevo. No usar como selector ni sustituir motores. `confidence:null` / `BLOCKED_FOR_SELECTION`.
