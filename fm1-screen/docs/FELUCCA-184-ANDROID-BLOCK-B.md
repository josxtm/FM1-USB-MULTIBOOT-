# FM1 SCREEN · Bloque B · Felucca 1.8.4 offline

**Estado: candidato aislado de laboratorio; integración en producto bloqueada.** Base [BRIDGE-02 / PR #202](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/202), revisión funcional `940a0b1be79fc60092acbfa92bd5bf75adaab773`, checkpoint `3f0a89da170e522e24aa9e335cd001cbef9a609b`. [AUDIT-03](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/202#issuecomment-7640861807) certificó el laboratorio, no una fuente física de datos. No hay activación ni control en la GUI. Sin firmware, reinicio físico, salida de audio, ni TX. No se toca el transporte SCREEN.

## Decisión de runtime

- **Android System WebView (Chromium/V8), seleccionado para este piloto.** Disponible vía el SDK (SCREEN minSdk 29); no agrega AAR, NDK, ABI ni biblioteca nativa. Se usa una instancia separada, sin añadirla a la vista. Carga una página en memoria con código del APK; no hay servicio, servidor ni descargas en ejecución. La disponibilidad de WebAssembly depende del proveedor instalado; se comprueba ejecutando la ruta y verificando el resultado. Una excepción, resultado distinto o timeout devuelve indisponible, nunca una imagen anterior. [WebView](https://developer.android.com/reference/android/webkit/WebView) y [WebSettings](https://developer.android.com/reference/android/webkit/WebSettings).
- **[Jetpack JavaScriptEngine](https://developer.android.com/develop/ui/views/layout/webapps/jsengine)** es una alternativa sin vista, con aislamiento y transporte de bytes por nombre. No se incorpora en esta fase: dependencia adicional, disponibilidad de sandbox y negociación del soporte WASM con el proveedor. Sin comparación de prestaciones nativa.
- **[wasm3](https://github.com/wasm3/wasm3)** admite Android como intérprete, pero implica JNI, empaquetado por ABI y una nueva validación de instrucciones y rendimiento. No se compiló ni se declara compatible con los dos módulos. No se hace fallback automático.

## Dos rutas locales; ninguna es el LCD

1. **ORIGINAL**: WASM web original, sin alterar los bytes. Repite el arranque virtual fijado por AUDIT-01: 1.024 avances de 128 muestras del reloj interno, sin conectar los buffers de audio. NOR virtual en memoria.
2. **BRIDGE_REPLAY**: WASM de BRIDGE-02 y núcleo de render compartido con el host BRIDGE-02 (misma lectura de las 141 celdas, perfil y verificación de redibujo/NOR). La entrada Android es **solo una receta sintética congelada** de BPM 155, generada localmente por el reductor Node original, con su fuente Ed25519 de prueba y su guarda ante DUMP anterior. El SHA-256 de la receta va fijado en el adaptador. La firma de laboratorio no se transporta como prueba en vivo y Android no porta ni invoca el reductor FL/Ed25519. No acepta DUMP, parámetros externos, MIDI, selección del instrumento ni entradas del usuario. La validación criptográfica y de frescura sigue en el host de laboratorio, no en Android.

Tamaño fijo: RGB565, 240 × 240, 115.200 bytes, byte alto primero. Conversión a ARGB8888 opaco por extensión de bits en cada canal; no limita ni amplía la paleta. `Frame.provenance=virtual-offline`, `liveSynchronized=false`. Si otro módulo conecta más adelante una vista, mostrar **Felucca virtual (offline)**; nunca “LCD” ni “sincronizado”. No se infieren pantalla, cursor, botones, LEDs ni modelo físico.

## Ciclo de vida y recursos

La API solo admite una solicitud por sesión, en el hilo principal. La lectura limitada, el hash y la conversión trabajan fuera del hilo de UI; las llamadas WebView quedan en el hilo principal. El contexto es de aplicación y la WebView no se añade a la jerarquía. Abrir únicamente bajo demanda, no concurrentemente por consumidor; `close()` en salida de esa pantalla o cancelación. Plazo total 15 s, destrucción de WebView en éxito, error, cancelación o pérdida de renderer. Los callbacks tardíos se descartan; para otro render hay que crear una nueva sesión. No hay bucle de vídeo ni reinicio del instrumento.

Página local con CSP (red bloqueada), sin JavaScript bridge nativo, acceso a archivos/contenido desactivado, todas las cargas de red bloqueadas en la WebView y navegación externa vetada. El manifiesto general de SCREEN no cambia. Hash/tamaño de activos y de la imagen verificados desde Java; ABI sin imports para ambas variantes y exports cerrados para BRIDGE. No se adjuntan binarios upstream. Es un laboratorio de entradas cerradas: no extrapolar la seguridad a código o datos externos.

Memoria lineal inicial medida en Chromium: 33.554.432 B por instancia WASM, no memoria total ni RSS. Se carga un módulo por sesión; transferencia Base64 en trozos ≤32 KiB de texto y una imagen de 115.200 B, el bitmap ocupa nominalmente 230.400 B de píxeles. No se midió memoria PSS/CPU de Android; no tomar el coste de Chromium Linux como estimación de tablet.

## Procedencia, hashes y licencias

- Felucca: tag `v1.8.4`, `a099e112dafc1654127ad5c9e560257dd0d31159`, Emscripten 3.1.74, `SOURCE_DATE_EPOCH=1797032448`. [Licencias de Felucca](https://github.com/hugelton/Felucca/blob/a099e112dafc1654127ad5c9e560257dd0d31159/LICENSING.md): GPL-3.0-only para Felucca; motores MIT, BSP MPL-2.0 y avisos específicos de componentes. La fase publica código y receta, no los WASM ni APK con esos binarios. Para redistribuir un APK con motores, revisar avisos y obligaciones del código fuente correspondiente.
- Original, 806.310 B: `d4a73d499656b319d1cd88fd9b0fe2f5adc719cce3da59a6ad22e26f5d8b4f3b`. Frame: `be958ccdd96fa929898101e6677192c0f6732683456668be04d62c7009378642`.
- Variante, 801.521 B: `3a84a55ddde663ef56f1c26567a166d55a891a70f9eab6a0461941788ad3ff26`. Frame: `05c817275cb37744f9e5b03bbb9ed0a98d2c61f7d249b3a8a1141ddfeee5a7b0`.
- Receta, 590 B: `1336175f6d5fe97d0984d80f5c7c3f8ab02f9723c5ae53f540e46c152bfa04b8`. Sin firma, clave privada, contenido externo ni ajustes del usuario en el paquete Android.

## Reproducción

Desde `fm1-screen`, preparar **una sola vez** los dos binarios por la [receta de BRIDGE-01/02](FELUCCA-BRIDGE-01.md), desde revisiones fijadas, y mantener `FELUCCA` apuntando a ese árbol. Si ya están verificados no recompilar. Java 17 y SDK 35 para Gradle, Node 22 o 24 para laboratorio y Python con Playwright para la prueba opcional de Chromium. El árbol de staging solo se incorpora a la variante debug local. No subirlo ni distribuir el APK de esta prueba.

```sh
export FELUCCA=/ruta/absoluta/al/arbol/Felucca
export FELUCCA_ANDROID_ASSETS="$PWD/app/src/debug/assets/felucca-lab"
node tools/felucca-stage-android.mjs "$FELUCCA" "$FELUCCA_ANDROID_ASSETS"
node --test --experimental-test-isolation=none --test-reporter=tap tools/felucca-*.test.mjs
python tools/felucca-browser-offline-test.py "$FELUCCA_ANDROID_ASSETS" /ruta/a/chrome-headless-shell
./gradlew --no-daemon :core:test :app:testDebugUnitTest :app:assembleDebug :app:assembleDebugAndroidTest
adb install -r app/build/outputs/apk/debug/app-debug.apk
adb install -r app/build/outputs/apk/androidTest/debug/app-debug-androidTest.apk
adb shell am instrument -w -e feluccaOffline true \
  com.josxtm.fm1screen.test/com.josxtm.fm1screen.CompatibilityInstrumentation
```

Usar **solo un emulador Android de laboratorio desechable**, red apagada, sin USB, MIDI ni audio conectado; no instalar sobre la tablet/producto. Éxito explícito: `FM1_FELUCCA_OFFLINE_PASS`; la opción `feluccaOffline` no sustituye la prueba de compatibilidad habitual y no es una opción de la aplicación. Registrar API, ABI, `adb shell dumpsys webviewupdate`, latencia de sesión, PSS del proceso app y renderer medidos por separado y memoria tras 20 ciclos alternos; conservar cualquier fallo. Probar primero API 29 y 35 y rotación/cancelación en exploración posterior solo si se autoriza activación GUI.

## Evidencias de esta ejecución

| Prueba | Dictamen | Resultado |
|---|---|---|
| Host Node 24.24.0, ambos WASM | PASS | 30/30, cero omisiones, incluidos 28 heredados, 282 rechazos v14 y dos replays nuevos. TAP SHA-256 `961d39a9bc7e72be340f90b5072c293a0b6581df4bea7914905433cac6247cdf`. |
| Compilación directa Java fuente/target 17 contra SDK 35 y JVM JUnit 4.13.2 | PASS acotado | Adaptador y sonda compilados; 2/2 pruebas de RGB565 (color, posición, geometría). No sustituye Gradle, Lint ni instrumentación Android. |
| Chromium Linux 151.0.7922.34, offline, contexto frío por página | PASS de paridad | 5+5, hashes exactos; 105/126 draws; cero peticiones de red de las páginas y cero errores JS. Inicio de navegación → imagen: medianas 204,74/211,69 ms, máximos 267,65/269,13; render y retorno medianas 132,18/148,63. [JSON reproducible](felucca-block-b-chromium.json). |
| Android WebView con assets, ciclo de vida y huella | BLOCKED en este laboratorio | No había dispositivo/emulador Android disponible. Sonda incluida; no afirmar paridad/recursos de Android ni aprobación física. |

Rollback: no usar el adaptador, retirar los activos debug y revertir el único commit de este bloque; ninguna migración, persistencia, configuración ni cambio de firmware. BRIDGE-02 sigue bloqueado para sincronización física.
