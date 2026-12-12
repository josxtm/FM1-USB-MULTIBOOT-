# SYNOPTIK · Motor óptico FM-1

En desarrollo por CODEXJOS para F02 y la parte óptica de F03/F04.
[Relevo para integración y auditoría](RELEVO.md) ·
[Vínculo de coordinación](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/207) ·
[Informe de pruebas offline](INFORME-OFFLINE.md) · [Guion](../ROADMAP.md) · [Arquitectura](../docs/ARCHITECTURE.md) ·
[Aceptación](../docs/ACCEPTANCE.md) · [Responsabilidades](../AGENTS.md).

El motor Kotlin procesa imágenes orientadas sin espejo con la API Java de OpenCV.
Puede proponer pantallas sin foto previa. Para reconocer la carcasa de un FM-1
se usa una referencia calibrada, obtenida de una imagen autorizada o en la misma sesión.
La suite genera sus propios datos. No se distribuye una plantilla física ni se modifica la aplicación.

## Reproducción en Linux

Usar JDK 21, Kotlin/JVM 1.9.24 (`kotlinc` y `kotlin` en PATH), Git, sha256sum y unzip para el AAR.
Desde la raíz, preparar una vez el contrato propuesto [#210](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/210)
y los paquetes de OpenCV para escritorio y Android. No se cambia de rama.

```sh
git fetch --depth=1 origin refs/pull/210/head
export OPENCV_JAR="$HOME/opencv-4.9.0-0.jar"
export OPENCV_AAR="$HOME/opencv-4.9.0.aar"
curl -fL https://repo.maven.apache.org/maven2/org/openpnp/opencv/4.9.0-0/opencv-4.9.0-0.jar -o "$OPENCV_JAR"
curl -fL https://repo.maven.apache.org/maven2/org/opencv/opencv/4.9.0/opencv-4.9.0.aar -o "$OPENCV_AAR"
./synoptik/engine/test.sh
```

Una vez preparados los archivos, ejecutar solo la última orden por lote de cambios.
El script invoca `kotlinc` una vez para el contrato, el motor y todas las pruebas.
Con `OPENCV_AAR` configurado, la API de OpenCV para compilar proviene únicamente
de `classes.jar` del AAR oficial. Del paquete de escritorio se extrae solo el
cargador de pruebas. Los dos grupos de pruebas reutilizan el mismo código
compilado con las bibliotecas nativas de escritorio. Sin `OPENCV_AAR` se conserva
la ejecución JVM y el registro indica que se omitió la comprobación Android.

La última orden funciona sin red, webcam ni Gradle. Ejecuta las 15 comprobaciones
de #210 y después las regresiones del motor,
el ensayo 4K, 360.000 pasos de reloj y 5.000 cuadros con dos paneles.
Para cambiar la longitud de la prueba de vídeo usar, por ejemplo,
`SYNOPTIK_ENDURANCE_FRAMES=25000 ./synoptik/engine/test.sh`.
Rango permitido de 100 a 1.000.000 cuadros. Las pruebas de detección conservan
los mismos 100 cuadros por método. El script verifica el SHA-256 de cada
insumo y compila contra la fuente exacta de #210 en `5e3f1dadb977bf659f2d8e780415a78f0e4ef425`.
Si esa revisión ya no está en la punta, usar `CONTRACT_KT` con la ruta absoluta de la copia
verificada de OpticalContract.kt y colocar ContractTest.kt junto a ella.
Si falta ContractTest.kt tanto en Git como en esa carpeta, aparece `SKIP #210`
y se ejecutan las pruebas del motor. Una huella incorrecta detiene el lote
antes de compilar.
El cargador `nu.pattern` de OpenPnP se usa solo en [la prueba JVM](test/EngineTest.kt).
CODEXJAV debe seleccionar una única biblioteca para Android tras revisar ABI,
licencias, permisos y compilación. No empaquetar el JAR de escritorio.
[RESEARCH-01](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/211) orienta el algoritmo.
Se invocan las API de OpenCV (Apache-2.0), sin copiar ejemplos ni binarios.

## Escaneo sin plantilla previa

[GenericScan](src/GenericScan.kt) ofrece al integrador una alternativa al paso 1
de la sección siguiente. Se ejecuta al solicitar la calibración. No identifica
el modelo del instrumento por la forma del LCD.

1. Llamar a `GenericScan.discover(image, meta)` con una imagen gris, BGR o RGBA
   de 8 bits orientada y sin espejo. La operación conserva una copia gris de
   análisis de hasta 1.440 px de lado largo. Ya se puede reciclar el original.
   El llamador gestiona su propia previsualización para la selección.
2. Dibujar `scan.proposals` sobre el cuadro correspondiente. Cada propuesta incluye
   cuatro esquinas normalizadas desde el borde superior aparente en sentido horario
   y `samplingMinPx` en píxeles de origen. Son propuestas geométricas provisionales,
   sin identificador de dispositivo, imagen de salida ni estado LIVE.
3. Tras confirmar perfil y orientación, pasar a
   `scan.calibrate(selected, topLeftIndex, profile)` la propuesta del mismo escaneo,
   el índice 0–3 de la esquina superior izquierda **física** y el perfil elegido.
   Se genera un motor con descriptores de la zona próxima a la pantalla. Se excluyen
   el LCD y las otras pantallas propuestas. El usuario debe verificar que el entorno
   de esa zona corresponde a la carcasa y conserva textura estática suficiente.
4. Cerrar el escaneo con `close()` al terminar o cancelar. El motor queda independiente
   de ese cuadro. Continuar con el paso 2 de integración sobre una secuencia
   estrictamente posterior de la misma sesión. La asignación de paneles sigue
   siendo explícita. Si hay desconexión, descartar tanto el escaneo como el motor.

El detector usa Canny, contornos anidados y aproximación poligonal de OpenCV.
Examina hasta 64 cuadriláteros ordenados por área, comprueba los cuatro bordes,
el contraste interior y el solapamiento, y devuelve como máximo ocho propuestas.
Puede sugerir una etiqueta o un rectángulo con textura y puede omitir pantallas
apagadas, recortadas o sin contraste. Un frontal sin suficientes puntos estáticos
puede dar `IllegalArgumentException` al calibrar. En esos casos repetir el escaneo
con mejor encuadre o mantener el modo manual. No se guarda ni transmite la imagen.
El [ejemplo ejecutable](test/GenericScanTest.kt) cubre el ciclo de calibración.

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
   Ocultar al recibir null. DEGRADED indica muestreo inferior al objetivo del perfil y requiere
   aviso aunque el origen sea actual. REPLAY y SYNTHETIC nunca son LIVE.
   Para `needsConfirmation` ofrecer selección de nuevo, con escaneo explícito.
5. El llamador posee los originales y puede liberarlos al volver de la llamada.
   El motor mantiene un gris anterior de análisis y los recortes actuales (240 × 240 en FM-1).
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
  fallar el seguimiento o a petición. El plazo ordinario de 250 ms se amplía a 500 ms
  tras ocho cuadros estables y a 1 s tras 24. Un panel perdido, oculto o con
  movimiento apreciable restablece el plazo corto. Cada cuadro que llega se analiza
  aunque no se ejecute el detector completo.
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

## Calibración y seguimiento para integración

El [seguimiento](src/Tracking.kt) limita el lado largo del análisis a 1.440 px.
Las cuatro esquinas se vuelven a expresar en coordenadas del original antes de
evaluar el LCD. Un lado menor de 24 px en la imagen de análisis se descarta.
En un cuadro UHD horizontal equivale a unos 64 px de origen. Se conserva el formato
gris, BGR o RGBA en el recorte. Cada sesión debe mantener formato y orientación.

- `panel.diagnostics.quad` da la estimación actual. `renderQuad` explica la
  transformación aplicada a los píxeles de salida y es nulo cuando no se muestran.
  Solo las coordenadas del recorte se suavizan. Los movimientos superiores al 1,5 %
  del lado menor, con umbral acotado entre 1 y 4 px, se aplican de inmediato.
  La pérdida del LCD, la ambigüedad y los saltos de tiempo mayores de 160 ms
  descartan el historial del filtro.
- [Calidad y encuadre](src/Calibration.kt). Consultar `panel.diagnostics.quality`
  si hay carcasa localizada. Incluye luminancia media, fracción de valores
  ≥250/255 y un índice de nitidez sobre el interior del LCD. `CHECK_FOCUS`
  indica baja energía de detalle, `CHECK_GLARE` saturación y `CHECK_LIGHT`
  poca luz. `CENTER` y `REDUCE_TILT` se basan en margen y perspectiva.
  Las indicaciones dependen del contenido. Una pantalla blanca puede parecer
  un reflejo. No habilitan píxeles cuando el motor los ha ocultado.
- `result.framing(targetMinPx = 240)` estima la escala necesaria para que el
  lado menor de todos los LCD seleccionados alcance el objetivo. Para otros
  perfiles pasar el objetivo de muestreo deseado. Sin selección o sin todas
  las geometrías devuelve null. La estimación reserva un margen del 5 % por
  lado tras centrar el conjunto. Si no cabe, sugiere aumentar resolución o
  ampliar el campo. Solo con una distancia medida puede calcularse
  `suggestedDistanceMm(distanciaActualMm)`. Se supone focal constante y planos
  aproximadamente coplanares. La estimación cubre los LCD, no toda la carcasa
  necesaria para el detector. Comprobar la detección después de cada ajuste.
- `OpticalProfile.FM1` es el perfil por defecto. El parámetro opcional
  `profile = OpticalProfile("wide-lab", 192, 64)` cambia el identificador,
  aspecto físico y tamaño de salida para **otra plantilla calibrada**.
  Usar un perfil por instancia. Límites de 32 a 2.048 px por eje y relación
  entre 1:6 y 6:1. El caso panorámico es ficticio. No certifica un MiniLab 3.
- `singleDevice = false` es el modo predeterminado. Solo si la instalación
  garantiza una única unidad puede activarse `singleDevice = true`. Permite
  recuperar desplazamientos de hasta tres lados menores al observar una
  ubicación consistente en dos escaneos distintos separados como máximo 500 ms.
  Si el motor ha visto varias unidades, queda desactivado el resto de la sesión.
  No hay forma de distinguir por apariencia un reemplazo idéntico bajo oclusión.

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
Android. En las revisiones posteriores se usa la [ejecución agrupada](#reproducción-en-linux)
con `OPENCV_AAR` para comprobar esa API y ejecutar las pruebas en una sola compilación.
La comprobación no ensambla una APK.

## Diagnóstico por panel y pruebas de ocultación · 12/12/2026 UTC

CODEXJOS · `feat/synoptik-engine` · [PR #214](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/214).
El motor expone `panel.diagnostics` en cada cuadro procesado para que integración
pueda distinguir estos casos sin cambiar el contrato #210. Usar siempre
`pixelsAt` y la política de presentación antes de pintar.

| `issue` | Evidencia actual | Acción sugerida |
| --- | --- | --- |
| `IDENTITY_AMBIGUOUS` | Sin asociación fiable | Ocultar y confirmar de nuevo |
| `HOUSING_LOST` | No se encontró una carcasa compatible | Ocultar y esperar redetección |
| `LCD_BOUNDARY` | Falta evidencia de al menos un borde | Ocultar y comprobar encuadre u obstrucción |
| `LCD_CONTRAST` | Interior sin suficiente contraste | Ocultar y revisar iluminación o pantalla |
| `LOW_SAMPLING` | Algún lado por debajo de la resolución del perfil | Mostrar aviso de calidad si se permite pintar |
| `null` | Sin advertencia óptica | Mantener las comprobaciones de frescura |

`quad` contiene las cuatro esquinas normalizadas y `samplingMinPx` mide
el lado mínimo en la imagen original. Ambos son nulos si falla la asociación
o se pierde la carcasa. Cuando falla solo el LCD describen dónde esperaba
encontrarlo el motor. Nunca autorizan por sí mismos a mostrar píxeles.

### Historial de prueba

- **FAIL reproducido** con el motor de `ce5fec2` y la nueva escena sintética.
  `covered shown=12 visible dropped=0 missed detections=0 extras=0`.
  La diferencia de intensidad podía aparecer en posiciones distintas a lo
  largo de un lado. El motor mostró la cubierta de rayas y la de ruido en
  6/6 cuadros cada una. Ahora exige que al menos 32 de 52 muestras de cada
  lado coincidan en desplazamiento y sentido del cambio de intensidad.
- [Prueba de estrés](test/StressTest.kt) incluida en `./synoptik/engine/test.sh`.
  Dos paneles en movimiento, 54 cuadros a intervalos simulados de 40 ms,
  912 × 408, AKAZE y semilla 31. Seis cuadros por caso con imagen limpia,
  brillo reducido, desenfoque gaussiano, JPEG de calidad 45, combinación
  de las tres degradaciones, rayas, ruido, saturación y media pantalla tapada.
  Las cubiertas se extienden más allá del LCD. Una obstrucción que imite sus
  cuatro bordes sigue siendo un riesgo. Los umbrales pueden descartar LCD
  reales de bajo contraste.
- **PASS** en `6aa9a7f59e6e22de4626f69877de9dd59e890c2b` para estas escenas.
  0/24 cuadros tapados mostrados, A visible en los otros 30/30, B correcto en
  54/54. Las 84 proyecciones visibles superan IoU ≥0,8. Error máximo de esquina
  de 0,263 px respecto de la geometría generada. En 36 cuadros sin reescaneo
  se midió p95 de 86,5 ms de procesamiento local con carga concurrente de
  compilación. No se acredita 25 fps ni latencia de cámara a panel.
- **PASS** de bloqueo de ambas identidades con un salto de exactamente 500 ms
  y de compilación de fuentes contra el AAR oficial 4.9.0. Entorno y contrato
  del ensayo anterior. Sin cambio de dependencias ni de permisos. Pendientes
  material anotado independiente, hardware y verificación de archivo privado.
- **PASS** de la regresión original por cada método, 120/120 LCD con IoU ≥0,8
  y cero sobrantes en los 100 cuadros, incluidos 20 negativos. Escaneo completo
  p50/p95 local en ms de 240/619 con SIFT, 120/204 con ORB y 86/148 con AKAZE.
  La carga del equipo varía entre ejecuciones. Estos valores no demuestran
  una mejora de velocidad.

## Comprobación agrupada · 12/12/2026 UTC

CODEXJOS · rama `feat/synoptik-engine`, base `5cb7fab`, script Git
`27385f159e95aa0349fa63d6ea29376eed3d13ab`. PASS en Linux con Kotlin
1.9.24, JDK 21 y OpenCV 4.9.0. Una invocación de `kotlinc` contra la API
Android generó el JAR que ejecutó los 15 casos del contrato y la suite JVM
del motor. Pasaron la escena 4K, 120/120 LCD por método sin sobrantes y
la resistencia predeterminada de 5.000 cuadros. Se comprobó también que
un AAR de huella incorrecta detiene el proceso antes de compilar.
No se midió el ahorro de tiempo frente a ejecuciones separadas.
