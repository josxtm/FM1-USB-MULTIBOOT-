# SYNOPTIK · Motor óptico FM-1

En desarrollo por CODEXJOS para F02 y la parte óptica de F03/F04.
[Vínculo de coordinación](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/207) ·
[Guion](../ROADMAP.md) · [Arquitectura](../docs/ARCHITECTURE.md) ·
[Aceptación](../docs/ACCEPTANCE.md) · [Responsabilidades](../AGENTS.md).

El motor Kotlin procesa imágenes orientadas sin espejo con la API Java de OpenCV.
La detección automática necesita una foto de referencia calibrada del frontal del FM-1.
La suite genera sus propios datos. No se distribuye una plantilla física ni se modifica la aplicación.

## Reproducción en Linux

Usar JDK 21, Kotlin/JVM 1.9.24 (`kotlinc` y `kotlin` en PATH), Git y sha256sum.
Desde la raíz, preparar una vez el contrato propuesto [#210](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/210)
y el paquete de escritorio para las pruebas. No se cambia de rama.

```sh
git fetch --depth=1 origin refs/pull/210/head
export OPENCV_JAR="$HOME/opencv-4.9.0-0.jar"
curl -fL https://repo.maven.apache.org/maven2/org/openpnp/opencv/4.9.0-0/opencv-4.9.0-0.jar -o "$OPENCV_JAR"
./synoptik/engine/test.sh
```

La última orden funciona sin red, webcam ni Gradle. Verifica SHA-256 de los dos
insumos y compila contra la fuente exacta de #210 en `5e3f1dadb977bf659f2d8e780415a78f0e4ef425`.
Si esa revisión ya no está en la punta, usar `CONTRACT_KT` con la ruta absoluta de la copia
verificada de OpticalContract.kt. Una discrepancia detiene la prueba.
El cargador `nu.pattern` de OpenPnP se usa solo en [la prueba JVM](test/EngineTest.kt).
CODEXJAV debe seleccionar una única biblioteca para Android tras revisar ABI,
licencias, permisos y compilación. No empaquetar el JAR de escritorio.
[RESEARCH-01](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/211) orienta el algoritmo.
Se invocan las API de OpenCV (Apache-2.0), sin copiar ejemplos ni binarios.

## Uso por integración

1. Crear un [OpticalEngine](src/OpticalEngine.kt) por sesión con OpenCV inicializado.
   Entregar una referencia de 8 bits con textura estática, un Quad del LCD activo
   y, si hay fondo, una máscara de carcasa CV_8UC1 del mismo tamaño con fondo a cero.
   Se excluye automáticamente el LCD ampliado un 30 %. Calibrar de nuevo al cambiar de foto.
   Para la referencia exacta de [QA-REPLAY-01](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/209)
   aplicar su comprobación de hash, ancho 540, máscara y esquinas documentadas.
2. En un único hilo de análisis, pasar a `process(frame, meta, scan = true)` el original
   gris, BGR o RGBA de 8 bits y dimensiones coincidentes. Las esquinas físicas
   TL/TR/BR/BL se dividen por ancho menos uno y alto menos uno, como en
   [LAB-01](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/212).
   Mostrar los candidatos del escaneo. El candidato identifica una carcasa probable.
   La visibilidad de la pantalla se comprueba por separado.
3. Pausar la entrega al motor durante la selección. Llamar a
   `confirm(mapOf("panel-A" to elegidoA, "panel-B" to elegidoB))` con candidatos
   distintos del último cuadro. La selección reemplaza el conjunto completo.
   El orden de detección no identifica los instrumentos. Si cambia la escena,
   repetir el escaneo. Un salto de 500 ms con varias unidades exige reconfirmar.
4. Continuar con `process(frame, meta).use { result -> ... }`. Para cada panel
   consultar `presentation(panel.observation, active, nowNs)` y `panel.pixelsAt(active, nowNs)`
   en cada repintado, incluso si cesa el vídeo. Usar el reloj monotónico del contrato.
   Ocultar al recibir null. DEGRADED indica muestreo menor de 240 px y requiere
   aviso aunque el origen sea actual. REPLAY y SYNTHETIC nunca son LIVE.
   Para `needsConfirmation` ofrecer selección de nuevo, con escaneo explícito.
5. El llamador posee los originales y puede liberarlos al volver de la llamada.
   El motor mantiene un gris anterior y recortes de 240 × 240 del cuadro actual.
   Cerrar Result al consumirlo. Los Mat prestados caducan también al confirmar,
   procesar otro cuadro válido o cerrar el motor. Para otro hilo, copiar solo la
   ROI necesaria y descartar resultados antiguos por sesión y secuencia.
   Mantener cola de entrada de un cuadro. Al desconectar invalidar la presentación,
   cerrar el motor y crear otra sesión al reconectar o cambiar el formato.

## Algoritmo y límites

- [Detector](src/Detector.kt) usa AKAZE por defecto, SIFT u ORB seleccionables.
  Escanea hasta anchos 720 y 1440 sin ampliar. KNN desde la escena a la referencia
  permite varias copias, con razón 0,75. RANSAC retira inliers y repite hasta seis
  modelos por nivel. Cada candidato necesita 12 anclajes distintos, apoyo ≥40 %
  frente a los votos residuales, dispersión, reproyección y geometría válidas.
  La supresión de duplicados usa IoU >0,35. El score ordena propuestas y no es una probabilidad.
- Entre escaneos comparte Lucas-Kanade piramidal de ida y vuelta entre paneles
  y vuelve a estimar la homografía desde anclajes de referencia. Reescanea al
  fallar el seguimiento, a petición y cada 250 ms según los tiempos de entrada.
  Una asociación única cercana permite recuperar un panel. Ante coincidencias
  ambiguas o pérdida conjunta exige confirmación. Un desplazamiento grande puede
  requerir selección manual. Dos copias idénticas intercambiadas entre cuadros
  sin discontinuidad observable carecen de identidad visual intrínseca.
- [Geometría](src/Geometry.kt) comprueba cuatro bordes y contraste en tres
  cuadrantes antes de rectificar el original. Puede ocultar pantallas válidas
  de bajo contraste o aceptar una obstrucción con textura. Hace falta validación
  física de encuadre, reflejos, compresión y enfoque. Sin OCR ni píxeles históricos.
- La suite no requiere UVC, audio, MIDI, red ni cambios del instrumento.
  El modo manual, la interfaz y la captura siguen en sus ramas respectivas.

## Registro de cambios y ejecución · 12/12/2026 UTC

CODEXJOS · rama `feat/synoptik-engine` · base `6cd2c69320d11b3d811178d13891521a0ef3cec4`.
Añadidos escáner, seguimiento, aislamiento de paneles, rectificación y
[escenas reproducibles](test/Fixtures.kt). En el primer ensayo falló
`Expected LK` al tomar los primeros 160 puntos. El muestreo distribuido a lo
largo de los anclajes permitió seguir ambos paneles sin reescaneo en ese paso.
Después se compartió el cálculo LK entre paneles y se invalidaron los recortes anteriores.

**PASS local** en `25831d9e7fff52ae9a74d5ab6f2ac2864f6b7adb` con
`./synoptik/engine/test.sh`, Debian 13, OpenJDK 21.0.13, compilador Kotlin
1.9.24 vía JVM, OpenCV 4.9.0, dos hilos OpenCV, semilla 31.
Los tres métodos procesaron por separado los mismos 100 cuadros de 912 × 408.
Hay 40 con un panel, 40 con dos y 20 negativos (10 fondos y 10 carcasas
de textura diferente). Se generan esquinas por proyección conocida, se cambia
el contenido, la escala, la perspectiva y el brillo. Se cuenta una coincidencia
por pantalla con IoU ≥0,8. La prueba exige al menos 95 % y cero sobrantes por método.

| Método | Aciertos | Sobrantes | IoU mínima | Escaneo p50 / p95 en ms |
| --- | ---: | ---: | ---: | ---: |
| AKAZE | 120/120 | 0 | 0,983 | 139 / 280 |
| ORB | 120/120 | 0 | 0,974 | 186 / 363 |
| SIFT | 120/120 | 0 | 0,990 | 314 / 624 |

Los tiempos miden `process` con escaneo forzado sin paneles asignados en esta CPU.
La caducidad de 500 ms puede descartar resultados lentos. No se midió latencia
óptica, rendimiento continuo, consumo ni Android. AKAZE es una elección provisional.

**PASS secuencias** con dos recortes de color distinto, comprobación del original,
LK, ocultación solo del LCD, pantalla negra, destello uniforme, media pantalla
tapada, pérdida completa de A durante 30 cuadros de 100 ms simulados con B
visible, recuperación al primer cuadro visible tras mover A 34 px y bloqueo
tras perder e intercambiar ambos. También se ensayan selección duplicada u
obsoleta, máscara vacía, geometría inválida, orden de secuencia, reloj,
sesión, descarte de buffers, desconexión de presentación y replay.

**Pendiente** A03–A05 con referencias físicas y anotaciones independientes.
El patrón generado de la carcasa es compartido con la referencia sintética.
Los resultados no se pueden comparar como precisión con los 31/39 de #209.
Vídeo privado, Android en dispositivo, cámara, A08 y A09 sin ejecutar.
El siguiente paso es contrastar esquinas, visibilidad e identidad sobre
material autorizado y medir cuándo conviene reescanear en la tablet.

Mantenimiento según el [estándar documental](../../FM1-DOCUMENTATION-STANDARD.md)
y la [directiva de archivo](../../FM1-CENTRAL-ARCHIVE.md).
Inventario y mapa de main consultados en `775e552231ed0f671506ba7d144c0c70d26069f7`,
aún sin entrada SYNOPTIK. Alcance verificado en #207 y la rama del proyecto.
Sin nuevo conocimiento de firmware o protocolo para CHO. Custodia privada
pendiente en ambos destinos. La PR presenta fuentes para revisión y no cierra la entrega.

### Compilación contra la API de Android

**PASS de compilación de fuentes** en el mismo SHA con el classes.jar del
AAR oficial org.opencv:opencv:4.9.0. No se ha enlazado ni cargado código nativo
Android. Desde `synoptik/engine`, con el contrato anterior disponible en Git,
se puede repetir en un directorio temporal con estas órdenes.

```sh
work=$(mktemp -d)
curl -fL https://repo.maven.apache.org/maven2/org/opencv/opencv/4.9.0/opencv-4.9.0.aar -o "$work/opencv.aar"
echo "932519cec0b771759fd2910f9ba33beea06408d752f7e6b51b01b5ddac9d8dab  $work/opencv.aar" | sha256sum -c - &&
unzip -p "$work/opencv.aar" classes.jar > "$work/official.jar" &&
git show 5e3f1dadb977bf659f2d8e780415a78f0e4ef425:synoptik/contracts/v0.1/OpticalContract.kt > "$work/OpticalContract.kt" &&
kotlinc -cp "$work/official.jar" "$work/OpticalContract.kt" src/*.kt -d "$work/check.jar"
```
