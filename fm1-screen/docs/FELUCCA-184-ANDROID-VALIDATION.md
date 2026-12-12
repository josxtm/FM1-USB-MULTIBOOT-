# FM1 SCREEN · Felucca 1.8.4 · Validación Android offline

**Autoridad:** entorno virtual de laboratorio, no LCD del instrumento. Base funcional: `6d6cb0f` (Bloque B y [receta de activos](FELUCCA-184-ANDROID-BLOCK-B.md)). Conserva código y permisos de SCREEN 032, GUI y traducciones intactas. El workflow se limita a PR de la rama del laboratorio. El intento [48925546456](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/48925546456) preparó ambos WASM exactos, pero Gradle no resolvió Kotlin 2.1.21; no arrancó Android. Ruta nueva: APK mínimo sin dependencias Gradle/Kotlin, compilado con Java 17 y build-tools 35.0.0. Usa las mismas clases de producción y la misma sonda, sin permisos, GUI ni servicios. No acredita la compilación ni la integración visual de SCREEN completo. No publica APK ni WASM: archiva solo registros, métricas y PNG de laboratorio.

## Criterios previos

- Android API 35 (Android 15), x86-64, con WebView del sistema; emuladores desechables sin periféricos, con Wi-Fi y datos apagados y sin ruta de audio.
- 20 sesiones Android de una sola imagen, diez por ruta; exigir 20 identidades RGB565 exactas, procedencia virtual, dimensiones 240 × 240, cero callbacks al cancelar y cerrar dos veces, y salida satisfactoria de instrumentación. Verificar los dos PNG de cada API volviendo a los bytes RGB565 de la referencia. Cualquier fallo se conserva; no actualizar proveedor ni cambiar hashes para conseguir PASS.
- Medir duración por sesión desde antes de entrar al hilo principal hasta la devolución y PSS del proceso de la app (KiB; antes, después de cada sesión y tras un segundo sin trabajo). Son muestras de puntos concretos, no picos ni PSS combinado. No son un benchmark de hardware. Los informes distinguen primera sesión y repeticiones.
- Prueba sin dispositivos MIDI ni driver de salida de audio del emulador. El adaptador solo recibe activos locales fijados; no invoca puertos, audio, firmware o controles físicos. No extrapolar a otras pantallas de la app.

El [intento 48925887888](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/48925887888) compiló el APK mínimo con cero permisos y arrancó ambos AVD. API 29 ejecutó la sonda en WebView 74.0.3729.185, pero no devolvió el primer frame verificado. API 35 no llegó a la instrumentación: la clave global no indexada de datos móviles no confirmó el estado esperado. El protocolo pasa a verificar ruta activa del sistema, conservando modo avión y Wi-Fi apagada; no rebaja la condición offline. También registra una categoría JS acotada al fallar, sin exponer texto del motor, relajar la CSP ni aceptar una imagen no verificada.

## Integración futura de SCREEN (sin activarla)

El consumidor llama en el hilo principal a `FeluccaOfflinePreview.start(route, callback)` y toma `Frame.toBitmap()` al completar; limpia el bitmap anterior y cierra su sesión al desaparecer. El consumidor debe invalidar por generación propia al cambiar selección o abandonar una pantalla, sin almacenar una imagen como si fuera vigente; el adaptador no usa el búfer físico de SCREEN. Presentar siempre «Felucca virtual (offline)». No conectar a colas TX ni sondear la unidad. Rollback: retirar el consumidor y los activos debug; no hay migración ni datos persistentes de producto.

## Estados conocidos y abstención

ORIGINAL corresponde al arranque virtual fijado. BRIDGE_REPLAY demuestra aplicación de un estado sintético conocido (141 valores revisados por Node; BPM a 155), no el estado observado del instrumento. Un estado físico futuro requiere origen y frescura acreditados de INFO → TRACK → DUMP, identidad de captura independiente del receptor y prueba de invalidación. DUMP v1.8.4 carece de identificador de solicitud y pista; no se puede suplir esa carencia con timestamps o firmando al recibir. Ante aviso de edición, pérdida, desconexión o origen no acreditado, invalidar y abstenerse. Ni siquiera unos parámetros sincronizados demostrarían el LCD, el cursor o la navegación física. El Android actual no ingiere tramas físicas.

## Reproducción y custodia

Ejecutar el workflow de laboratorio desde la PR (instalación previa online de SDK y dependencias, ejecución del instrumento virtual sin red). Para el APK aislado, ejecutar `bash tests/build_felucca_android_lab.sh /ruta/nueva/felucca-lab.apk /ruta/a/activos`; pasar ese APK como tercer argumento del script siguiente. Para probar dentro de la compilación completa de SCREEN, preparar los activos y compilar según el Bloque B, luego ejecutar `bash tests/validate_felucca_android.sh 35 ruta-de-evidencia` con una imagen AOSP/Google APIs equivalente. Usar solo un AVD de pruebas, nunca una tablet de producción: verificamos huella de emulador y un único destino local antes de desactivar la red e instalar.

El CI conserva resultados, recibos de identidad y fotogramas de diagnóstico. Aplicar custodia MWAVE-FM1 solo a originales recuperados y comprobados mediante tamaño, CRC y SHA-256; no declarar respaldo doble sin releer ambos destinos. Código GPL-3.0-only; licencias upstream según el Bloque B.

**Estado:** protocolo y automatización. La ejecución se documenta por SHA y enlace al run; este documento no declara PASS anticipado.

## Decisión de alcance — 2026-12-12

Por instrucción del propietario, Android 10/API29 queda fuera de las pruebas requeridas de FELUCCA. Se conserva el fallo histórico de WebView de API29 en el run 48927358747; no se reclasifica como PASS. El mismo run sí superó el script completo API35, incluida la instrumentación y cotejo de fotogramas. El nuevo CI exige exclusivamente API35, con los mismos criterios de integridad, cancelación y aislamiento. No se modifica minSdk de SCREEN ni se afirma soporte de otras versiones. La integración con el instrumento real continúa pendiente.
