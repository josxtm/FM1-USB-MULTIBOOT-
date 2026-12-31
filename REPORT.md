# FM1-FLOW-LAB-001 · Informe 0.2.0

**Resultado de laboratorio favorable para iniciar pruebas físicas. Rendimiento en tiempo real pendiente.** El instrumento proporcionado se ejecutó en Linux x86-64. La APK de prueba se compiló para Android ARM64. No se instaló en un dispositivo ni se probó en emulador.

## Trazabilidad

Ejecución 002 del 31 de diciembre de 2026 UTC según el entorno. Rama lab/fm1-flow-lab-001. [Fuente compilada](https://github.com/josxtm/FM1-USB-MULTIBOOT-/commit/608c6a5222ac8f1b6dabfd43f83370e605cb961d) sobre [9a439b7](https://github.com/josxtm/FM1-USB-MULTIBOOT-/commit/9a439b740261d4e6005581006fe5b6fa7d8568b9). El aviso de licencias de la APK conserva una línea vacía final eliminada al normalizar los fuentes. Código ejecutable sin cambios. Las mediciones y la compilación son del productor del laboratorio. Sin merge, PR, CI, modificaciones de SEQTIK, hardware ni servicios de pago.

| Objeto | Bytes | SHA-256 |
|---|---:|---|
| Original privado | 629783 | `b3be5876d7417a52ddba7a2691b94f1a7a0922fde2f205e704c1c975433671bb` |
| DSP descomprimido intacto | 27737 | `5fb02aebb600edcc319d58e76e01e8c1115271831ea8e149a2e5ef081060be05` |
| APK ARM64 0.2.0 | 1827390 | `4a9ce6592520a4c543a800e4c382aaa93cebc23a4d1b99caffd1549e3b6d7009` |

La huella identifica los bytes recibidos. No se autenticó la firma del proveedor del JSON. El host usa Wasmi 0.47.2 y conserva src/dsp.rs idéntico al de daw-ai 9647df2, MIT. Los detalles de ABI, límites y alternativas están en el [historial](HISTORY-0.1.0.md). WAMR y wasm3 no forman parte del binario. Sin código de flow-fmx-host AGPL. [Avisos de distribución](android/NOTICE.txt) y [entorno](evidence/v2/environment.log).

## Instrumento y MIDI

[Mediciones](evidence/v2/measure.log) · [Validador](measure.py) · [Regresión 7/7](evidence/v2/regression.log)

- **ABI 1**. Se validaron metadata, HTML como UTF-8 sin ejecución, proceso estéreo a 48000 Hz, exportaciones tipadas y recuento coincidente de 30 controles. El huésped opera sin WASI. El host limita memoria e instrucciones y sustituye los valores no finitos por cero. Las pruebas sobre PCM observan la salida saneada. La regresión incluye rechazo de módulos sintéticos y agotamiento del presupuesto de instrucciones.
- **16/16 voces**. Una instancia, notas MIDI simultáneas 60–75, velocidad 90. Se aisló el oscilador senoidal con controles del propio instrumento, efectos y ruido a cero. Amplitudes medidas mediante proyección compleja con ventana Hann de 400 ms tras 150 ms de asentamiento. Cada frecuencia debía superar 0,0001 inicialmente, caer por debajo del 10 % al liberarla y volver por encima del 50 % al reactivarla. Las otras 15 debían superar el 50 %. Peor residuo 3,965 %, mínimo observado en las otras voces 94,89 %. Tras soltar todas, RMS seco cero. Se demuestra independencia en este intervalo. No se determina el límite máximo ni la política de robo.
- **MIDI**. Note On, Note Off y Note On con velocidad cero. La respuesta RMS aumentó de 0,000286 a 0,036012 en cinco niveles de 1 a 127. Se rechazaron teclas y velocidades fuera de rango. Se probaron mensajes fragmentados, estado de ejecución MIDI, reloj intercalado, CC y omisión de SysEx en JVM. El cable y el puerto Android requieren prueba física.
- **Automatización 30/30**. Para cada control se repitió una secuencia idéntica en una instancia nueva cambiando solo ese control. Dos barridos de 72 bloques de 256 tramas recorrieron valor inicial, mínimo y máximo, con redondeo en parámetros discretos. La repetición de referencia produjo diferencia RMS cero. Las 30 diferencias superaron 0,000001. Esta medida demuestra cambio de salida, sin afirmar audibilidad subjetiva ni precisión dentro de un bloque.
- **Efectos**. Tras un pulso de 30 ms, el canal seco dio RMS cero en las cuatro ventanas. En la ventana de 220–280 ms, delay de 120 ms sin realimentación dio cero, delay de 240 ms dio 0,009675 y delay de 120 ms con realimentación del 65 % dio 0,002628. A 700–760 ms la reverb pasó de 0,0000158 a 0,004766 al cambiar el tamaño de 20 a 90. El delay a 240 ms también mostró energía temprana. No se certifica una temporización exacta de cada eco.
- **Estabilidad**. 60 segundos de PCM, 120 ciclos de 16 notas, 1920 activaciones y 1920 liberaciones, más cinco segundos de cola. Sin trampas. Pico 0,56977 y ninguna muestra sobre ±1 en esta carga. Tiempo de cálculo 39,67 s. Cola residual RMS 1,15 × 10⁻⁹. No acredita una sesión prolongada ni consumo térmico.
- **Offline**. [Traza del validador real](evidence/v2/offline.log) con cero llamadas de red en Linux. [Inspección de la APK](evidence/v2/android.log) sin permisos solicitados, sin INTERNET. La prueba en modo avión sigue pendiente.

## Rendimiento observado

Linux x86-64, compilación release, dos pasadas de 1000 bloques por carga tras 32 de calentamiento. En tabla se recoge la segunda pasada de cada ruta. Duración en ms. El presupuesto de 128 tramas es 2,667 ms y el de 256 es 5,333 ms.

| Notas | Rust 128 p50 / p99 | Tardíos | JVM + JNI 256 p50 / p99 | Tardíos |
|---:|---:|---:|---:|---:|
| 1 | 0,461 / 1,372 | 0 | 0,985 / 3,294 | 3 |
| 4 | 0,699 / 1,667 | 2 | 1,500 / 3,793 | 6 |
| 8 | 1,004 / 2,108 | 1 | 2,080 / 5,785 | 14 |
| 16 | 1,576 / 3,364 | 21 | 3,182 / 6,956 | 33 |

[Primera toma de referencia](evidence/v2/initial.log) · [Rust A](evidence/v2/bench.log) · [Rust B](evidence/v2/repeat.log) · [JNI A](evidence/v2/jni.log) · [JNI B](evidence/v2/jni-repeat.log)

La toma inicial de la revisión anterior dio 205 bloques tardíos con 16 notas. En las dos pasadas posteriores se observaron 37 y 21 en Rust, 177 y 33 en JNI. La variación impide garantizar el presupuesto. El ensayo JVM atraviesa el mismo adaptador C recompilado en Linux. Excluye AudioTrack, interfaz y dispositivo físico. Un bloque tardío no equivale por sí solo a un corte audible.

## APK y custodia

Paquete org.fm1.flowlab, versión 0.2.0 (2), SDK 26–35 como mínimo y objetivo respectivamente. [Comprobación de contenido](evidence/v2/apk-check.log). Firma de ensayo v2 y v3, certificado SHA-256 `16aa59c34765550446f6b034d4097bf9bd1b80dda8dea505e6fd7411bc5d6e8c`. ELF AArch64, segmentos y entrada ZIP alineados a 16 KiB, cuatro símbolos JNI. El APK requiere el original local exacto y no contiene el maestro, su DSP ni WAV. [Instalación](README.md) y [compilación](android/BUILD.md).

Aplicado FM1 DOCUMENTATION STANDARD y [ARCHIVE v1.4](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/17da98a781b9f57246976edb2a40577aa56ce31e/FM1-CENTRAL-ARCHIVE.md). FM1 UNIVERSE 1.8.0 sin entrada propia para este laboratorio. Sin modificar el inventario central. Al emitir el informe, Biblioteca BLOCKED_ACCESS por ausencia de interfaz de escritura y relectura, réplica APK REPLICA_CONTENT_VERIFIED por tamaño y huella del proveedor. Descarga binaria privada HTTP 403. El cierre de custodia del paquete completo se documenta después del empaquetado en [DIR-SYNC #264](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/264), sin exponer enlaces privados. ACK y pruebas físicas pendientes.
