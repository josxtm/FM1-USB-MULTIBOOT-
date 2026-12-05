# BP-ONNX-MICROBATCH-231: memoria menor, activaciones no equivalentes

**PASS para igualdad musical en el banco probado; FAIL para equivalencia universal de activaciones.** Candidato de ingeniería para estudiar en Pi 4, no cambio por defecto ni licencia para reutilizar las activaciones como procedencia del baseline.

Premisa congelada SHA `130ccd8a6ad4f7099d1b13f225d8bcc824d8982c08b6f795e58d944dd137236f`, controlador QA `c054eba76841664fdaebfd9c68ad25b33668d0dc990bf1211a1b20b5e3f816e3`. Mismo Basic Pitch ONNX 0.4.0, modelo SHA `2c3c1d144bfa61ad236e92e169c13535c880469a12a047d4e73451f2c059a0ec`, ORT 1.20.1 CPU, NumPy 2.2.6, intra=2/inter=1. Un proceso frío por variante. La prueba conserva PCM, ventanas de 43.844 muestras, solape 7.680, prefijo 3.840, padding stock al final, orden, recorte de matrices y **una sola decodificación al final**. Varía únicamente cuántas ventanas contiguas consume cada llamada ORT. No dividir el decodificador por bloques; conservar soporte, máscara y Melodia. No cambiar orden de llamadas retrospectivamente por F1.

Entradas: [Tectonic 230](TECTONIC-COMMON-230.md); estrés de 73,571 s con cinco repeticiones del PCM de entrada de Tectonic, cada una seguida de un segundo exacto de ceros (no canción independiente); cero exacto de 21.830 muestras [206](BP-ONNX-SILENCE-THREADS-206.md). Verificación adicional con Neon exacto 107 (PCM 48 kHz, media F32, resample_poly 147/320 → 22,05 kHz) y Monodream K exacto 122 (PCM 44,1 kHz, media F32, polifásico 1/2). No ajustar la configuración sobre estos casos. [Evidencia con hashes, tamaños, tiempos y matrices](BP-ONNX-MICROBATCH-EVIDENCE-231.json), SHA `dbc16558edddb9dc8b2719ea547a6bdabfc2f08fb1d022c72dd6a7b3fe55d74a`.

| Entrada | Emisiones iguales en los tres tamaños | RSS de lote entero → lote 1 |
| --- | ---: | ---: |
| Tectonic, 9 ventanas | 173 | 252,80 → 192,92 MiB |
| Estrés, 45 ventanas, 2 repeticiones | 849 en ambas | 612,19–612,25 → 250,76–254,54 MiB |
| Neon, 19 ventanas | 146 | 358,34 → 201,64 MiB |
| Monodream K, 9 ventanas | 45 | 252,14 → 192,24 MiB |
| Silencio, 1 ventana | 0 | 174–175 MiB |

Igualdad exacta de orden, altura, inicio, fin y amplitud **de las notas emitidas** dentro de estos perfiles. En Neon, tanto lote 1 como lote 2 cambian la matriz de ataques hasta **0,140105** frente al lote 19, antes del decodificador (fila 332, columna 51: 0,248050 → 0,107945). No es solo un redondeo despreciable y no se sabe qué ocurrirá con casos más cerca de umbral; el resto de Neon 107 no se usa como prueba de equivalencia de proveedores. Los lotes 2 también introducen cambios menores en Tectonic/Monodream/estrés. En el silencio, las matrices ONNX permanecen finitas y el ataque derivado en el posprocesamiento repite los 7.480 valores no finitos de [206](BP-ONNX-SILENCE-THREADS-206.md), con cero notas en todos los tamaños solicitados (una ventana real). No se saneó silenciosamente.

En estrés, lote 1 reduce alrededor del **58–59 % de RSS** en x86-64. Tiempos ONNX sin carga ni decodificador: lote entero 1,41–1,52 s; lote 1 1,04–1,05 s; lote 2 0,84–0,92 s. No es tiempo en Raspberry Pi 4, WASM, proveedor diferente ni producción de pistas completas. No convertir la diferencia entre lotes en confianza. Antes de integrar: repetir en aarch64 real, medir cgroup y RAM de todo el backend, exigir conservación de todas las identidades y estudiar las activaciones alteradas y los candidatos fronterizos. Si se usa otra geometría de lotes, registrar la procedencia de esa variante y excluirla de equivalencia de testigos. Rollback: conservar tamaño y ejecución de referencia.

Código/pesos de Basic Pitch según [licencia upstream](https://github.com/spotify/basic-pitch/blob/main/LICENSE); no se readjuntan pesos. `confidence:null/BLOCKED_FOR_SELECTION`.
