# SYNOPTIK Android · 0.1.0-dev

APK de desarrollo para MISSION 31D. Android 9 o posterior, Kotlin y Jetpack Compose, icono oficial convertido a vector Android. Revisión de integración de partida `6cd2c69320d11b3d811178d13891521a0ef3cec4`. Arquitectura común consultada en main `775e552231ed0f671506ba7d144c0c70d26069f7`.

## Ejecutar y probar

1. Desde `synoptik/`, con JDK 21 y Android SDK Platform 35 y Build Tools 35.0.0 instalados, ejecuta `./gradlew :app:testDebugUnitTest :app:lintDebug :app:assembleDebug`.
2. Instala `app/build/outputs/apk/debug/app-debug.apk` en la tablet o emulador con `adb install -r app/build/outputs/apk/debug/app-debug.apk`. El paquete `io.github.josxtm.synoptik.dev` lleva firma de depuración. Puede abrirse desde el instalador Android si el archivo se transfirió por una vía privada autorizada.
3. Abre SYNOPTIK. La demo incluida muestra dos geometrías sintéticas sin audio. Usa **Reproducir** o la barra de posición. **Abrir vídeo** selecciona un archivo mediante el selector del sistema. Para operar sin red, usa un archivo disponible en la tablet.
4. Selecciona A o B y arrastra cada esquina en orden superior izquierda, superior derecha, inferior derecha, inferior izquierda. También puedes elegir una esquina y usar los botones de flecha. Elige el aspecto del panel y usa **Guardar recortes**. Se recuerda la demo y la última configuración guardada para un vídeo local, asociada al URI. El ajuste es manual y fijo respecto al encuadre del vídeo.
5. Pulsa **Bloquear Studio** para ocultar edición y mantener la pantalla encendida. **Salir** requiere confirmación. La demo y el vídeo local permanecen rotulados REPLAY. Con el emulador o dispositivo iniciado, `./gradlew :app:connectedDebugAndroidTest` comprueba decodificación, geometría y persistencia.

El reproductor de trabajo muestrea hasta cinco fotogramas por segundo con el decodificador del sistema. Usa un bitmap orientado común para ambos paneles, conserva resolución de entrada hasta el límite de 4096 px y 9 MP, y aplica la rectificación del área elegida mediante homografía `Matrix.setPolyToPoly` y Canvas. Cada región se valida y produce su propio bitmap. Un recorte inválido deja vacío ese panel. La demo reproducible se genera con `python3 tools/make-demo.py`, Pillow y ffmpeg. La app carece de permisos de red, audio y MIDI y conserva permisos de lectura únicamente para el último documento elegido.

## CJ-USB-01 · Captura experimental y relevo a CODEXJAV

Base de ensayo [#218](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/218) `fc751fde`. La captura utiliza el editor de [#215](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/215) y no requiere plantilla ni detector. El motor de #214 sigue intacto. La validación anterior de #218 no incluye esta captura.

Para banco USB ejecuta `./gradlew :app:assembleManual :app:testManualUnitTest :app:lintManual`. Instala `app/build/outputs/apk/manual/app-manual.apk` con `adb install -r`. Esta variante usa firma debug y paquete independiente `io.github.josxtm.synoptik.manual` para coexistir con la dev sin sustituir sus datos. Omite las fuentes y dependencias exclusivas de debug. En el ensayo local de debug, los segmentos ELF ARM64 de `libopencv_java4.so` y `libc++_shared.so` mostraron alineación 0x1000. Esta es la razón para separar el banco manual. La CI existente sigue comprobando debug con óptica.

1. Conecta la FineCam al puerto host. Pulsa **USB**, selecciona el dispositivo y concede cámara y acceso USB. Revisa los modos anunciados y pulsa **Iniciar captura USB**. Ante denegación, desbloquea el Studio si procede y vuelve a entrar en **USB**. **Demo** permite salir de captura.
2. Espera **USB · LIVE** y mueve una referencia visible. Anota el modo solicitado y los fps de callbacks completos que informa la app. Mide aparte la cadencia en pantalla, latencia, memoria y temperatura. La API nativa calcula el tamaño del búfer a partir de la petición, por lo que su longitud no certifica el modo físico negociado.
3. Ajusta A y B como en el paso 4 anterior. Guarda y bloquea. Mueve u oculta un solo instrumento y comprueba la independencia de los recortes. Son regiones manuales fijas. LIVE indica recepción reciente de vídeo, sin certificar visibilidad del LCD ni identidad óptica.
4. Desconecta durante la captura y comprueba que desaparecen ambas imágenes y LIVE. Reconecta una sola cámara del mismo VID/PID y acepta el permiso si Android lo pide. Comprueba imagen nueva, fondo/retorno y reinicio. Los recortes se guardan por VID/PID, sin serie. Revisa el encuadre si cambias de unidad o de modo. Dos unidades idénticas simultáneas requieren retirar una.

### Decisiones y límites

- `UsbCapture.kt` usa USBMonitor, UVCCamera y RendererHolder de UVCAndroid 1.0.13. Se eliminan del manifiesto permisos transitivos de audio, almacenamiento y servicio en primer plano. No se graba. USB host sigue opcional para REPLAY.
- `UsbPolicy.kt` ordena MJPEG anunciado hasta 30 fps. Primero 1920 × 1080, después modos inferiores y al final los superiores hasta 3840 × 2160. La negociación prueba el siguiente si la biblioteca rechaza el ajuste. Si acepta pero no entrega imágenes durante 4 s se detiene y pide reselección. No hay escalado automático a 4K desde un flujo válido.
- Cada sesión tiene una única posición pendiente. Se copia RGBX antes de devolver el búfer JNI, descartando entradas mientras esté ocupada. Se rectifican ambos paneles fuera del hilo UI sobre el mismo bitmap. Se verifica la edad antes y después. Un temporizador cada 25 ms retira la imagen a partir de 450 ms desde el callback según reloj monotónico. La latencia real requiere banco. Una copia completa ocupa 7,91 MiB a 1080p o 31,64 MiB a 4K, además de gráficos y memoria nativa.
- Banco pendiente según [aceptación](ACCEPTANCE.md), especialmente A01, A06, A07 y A08. Verificar ABI, compatibilidad de páginas y licencias antes de distribuir. Mantener APK y firma bajo custodia privada. Si cambia el certificado debug, no desinstalar sobre datos que deban conservarse.

## Comparación UVC F01

Artefactos resueltos y APIs compiladas en un probe Java contra Android SDK 35 el 12/12/2026. Se inspeccionaron los ELF de arm64-v8a con `readelf -lW`. La tabla describe evidencia de paquetes, previa a cualquier negociación física.

| Candidato | Paquete y API verificados | Evaluación |
|---|---|---|
| [UVCAndroid 1.0.13](https://github.com/shiyinghan/UVCAndroid) | `com.herohan:UVCAndroid:1.0.13` en Maven Central. `ICameraHelper` expone formatos, tamaños y `getPreviewSize`, con callback `ByteBuffer`. AAR con cuatro ABI y segmentos arm64 alineados a 16 KiB. | Primera prueba física. Registrar tipo de formato, modo reportado y dimensiones/fps observados. Verificar propiedad del buffer y permisos con target SDK 35, incluida desconexión durante el callback. |
| [AUSBC 3.6.0](https://github.com/ernestp/AndroidUSBCamera/releases/tag/3.6.0) | `com.github.ernestp.AndroidUSBCamera:libausbc:3.6.0` en JitPack más `libnative` y `libuvc`. `ICamera` expone tamaños y callback `byte[]` con dimensiones y formato. Los dos AAR nativos ofrecen cuatro ABI y segmentos arm64 alineados a 16 KiB. | Alternativa si fallan los modos, el ciclo de vida o el rendimiento del primer candidato. Validar formato y fps observados, coste de copia y exigencias del stack de Kotlin 2.2.10. Probar sin activar rutas de audio, codificación ni grabación. |

Ambos proyectos declaran Apache-2.0. La revisión de avisos y licencias transitivas, incluidas bibliotecas nativas, sigue abierta. Esta APK incluye diagnóstico de dispositivos de vídeo USB, permiso solicitado explícitamente y lectura de configuraciones USB con `GET_DESCRIPTOR`. Presenta modos MJPEG y sin compresión anunciados, incluidos intervalos discretos o continuos. El diagnóstico no negocia streaming, no reclama interfaces ni escribe controles en el dispositivo.

| Artefacto inspeccionado | SHA-256 |
|---|---|
| UVCAndroid 1.0.13 | `4f1295a6c6b5e8590fb7dde3c60f30a94166db45c2d07efa63c85d5da8bfff17` |
| AUSBC libausbc 3.6.0 | `20bad212402af0e37fb20595048eef24fa01d72521e88f5c2c19fb07974493d5` |
| AUSBC libnative 3.6.0 | `fc81f2951e75f7bdd2949fdf06a2fd61a982f5c40f42325b0d5d6763f26f0985` |
| AUSBC libuvc 3.6.0 | `3f58746bb50a06865f57b260535bea0bad247376c6473cf98d6bb20c9dc75224` |

Para la prueba física en la tablet, registrar API/ABI, VS/formatos, permiso, desconexión, reconexión y 3840 × 2160 MJPEG si está presente. Confirmar resolución y fps tras abrir y medir frames recibidos. Comparar un modo inferior y seguir los criterios de legibilidad y estabilidad de [aceptación](ACCEPTANCE.md).

## Handoffs y entregas

- [#208](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/208) fija guion y arquitectura. [#209](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/209) aporta la metodología de replay offline. Sus 31/39 aceptados por filtro no son una medida de precisión.
- La geometría sigue el orden normalizado TL/TR/BR/BL de [#210](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/210) y los criterios manuales de [#212](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/212). Esta ruta usa el renderizador Android. El motor [CODEXJOS #214](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/214) espera el contrato de sesiones y propiedad de buffers acordado y una plantilla de referencia autorizada y calibrada.
- La evaluación de paquetes amplía [#211](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/211). El handoff [DOTJAV #213](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/213) aporta la paleta, controles de esquina accesibles, marca REPLAY y salida protegida del bloqueo. El escritorio libre, el escáner asistido y los estados de cámara quedan para su integración con el motor y la fuente física.
- CI verifica compilación, lint, pruebas JVM, firma de depuración e instrumentación en emulador. Los APK se generan localmente para custodia privada. El [estándar documental](../../FM1-DOCUMENTATION-STANDARD.md) y el [archivo central v1.4](../../FM1-CENTRAL-ARCHIVE.md) rigen evidencia, tamaño, SHA-256, verificación de copias y aprobación. Una compilación dev no cierra A01, A07, A09 ni A11.

El [guion](../ROADMAP.md) fija la candidata para el 24/12/2026 y la puesta en servicio física para el 30/12/2026.
