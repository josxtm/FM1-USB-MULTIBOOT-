# FM1-FLOW-LAB-003 · MULTICORE OPTIMIZATION · 0.4.0
Fecha UTC 2026-12-31. Base exacta 46566bc881594b23e40123cc539afc97fc93459e, rama lab/fm1-flow-lab-003. [DIR-SYNC 0.3.0](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/264#issuecomment-8258100071). Sin merge, SEQTIK, WAV, hardware conectado desde este entorno ni coste adicional.
   
## Estado inicial
Prueba física **comunicada por el propietario**, no ejecutada por DOTJOS: WAMR AOT 0.3.0, cargas nominales 16/32/64/128 notas; DSP medio 33,9/57,7/76,1/80%; cero XRuns y vacíos, ensayos parciales detenidos manualmente. Sin trazas crudas, tiempo completo ni calor/latencia acreditados. No se repite 0.3.0. Fuente exacta 80 archivos textuales Git blob contrastados y dos APK históricos recuperados privados; 81 entradas del manifiesto SHA256 exactas. Original FMX (629.783 bytes) SHA b3be5876d7417a52ddba7a2691b94f1a7a0922fde2f205e704c1c975433671bb y WASM SHA 5fb02aebb600edcc319d58e76e01e8c1115271831ea8e149a2e5ef081060be05. AOT ARM64 existente 64.276 B SHA 4134df0ffa347221c7d731f4956f21b0ea599791d8945b4889e4388e69e8505c recuperado/recalculado. AOT Linux x86_64 74.264 B SHA 089f58a57273812df1bbe3b63eb47d62394e96004a3d397712ecb8118d25bfaf, regeneración idéntica por wamrc fijado. El original y los AOT privados no se incluyen en APK/ZIP/GitHub.
   
## Arquitectura
- 1/2/4/8/16/32 instancias independientes del mismo instrumento FMX. Secuencial mantiene algoritmo original; paralelo usa 2/4/8 trabajadores solicitados (efectivos según número de pistas y CPU disponible, dejando una). Cada worker crea, usa y destruye Rack/instancias/exec_env y entorno WAMR en su propio hilo. Arranque y descarga serializados. Cada worker conserva su módulo AOT aislado; más memoria de módulo que el secuencial, sin compartir estado mutable. Wasmi también conserva single-owner. Inicialización, eventos, síntesis y liberación permanecen en el mismo propietario.
- Coordinador entrega lote de eventos fijo (máximo 1024, rechazo explícito), barrera de generación por bloque; los workers escriben buffers separados. Si falla uno, no se publica el bloque. Suma en orden de pista, mismo gain 0,32/n y limitador, evitando variación del redondeo por reducción paralela. Sin asignaciones de buffers por bloque ni espera/mutex dentro del callback Oboe. STOP cooperativo entre bloques; AOT fijado sin fuel, no se mata un hilo activo.
- Optimización conservadora: si no hay gate activo y bloque DSP es exactamente cero, se omite solo la suma a mezcla. Se ejecuta siempre process() de todas las instancias, incluido efecto residual y estado libre. No se presume que ausencia de gates implica ausencia de colas. El ABI 1 exacto solo exporta init, reset, getNumParams, noteOn, noteOff, process, getAbiVersion y memory. No hay contador de voces físicas ni prueba explícita de quiescencia; los gates aceptados se cuentan por pista y nota, voces DSP físicas N/D. No se alteran binarios ni cuotas originales por instancia.
- TEST SILENCIOSO solo pone a cero la salida del callback **después** de consumir el mismo PCM. DSP, mezcla, FIFO, Oboe, sample rate y frames siguen activos. STOP separado. Estadísticas reales de XRuns, vacíos, frames, DSP medio/p99(cota histograma de 100 us)/máximo, última ventana de 188 bloques, elapsed productor, latencia estimada Oboe por timestamp y FIFO app cota superior. API29+ estado térmico, API30+ headroom cada >=10s, batería temperatura inicial/máxima; N/D si no disponible, no temperatura CPU ni medida acústica. No modifica gráficos ni estado DSP original.
   
## Dependencias
Mismas versiones y revisiones 0.3.0: WAMR2.4.1 b124f70345d712bead5c0c2393acb2dc583511de; Oboe1.9.3 b15f5e39c01a7ada306d959e5129620b145fb8b4; Wasmi0.47.2 y Cargo.lock mismos paquetes; Rust1.90.0, NDK r27c, SDK35, ECJ3.39.0, build-tools35. Las dependencias se recuperaron desde fuentes oficiales con tar de commits, 1884/1161 archivos cotejados con las copias exactas, y SHA SDK/NDK/ECJ fijados. Ver NOTICE.txt y REPORT-0.3.0.md. Se reutilizan únicamente fuentes y librerías compatibles; no se añade otro motor ni modelo. Alteraciones son wrapper de laboratorio. No se distribuye toolchain.

## Verificaciones independientes

RED: capacidad anterior 8; GREEN 32. FIFO de 500.000 eventos, overflow, lectura parcial, 49 frames ausentes: PASS. A/B contra Rack original: WAMR 4/16/32 instancias, Wasmi 2; 524.288 valores float comparados, diferencia absoluta máxima 0, incluyendo cambios de parámetros, ataque, release, reactivación y 80 bloques de colas por caso. Se omiten 64/256/512/32 sumas de bloques exactamente cero respectivamente; ningún process omitido. Aislamiento 32 rutas y rechazo inválido PASS. Test silencioso: mismos frames consumidos, vacíos y carga previa; solo salida final cero. Comparación numérica en memoria sin generar WAV ni archivos sonoros.

### Benchmark Linux x86_64 compartido (300 bloques por combinación)

Bloque 256 frames/48 kHz: presupuesto 5,333 ms. No representa ARM64 real; ejecución offline en anfitrión compartido, parte del lote coincidió con compilación. Gates admitidos = 16 por instancia, no voces físicas.

| Instancias | Workers | Gates | media ms | p50 ms | p99 ms | fuera de plazo /300 |
|---:|---:|---:|---:|---:|---:|---:|
| 4 | 1 | 64 | 2.773 | 2.184 | 11.251 | 28 |
| 4 | 2 | 64 | 2.990 | 2.581 | 9.985 | 24 |
| 4 | 4 | 64 | 3.710 | 3.007 | 12.991 | 73 |
| 8 | 1 | 128 | 6.774 | 6.058 | 20.352 | 193 |
| 8 | 2 | 128 | 5.464 | 4.532 | 24.574 | 95 |
| 8 | 4 | 128 | 5.489 | 3.728 | 34.803 | 91 |
| 8 | 8 | 128 | 5.523 | 4.723 | 16.949 | 125 |
| 16 | 1 | 256 | 9.634 | 9.188 | 18.501 | 286 |
| 16 | 2 | 256 | 9.792 | 8.946 | 21.939 | 262 |
| 16 | 4 | 256 | 7.859 | 6.486 | 22.614 | 206 |
| 16 | 8 | 256 | 13.307 | 10.026 | 62.945 | 272 |
| 32 | 1 | 512 | 22.483 | 18.343 | 66.299 | 300 |
| 32 | 2 | 512 | 17.040 | 12.914 | 69.964 | 300 |
| 32 | 4 | 512 | 16.345 | 14.884 | 37.766 | 300 |
| 32 | 8 | 512 | 20.155 | 18.080 | 53.182 | 299 |

16 instancias: cuatro workers reducen media 9,634→7,859 ms (18,4%; 1,23×); 32: 22,483→16,345 ms (27,3%; 1,38×). Ocho workers no mejoran aquí. 16 y 32 no cumplen plazo en este host: no se acredita tiempo real ni polifonía física. Elegir experimentalmente 1/2/4/8 según tablet, sin aumento indiscriminado.

## APK y protocolo físico

APK 0.4.0: 2310718 bytes, SHA256 fc3cfa48bae0409e438cd9ef994753a54504f7798979cd15b49202623c362f19, DEX 015cae786ba6f0e128ea727fd288207688ce04c252ff16fe2552c3d4997f01b0; CRC 8/8. Firma experimental v2/v3, certificado SHA256 943b443f794d86330426e49fd8c53d3b7d5dc504d741c71f4a276f729534b180. Identidad org.fm1.flowlab.lab4; coexistencia con 0.3.0, sin Termux. ARM64, min26/target35, ELF y ZIP 16 KiB, sin permisos, sin FMX/AOT/WAV/secretos.

En tablet: importar los mismos FMX/AOT; ejecutar 4, 8, 16, 32 instancias con workers 1/2/4/8 según disponibilidad, comparar TEST normal y SILENCIOSO con 46060 bloques (~245,7 s de programa), observar ocupación media por ventana, p99, XRuns, vacíos, latencia estimada, térmica y gates, STOP; anotar API real y valores N/D. Verificar escucha A/B física únicamente en tablet, sin muestras/exportaciones. Si aparece sobrecarga, reducir workers o instancias. No hay validación Android física, temperatura medida ni latencia medida en esta entrega.

## Dictamen
GO_EXPERIMENTAL_PARTIAL: implementación, equivalencia exacta de muestras de control y APK verificadas. NO-GO para capacidad real sostenida 16/32, polifonía física, optimización de suspensión process() y admisión de producción. Pendiente prueba agrupada en tablet. No se toca SEQTIK.
