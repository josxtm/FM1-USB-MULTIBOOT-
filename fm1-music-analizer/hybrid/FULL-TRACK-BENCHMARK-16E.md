# Benchmark de composiciones completas — fase 16E

Fecha UTC: 2026-12-05. Estado: diagnóstico de estabilidad y recursos, **no certificación de precisión musical**. Revisión científica fijada: Dot `9a651d8` (corte 277); no se incorporaron investigaciones posteriores. Entradas y resultados nota a nota permanecen locales; no se publican audio ni MIDI. Manifestos locales de entrada sellados antes de inferir: Trilithon `344a5537e77169132acebfb50960f2d9ea26279443a88a92458b96126b691e19`; dos entradas adicionales `66e8acef79aa103631d5cd25db96e2bf017119612517e780b01ca2a79048e74c`.

## Fuentes completas y límites

- **Trilithon**, Saga Musix, mezcla FLAC publicada por el autor, techno, [fuente](https://sagamusix.de/en/music/#t-trilithon), CC BY-NC-SA 3.0; solo investigación no comercial. FLAC SHA-256 `47dfe26bcdbc1d1067be10d07cbe8d7938a8cb7ad1d2850e1800a68f8f27b0c9`, coincide con el documentado por Dot. Decodificado sin remuestreo a WAVEX PCM24 estéreo 44.100 Hz, 10.715.328 tramas, 242,978 s; WAV `f660234b771a28c9a180524ae19def2b0279054cdb4540a69af64aa07fb10e07`, PCM intercalado int32 little-endian `7e8aea6802fbf67a671aad857dfbaceb978559ac367aca3a27cc755537c55342`. La referencia histórica solo cubre un extracto de bajo y no es una partitura exhaustiva de la mezcla.
- **Caesium**, Software-Entwicklungskit, [fuente y licencia CC0 1.0](https://github.com/ichbinsoftware/everythingisremixed/tree/7503f389b840497702da323309540852c7639fd9), revisión `7503f389b840497702da323309540852c7639fd9`. Se usa el archivo publicado `6.Caesium_Master.m4a`, no una suma de stems. AAC SHA `075bb20019df340b48c19522c84465768581c2cf191a94067b067bdc1ec45368`; WAV FLOAT32 estéreo 48.000 Hz, 10.951.616 tramas, 228,159 s, SHA `174202c05fbc50d1d9284e2e71feb1d3f76536e982650bcaa2e2951c3e523fd4`, PCM float32 little-endian `9d510229dcbb016a009ee3402fbdb243b4c0df2765ab10d2e041d01ea4cb81f7`. Sin referencia exhaustiva disponible.
- **Resonance**, Scott Buckley, mezcla completa MP3 del autor, dark electronica, [fuente y licencia CC BY 4.0](https://www.scottbuckley.com.au/library/resonance/). Atribución: “Resonance” by Scott Buckley — CC BY 4.0, www.scottbuckley.com.au. MP3 SHA `264be9c44c32419b6de70f0ac24c92f81401419419c8fb111b8e19e62261331b`; WAV FLOAT32 estéreo 44.100 Hz, 11.730.145 tramas, 265,990 s, SHA `94067c79c4f15e0e6457cdaed10e875b901e5867407077b2a24d33280e5775ad`, PCM float32 little-endian `39191bc47a4e55188186e592676e4b9b08111e6de7dc282a2e3193d75373794f`. Sin referencia exhaustiva disponible.

Las dos últimas fuentes son con pérdida; no se presume igualdad con el máster sin comprimir. Se usó FFmpeg 7.1.5 para decodificar a WAV sin cambiar frecuencia ni canales; la duración decodificada es la física del WAV, y puede diferir de metadatos de contenedor por padding. Ninguna canción se dividió para presentarla como obra independiente.

## Basic Pitch stock

Modelo ONNX 0.4.0 SHA `2c3c1d144bfa61ad236e92e169c13535c880469a12a047d4e73451f2c059a0ec`, ONNX Runtime 1.32.0, NumPy 1.26.4, librosa 0.10.2.post1, soxr 1.2.0, SoundFile 0.14.0, Python 3.12.14. Linux x86-64, Intel Xeon Platinum 8573C, 3 CPU visibles; `OMP_NUM_THREADS=2`, `OPENBLAS_NUM_THREADS=1`. `pipeline.py` SHA `0f32b8f9c7df9c77aa7ffff0533d1e55b866b47b4bd89e0b740ac868e65be726`, `adapters.py` `975c967d018096a8a104f68cf10288bada00442430f8d91d83cd2926d318a9d3`. `measure_full_run.py` `c75d9093f919414b008ecba671c32c1b857150146698a310b404cf484dc1638b` muestrea árbol y PSS/RSS cada 0,5 s: no representa el pico exacto de cgroup.

| Obra | Emisiones admitidas | Cuarentena | MIDI exportados / abstenciones | Tiempo total | RSS máximo hijo | PSS máximo muestreado |
|---|---:|---:|---:|---:|---:|---:|
| Trilithon | 1.583 | 0 | 1.583 / 0 | 9,593 s | 473.784 KiB | 483.136.512 B |
| Caesium | 781 | 0 | 781 / 0 | 15,856 s | 450.600 KiB | 457.056.256 B |
| Resonance | 838 | 0 | 838 / 0 | 14,809 s | 480.164 KiB | 487.092.224 B |

Archivos ZIP verificados por esquema, hash WAV, cuarentenas, JSON/CSV y reimportación MIDI: SHA respectivamente `36dac19cf2cfbd123f6fd55421c77be0f5d54c7d408c7b13afd3ea87d776690a`, `170dd51e6371c6fffb326a3be210acd5f7b6bf27942f4f52bc6ad35245852008`, `478dfbc96ea1972e8961c3878dc71f4272709be8828b5b2aaea53106bad80e0e`. El primer ensayo comenzó antes de Dettato; los dos últimos compartieron CPU con Dettato de Trilithon. Son mediciones únicas bajo carga compartida, no comparaciones de rendimiento controladas ni cifras de Raspberry Pi.

Intervalos cronológicos de 30 s, **no etiquetas de estructura musical**: Trilithon `[196,133,192,174,203,280,216,187,2]`; Caesium `[10,98,149,93,126,90,131,84]`; Resonance `[52,56,87,107,128,116,98,161,33]`. Son conteos de emisiones, no omisiones, falsos positivos ni evidencia de que una sección sea más difícil. `summarize_fulltrack.py` reproduce los intervalos a partir de WAV y ZIP locales verificados.

## Puertas pendientes

- TP/FP/FN, precisión/sensibilidad/F1, errores de inicio/final, atribución instrumental y reataques: **BLOCKED** para la mezcla completa sin anotación exhaustiva; una referencia parcial no permite contar falsos positivos globales.
- Dettato stock de Trilithon: **en ejecución al registrar este informe**; no hay resultado ni métricas declaradas hasta validar el ZIP. RAW/REPAIR/GROUPED por canción completa, otros dos Dettato y maestro privado: **SKIPPED/BLOCKED** según disponibilidad.
- No se asignaron intro, drop u otras secciones sin referencia. No se usaron respuestas para ajustar motores. El contraste multiarquitectura detallado es sintético; falta música completa idéntica en ambas arquitecturas. No se modifican muestras, proyectos ni motor maestro.

## Resultado posterior: Dettato stock, Trilithon completo

**PASS técnico acotado**, no precisión musical: Dettato 2.0.1/Torch 2.6.0 CPU procesó el WAV completo fijado en x86-64. ZIP `d2231ed1154f1df20f66a723eee584ff5d521227575c2afcf779043279e658ae` verificado con JSON/CSV y reimportación MIDI: **8.536 emisiones admitidas, cero cuarentenas**. De ellas 4.144 fueron etiquetadas como percusión y 4.392 sin ese rol; la etiqueta del motor no es atribución instrumental corroborada. En MIDI se exportaron 6.918 y se registraron **1.618 abstenciones** por notas de igual altura en el mismo canal solapadas o contiguas entre pistas; JSON/CSV conservan las 8.536. No se asignaron canales ni instrumentos inventados para ocultar ambigüedad.

Tiempo total `1106,181 s`, usuario `1072,429 s`, sistema `784,897 s`; pico RSS muestreado del árbol `3.989.958.656 B`, PSS muestreado `3.987.552.256 B`, espacio virtual muestreado `4.452.913.152 B`, máximo RSS de hijo `3.896.216 KiB`. Se muestreó cada 0,5 s: no equivale a pico exacto agregado de cgroup. Durante la misma ejecución se realizaron otras pruebas, incluidas dos pasadas de Basic Pitch; el tiempo no es comparación aislada. El consumo observado en x86-64 supera el presupuesto orientativo de 2,5 GiB, pero no es medición Pi ni predicción exacta de su consumo. Fuente de modelo SHA `0aaffa4a736ec77bd4085903f7fa08aad3db5b5109b84266623bcee888fd9e52`.

Comparación diagnóstica del mismo WAV: 603 parejas de igual altura/inicio, 980 emisiones BP sin pareja y 7.933 Dettato sin pareja; 697 pares candidatos de octava y 2.322 solapamientos. En el matching máximo, 569 parejas son forzadas y 34 no forzadas; 109 tienen finales alineados por el criterio descriptivo. Estas relaciones no son TP/FP, no acreditan corrección ni generan propuestas. No se obtuvieron por separado las etapas RAW/REPAIR/GROUPED en esta pasada stock; siguen pendientes como comparación de etapas. El test de transferencia PRACTICE local verificó el manifiesto y conservó las 8.536 emisiones con tempo desconocido; no es integración de firmware. Dettato para las otras dos obras se ha iniciado secuencialmente; no se registran resultados hasta completarlas y verificarlas.

## Reproducción del procesamiento

Obtener las mezclas completas desde las fuentes y licencias citadas; verificar primero los SHA de origen y conservar cada archivo. Usar FFmpeg 7.1.5 para decodificar sin remuestreo: `ffmpeg -i entrada.flac -c:a pcm_s24le trilithon.wav` para el FLAC y `ffmpeg -i entrada.m4a -c:a pcm_f32le caesium.wav` o `ffmpeg -i entrada.mp3 -c:a pcm_f32le resonance.wav` para los archivos con pérdida. No se afirma que otro decodificador o versión genere idéntico contenedor o PCM: contrastar ambos hashes y geometría antes de comparar. La aplicación requiere sus entornos y modelos locales correspondientes; no se incluyen los pesos en este informe.

Desde la raíz del repositorio, con rutas locales y hashes de modelo verificados, ejecutar por ejemplo:

```sh
python fm1-music-analizer/hybrid/measure_full_run.py \
  --python /ruta/al/entorno/bin/python --wav /ruta/a/la/cancion.wav \
  --engine basic-pitch --model /ruta/al/modelo.onnx --sha256 HASH_MODELO \
  --out /ruta/nueva/resultado.zip --log /ruta/nueva/ejecucion.log \
  --report /ruta/nueva/recursos.json
python fm1-music-analizer/hybrid/summarize_fulltrack.py \
  /ruta/a/la/cancion.wav /ruta/nueva/resultado.zip --out /ruta/nueva/resumen.json
```

Para Dettato utilizar `--engine dettato` y el manifiesto local del modelo con su SHA correspondiente. El ejecutor impide sobrescribir sus salidas; ejecutar cada motor por separado y preservar también los errores. Para una comparación de recursos rigurosa, repetir sin otros trabajos y medir cgroup por etapa. La existencia de un ZIP no certifica inferencia ni exactitud musical; el informe verifica la integridad del contenido pero no sustituye referencias independientes.

## Discrepancias por intervalo: Trilithon completo

Asignación por instante de ataque, intervalos cronológicos de 30 s; cada fila muestra parejas de igual altura/inicio, emisiones Basic Pitch sin pareja y emisiones Dettato sin pareja, respectivamente. En las parejas se usa el ataque de Basic Pitch. El emparejamiento es global y máximo, no se recalcula por intervalo; las cifras excluyen emparejar eventos cuyo rol estimado de percusión difiere. Es una localización de desacuerdos entre motores, **no una estimación de omisiones o falsos positivos**, ni una clasificación de secciones:

| Intervalo s | Parejas | Solo Basic Pitch | Solo Dettato |
|---|---:|---:|---:|
| 0–30 | 62 | 134 | 587 |
| 30–60 | 31 | 102 | 1.025 |
| 60–90 | 85 | 107 | 1.003 |
| 90–120 | 63 | 111 | 947 |
| 120–150 | 100 | 103 | 1.081 |
| 150–180 | 132 | 148 | 1.464 |
| 180–210 | 70 | 146 | 1.113 |
| 210–240 | 60 | 127 | 713 |
| 240–242,978 | 0 | 2 | 0 |

Por ejemplo, 150–180 s concentra el mayor número de emisiones sin pareja Dettato en esta comparación. Sin una referencia completa no puede determinarse cuántas son aciertos ni atribuirse el desacuerdo a una causa acústica. La etiqueta de percusión es estimada y no acredita la fuente instrumental.

## Resultado posterior: Dettato stock, Caesium completo

**PASS técnico acotado**, no de precisión musical: WAV congelado de 228,159 s, Dettato 2.0.1 CPU, ZIP SHA `43a9e5821d168d62a6abd939d47d2b573de90539563fa190cadb50880c1687d1`, validado con JSON/CSV y reimportación MIDI. Se conservaron **2.999 emisiones**, cero cuarentenas; MIDI contiene 2.367 y registra **632 abstenciones** por conflictos de representación. Los eventos originales permanecen en JSON/CSV. Tiempo `966,461 s`; RSS máximo muestreado del árbol `3.914.309.632 B`, PSS `3.911.884.800 B`; muestreo 0,5 s, no es pico cgroup ni medición en Pi. La prueba compartió máquina con tareas de verificación breves y no constituye una comparación controlada de rendimiento.

En el mismo WAV el comparador encontró 457 parejas de altura e inicio, 324 emisiones exclusivas BP y 2.542 exclusivas Dettato, 1.379 solapamientos y 391 pares candidatos de octava. No son TP/FP ni demuestran mayor precisión. Faltan referencias completas y etapas internas RAW/REPAIR/GROUPED. La tercera obra, Resonance, comenzó después de finalizar la segunda; no se presenta resultado hasta validar su salida.

### Resonance recuperado y corte científico 302 — 2026-12-06 UTC

La salida Dettato stock completa de Resonance se recuperó y verificó: 3.488 eventos en JSON/CSV, cero cuarentenas, 2.725 notas MIDI y 763 abstenciones; código de salida 0. Comparador: 151 parejas, 687 emisiones exclusivas BP y 3.337 Dettato; no son TP/FP. Tiempo 1.063,603 s; RSS del árbol muestreado 4.217.761.792 B, no pico de cgroup ni medición Pi. SHA ZIP `64fefb52b1ea3a2d786fcb94620a4988543fe545ce259a13a991d1631aab1bd7`. Sin referencia exhaustiva no se calcula precisión global. Las tres canciones se procesaron con ambos motores stock; no se registraron separadamente RAW/REPAIR/GROUPED.

La revisión selectiva de Dot `380a2ff`, corte 302, se documenta en `REANUDACION-16E-CORTE-302.md`; no se fusionó la rama documental. Transkun y las reglas rechazadas siguen desactivados, sin selección automática ni sustitución global de GROUPED. El entorno recuperado tenía árbol limpio en `9417048`; se incorporó por avance rápido el informe remoto `985ce7e`. Se conservan RC2 y el maestro privado.
