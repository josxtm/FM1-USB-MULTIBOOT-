# FM1-FLOW-LAB-002 · Optimización 0.3.0

**Recomendación de laboratorio: WAMR AOT para la próxima prueba física.** En el banco Linux, Wasmi excedió el presupuesto en casi todos los bloques a partir de dos instrumentos. WAMR completó los 3.001 bloques de dos instrumentos dentro del plazo. Con ocho instrumentos, WAMR llegó tarde en 58 bloques. Esta versión no está acreditada para tiempo real sostenido en Android.

## Punto de partida y alcance

Ejecución 003, 31 de diciembre de 2026 UTC. [DIR-SYNC anterior](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/264#issuecomment-8257465236), [base 0.2.0](https://github.com/josxtm/FM1-USB-MULTIBOOT-/commit/8ff6af313f3adb26633f79cb2379d6e6164ef62b), [fuente compilada](https://github.com/josxtm/FM1-USB-MULTIBOOT-/commit/3afe02373fcbf2806c672c0edbf7b4dedeece40b). Rama lab/fm1-flow-lab-002. Sin integración, merge, CI, cambios de SEQTIK, WAV ni servicios de pago.

El propietario comunicó una [prueba física de 0.2.0](evidence/v3/physical-0.2.0.json) con 16 voces sostenidas, 46.060 bloques, 1.621 tardíos (3,52 %), cuatro cortes y máximo de 28.386 µs. No se proporcionaron modelo, API, ruta ni traza cruda. La medición es del propietario y se conserva separada del banco producido por este laboratorio.

## Matriz de cálculo

Mismo instrumento original en todas las pistas. Instancias separadas, 16 notas activas por instancia, velocidad 94, notas 60–75 desplazadas un semitono hacia abajo por cada pista sucesiva. Misma carga en ambos motores. Estéreo F32, 48 kHz y 256 tramas. Tarde significa más de 5.333.333 ns por render y mezcla. Linux x86-64 compartido, 32 bloques de calentamiento. Tres series de 1.000, 1.001 y 1.000 bloques por combinación. Cronómetro monotónico, ejecución sin espera de audio. La tabla muestra mediana de los tres p50 en ms y suma de tardíos. No se promedian percentiles.

| Instrumentos | Voces | Wasmi p50 | WAMR p50 | Wasmi tardíos | WAMR tardíos |
|---:|---:|---:|---:|---:|---:|
| 1 | 16 | 3,418 | 0,196 | 536/3001 | 6/3001 |
| 2 | 32 | 6,851 | 0,422 | 2983/3001 | 0/3001 |
| 4 | 64 | 14,167 | 0,905 | 3001/3001 | 9/3001 |
| 8 | 128 | 28,611 | 1,816 | 3001/3001 | 58/3001 |

[Serie A](evidence/v3/linux-1000.log) · [Serie B](evidence/v3/linux-1001.log) · [Repetición](evidence/v3/recheck.log) · [CSV con extremos](evidence/v3/results.csv) · [Cálculo](engine/summary.py)

La razón de medianas Wasmi/WAMR varió entre 15,7 y 17,4 aproximadamente. El p99 de WAMR con ocho pistas osciló entre 4,228 y 8,693 ms. Hubo un pico de 74,553 ms con cuatro pistas. La variabilidad y el orden fijo de las pruebas limitan la inferencia. Cero tardíos en dos pistas no garantiza ese resultado en otra ejecución.

En la [prueba independiente de 46.060 bloques](evidence/v3/linux-46060.log) con WAMR y una pista hubo 7 tardíos (0,0152 %), p99 de 1.004,36 µs y máximo de 94.086,49 µs. El banco computa 245,65 segundos de PCM sin reproducirlo en tiempo real. No mide cortes del dispositivo. El pico supera ampliamente el margen de la cola. Esta observación no cuantifica una reducción de los cuatro cortes del teléfono.

## Integridad y pruebas funcionales

- [Entrada y compilador](evidence/v3/aot.log). El SHA-256 del WebAssembly original es `5fb02aebb600edcc319d58e76e01e8c1115271831ea8e149a2e5ef081060be05`. Se descomprime el objeto exacto y se compila sin editarlo. Dos generaciones produjeron las mismas huellas. El JSON y los AOT quedan fuera del repositorio y de la APK.
- En x86-64, las tres comparaciones de 262.144 muestras de salida por serie tuvieron diferencia máxima cero. Se incluyeron cambios de corte, delay y reverb y liberación de las notas. La prueba de aislamiento activó cada pista individualmente y verificó silencio en las aún inactivas. No se evaluó robo de voz por encima de 16 notas por instancia.
- [Linux ARM64 bajo QEMU 10.0.13](evidence/v3/arm64.log). Se cargó el mismo AOT ARM64 de entrega. Promedio de ocho instancias WAMR frente a una Wasmi con idénticos eventos, filtro y liberación, 32.768 muestras, diferencia RMS relativa 6,32 × 10⁻⁸. Acredita ejecución de código ARM64 en Linux emulado. No acredita la plataforma Android, el controlador MIDI externo ni la latencia.
- [Colas](evidence/v3/fifo.log). Prueba concurrente de 500.000 eventos, tamaños de callback variables, rechazo al llenarse y 49 tramas faltantes completadas con silencio. [Regresión](evidence/v3/regression.log) de siete pruebas aprobadas. [Control negativo](evidence/v3/check-native.log) con rechazo intencionado del archivo de arquitectura incorrecta antes de la carga.
- [APK](evidence/v3/build.log). org.fm1.flowlab, versión 3, API 26 mínima y objetivo 35. ELF AArch64 alineado a 16 KiB, firmas v2/v3 y mismo certificado de ensayo que 0.2.0. [Inspección de contenido](evidence/v3/apk-check.log) con seis funciones JNI, ambas huellas en DEX, sin audio precalculado ni permisos de red. APK de 2.294.334 bytes, SHA-256 `050ed1aa5259be6b74dd66b70b78dce3148641dd4c4499b71ede19323f9495a0`.

## Cambios de arquitectura

Se elimina el paso de 512 floats por JNI en cada bloque. Un hilo con prioridad de audio ejecuta una llamada nativa por sesión. La interfaz envía eventos y consulta contadores cada 500 ms. El productor mezcla en serie pistas simultáneas, comparte el módulo AOT, mantiene estado y memoria propios por pista y reutiliza un bloque auxiliar. El modo Wasmi conserva la instancia aislada y el presupuesto de instrucciones por pista. La mezcla divide por el número de pistas, atenúa a 0,32 y limita la salida. El procesador del instrumento no cambia.

El callback de Oboe solo consume PCM o rellena silencios. Cola preasignada para cuatro bloques con un productor y un consumidor, arranque tras tres bloques y petición de dos ráfagas al dispositivo. La reserva de la app equivale a unos 16–21,33 ms al arrancar o llenarse, más el búfer del dispositivo. Es un intercambio entre tolerancia al jitter y latencia. El cálculo no espera al callback dentro de cada medición. La cola de eventos tiene 512 entradas y consume como máximo 64 por bloque. Un fallo detiene la sesión. No se habilita descarga dinámica de código por red.

WAMR mantiene comprobaciones de memoria y pila en software, sin WASI, JIT ni intérprete WAMR. Un AOT contiene código nativo y no ofrece el contador de instrucciones de Wasmi. Solo se admite el derivado exacto por huella. No se garantiza que el sistema Android permita cargarlo en todas las configuraciones. Si falla, la aplicación muestra el error y Wasmi sigue siendo seleccionable.

## Dependencias y licencias

Revisiones verificadas el 31 de diciembre UTC mediante checkout, archivos de licencia y [registro de entorno](evidence/v3/environment.log). [Avisos incluidos](android/NOTICE.txt).

| Fuente | Revisión y uso |
|---|---|
| [daw-ai · Nazarii Hrubiian](https://github.com/hrubiian/daw-ai/tree/9647df223e68c28e437a166764b79d8e4ff05752/crates/daw-core/src/audio) | daw-core 0.2.6, MIT elegida. Lector adaptado y flow/dsp.rs idéntico en la ruta Wasmi. |
| [Wasmi](https://github.com/wasmi-labs/wasmi/tree/852223aee0503646a45a89866de6f348e02d15a4) | 0.47.2, MIT/Apache-2.0, fijado por Cargo.lock. |
| [WAMR · Bytecode Alliance](https://github.com/bytecodealliance/wasm-micro-runtime/tree/b124f70345d712bead5c0c2393acb2dc583511de) | 2.4.1, Apache-2.0 con excepción LLVM. Compilador y biblioteca de ejecución AOT. |
| [Oboe · Google](https://github.com/google/oboe/tree/b15f5e39c01a7ada306d959e5129620b145fb8b4) | 1.9.3 Apache-2.0. Salida de audio Android por AAudio o OpenSL ES según compatibilidad. |
| [MoonVST · kogum4](https://github.com/kogum4/moonvst/tree/da41c2369b98409ee22243977095feb15424caed) | package.json 0.1.0, licencia dividida. Se contrastó el paso WebAssembly → AOT. Su [plugin](https://github.com/kogum4/moonvst/blob/da41c2369b98409ee22243977095feb15424caed/plugin/LICENSE) JUCE usa AGPLv3 y una ABI distinta. Sin código MoonVST, JUCE ni flow-fmx-host incorporado. |

## Protocolo FM1

[FM1 DOCUMENTATION](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/17da98a781b9f57246976edb2a40577aa56ce31e/FM1-DOCUMENTATION-STANDARD.md), [ARCHIVE v1.4](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/17da98a781b9f57246976edb2a40577aa56ce31e/FM1-CENTRAL-ARCHIVE.md) y [DIR-SYNC](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/264). Continuidad del laboratorio sin alta en el inventario central. A fecha del informe, copia principal BLOCKED_ACCESS por ausencia de interfaz de Biblioteca con escritura y relectura. Réplica privada de APK y AOT ARM64 verificada por metadatos y huellas de contenido del proveedor. La recuperación binaria privada devolvió HTTP 403. No se equipara la huella del proveedor con SHA-256 de una descarga privada. La verificación del ZIP de entrega y el resultado de custodia se registran en DIR-SYNC tras empaquetar. Sin ACK supuesto.

[Prueba física propuesta](README.md) · [Incidencias](KNOWN_ISSUES.md) · [Seguimiento](ROADMAP.md)
