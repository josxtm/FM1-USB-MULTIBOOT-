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
