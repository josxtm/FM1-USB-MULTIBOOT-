# SYNOPTIK · Informe del motor de visión sin hardware

**12/12/2026 UTC · CODEXJOS · F02 y parte óptica de F03/F04**

[PR #214](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/214) ·
[Coordinación #207](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/207) ·
[Integración y reproducción](README.md) · [Criterios 31D](../docs/ACCEPTANCE.md)

| Revisión | Identificador |
| --- | --- |
| Integración de partida | `feat/synoptik-android` · `6cd2c69320d11b3d811178d13891521a0ef3cec4` |
| Versión anterior del motor | `feat/synoptik-engine` · `4b482bfa9010ea6c9258981661b26ea13df644f7` |
| Fuentes y pruebas de este ciclo | `9a229ba5053bcd4a059c13b1fe7bd5d3c61fe6e1` |
| Contrato de compilación | [#210](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/210) · `5e3f1dadb977bf659f2d8e780415a78f0e4ef425` |

## Resultado para integración

El motor procesa dos pantallas simultáneas, entrega recortes actuales, estabiliza
sus esquinas y expone avisos para ajustar la cámara. Puede ensayarse ya con
escenas sintéticas. Para detectar un FM-1 físico hace falta calibrar una referencia
autorizada de la carcasa con las esquinas del LCD. Sigue siendo necesario conservar
el acceso al recorte manual de la [rama Android #215](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/215).

**El riesgo principal es la latencia del escaneo en la tablet.** En esta CPU el
p95 del escaneo completo de AKAZE fue 156 ms. Los cuadros con seguimiento sin
reescaneo tuvieron un p95 de 45,4 ms en la secuencia de estrés de 912 × 408.
Estos tiempos excluyen la captura, las colas y la presentación. La carga del equipo
varió y parte de la prueba coincidió con una compilación. No se acredita A08.

## Detección, seguimiento y visibilidad

[Regresión de detección](test/EngineTest.kt) con 100 cuadros por método.
Se generaron 40 cuadros de un panel, 40 de dos y 20 negativos. Cada detección
se compara una sola vez con la región esperada, exigiendo que la intersección
dividida por la unión (IoU) sea al menos 0,8.

| Método | LCD correctos | Detecciones sobrantes | IoU mínima | p50 / p95 de escaneo en ms |
| --- | ---: | ---: | ---: | ---: |
| AKAZE | 120/120 | 0 | 0,983 | 82 / 156 |
| ORB | 120/120 | 0 | 0,974 | 104 / 174 |
| SIFT | 120/120 | 0 | 0,990 | 222 / 536 |

Los tres ensayos repiten los mismos casos y la textura de la plantilla se
reutiliza en los positivos. Los datos no permiten inferir precisión física ni
comparar resultados con los 31/39 de [#209](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/209).

- [Estrés óptico](test/StressTest.kt). En 54 cuadros con brillo, desenfoque,
  JPEG y obstrucciones variables, A se vio en 30/30 cuadros despejados y 0/24
  tapados. B se mantuvo correcto en 54/54. El mayor error de esquina de las 84
  proyecciones visibles fue 0,263 px. Se conserva la regresión del fallo previo
  con rayas y ruido, descrito en el [historial](README.md).
- Tras perder A durante tres segundos simulados y desplazarlo 34 px, se
  recuperó en el primer cuadro visible. Si se pierden ambos instrumentos o hay
  un salto de 500 ms con varias unidades se ocultan hasta confirmar las identidades.
  No se permite reutilizar un recorte anterior ni una secuencia descartada.
- [Recuperación ampliada](test/CalibrationTest.kt). El desplazamiento de 150 px
  se aceptó tras dos escaneos consistentes únicamente con la opción de unidad
  única habilitada. La configuración predeterminada y la sesión que había visto
  varias unidades rechazaron la reasignación. Un cambio físico inadvertido entre
  dos dispositivos idénticos puede resultar indetectable.

## Estabilización, calidad y formato

- Con 200 juegos de esquinas perturbadas aleatoriamente hasta ±0,5 px por eje,
  la raíz del error cuadrático medio (RMS) bajó de 0,404 a 0,195 px.
  Un salto de 14 px se aplicó sin retardo. Es una prueba del filtro con geometría
  conocida. La estabilidad de la cámara todavía debe medirse.
- La prueba de calidad distinguió el original del desenfoque gaussiano
  (índice de nitidez 0,742 frente a 0,091). Detectó también poca luz, saturación,
  inclinación y proximidad al borde. Son avisos heurísticos. No determinan
  legibilidad ni autorizan la presentación de píxeles.
- En la geometría ficticia de una pantalla, al introducir una distancia de
  300 mm la estimación dio 135 mm para alcanzar 240 px. Al añadir la segunda
  pantalla, el espacio disponible impidió recomendar el acercamiento. Es un
  ejemplo numérico para probar el cálculo y no una distancia de montaje real.
- Dos pantallas RGBA de una escena de 3.840 × 2.160 se detectaron con análisis
  de 1.440 × 810. En cuatro cuadros de seguimiento por panel, los recortes
  coincidieron píxel a píxel con la rectificación del original y la IoU de
  cada panel superó 0,95. Se verificó por separado un perfil 3:1 en gris con
  salida 192 × 64. No se acredita captura UVC 4K ni compatibilidad MiniLab 3.

## Resistencia y consumo

La [simulación del reloj](test/Endurance.kt) recorrió 360.000 marcas a intervalos
de 40 ms, equivalentes a cuatro horas a 25 Hz en una escena estable. Programó
14.402 escaneos adaptativos frente a 51.429 con el plazo fijo de 250 ms, un 72 %
menos. El ahorro se refiere a llamadas al detector. No mide reducción de CPU,
energía ni cuatro horas de vídeo.

La prueba de imágenes procesa una secuencia independiente con un anillo de
diez entradas de 640 × 280. Los dígitos cambian entre cuadros. Los dos paneles
tienen posiciones fijas, colores distintos y geometría conocida. La prueba
falla si pierde un panel, confunde colores, repite el contenido anterior,
devuelve un recorte tras cerrar el resultado o supera 2 px de error de esquina.
El tiempo de cada llamada incluye los reescaneos que correspondan.

**PASS local** en 25.000 cuadros, 50.000 recortes comprobados y 1.001
reescaneos después del escaneo inicial. El error máximo de esquina fue de
0,1471 px. El proceso tardó 191,16 s de reloj real para 1.000 s de marcas
sintéticas. La llamada de análisis tuvo p50 de 4,67 ms y p95 de 15,57 ms.
El p95 global de esta escena estable no representa las pausas de los escaneos
completos, que ocupan alrededor del 4 % de los cuadros.

Se muestreó la memoria residente del proceso de pruebas desde Linux cada
2.500 cuadros. Las diez muestras en KiB fueron 358192, 358372, 358672,
358776, 358876, 358880, 358900, 358908, 358892 y 358900. Incluyen JVM y
memoria nativa después del resto de pruebas. La diferencia entre la primera y
la última fue de 708 KiB. Este muestreo no descarta fugas lentas ni mide
el máximo entre muestras.

## Reproducción y alcance

En Debian 13 con OpenJDK 21.0.13, Kotlin/JVM 1.9.24, OpenCV 4.9.0,
dos hilos OpenCV, semilla 31 y heap de ejecución limitado a 192 MiB.
El paquete JVM de escritorio sirve exclusivamente para el ensayo local.
Tras preparar los insumos según el [manual](README.md), desde la raíz ejecutar

```sh
SYNOPTIK_ENDURANCE_FRAMES=25000 ./synoptik/engine/test.sh
```

La compilación adicional de las fuentes de producción contra las clases del
AAR oficial `org.opencv:opencv:4.9.0` pasó en esta revisión. Se verificaron los
SHA-256 indicados en el manual. La prueba no carga las bibliotecas nativas
de Android ni genera una APK. Salvo los archivos de trabajo temporales y las
pruebas locales, los cambios están limitados a `synoptik/engine/`.

## Decisión y pendientes

| Criterio | Estado en esta revisión | Pendiente |
| --- | --- | --- |
| A02 y A03 | Calidad y detección sintéticas probadas | Calibrar una referencia autorizada, medir IoU y falsos positivos en un corpus real independiente |
| A04 y A05 | Dos paneles, pérdida, recuperación y reasignación probados en laboratorio | Probar los equipos físicos y oclusiones reales |
| A08 y A09 | Medición local y reloj simulado | Latencia completa, fps, memoria, temperatura y cuatro horas en hardware final |
| A01, A06, A07 y A11 | Fuera de la rama del motor | Integración, cámara, Studio, APK y aceptación en las ramas correspondientes |

La integración debe respetar la propiedad de los buffers, reevaluar la caducidad
aunque no llegue otro cuadro y mantener disponible el modo manual. La opción de
recuperación lejana debe quedar deshabilitada en montajes con varias unidades.
No se modifica el catálogo compartido ni se declara compatible otro instrumento.

Custodia privada del lote según la [directiva del repositorio](../../FM1-CENTRAL-ARCHIVE.md).
Almacén central y Dropbox sin copias verificadas para este lote, estado
`NOT_VALIDATED`. No se localizó un destino autorizado específico del módulo para
este trabajo. No se publicaron fotos, vídeos privados ni binarios. La revisión
independiente y la aprobación física permanecen abiertas en #207.

## Ampliación del ciclo · Escaneo sin plantilla previa

**12/12/2026 UTC · CODEXJOS · rama `feat/synoptik-engine`, base `b72c5aa`**.
Fuentes de la ampliación y pruebas en `6cdfe8ba0d01e3c3beada26bc0a0903e9454ddca`.
El [escáner genérico](src/GenericScan.kt) puede localizar cuadriláteros sin
una imagen previa. Permite generar en memoria la referencia de la carcasa
después de que se confirmen la propuesta, el perfil y la esquina superior
izquierda física. Los cuadros siguientes pasan al detector de plantilla
existente y requieren asignación explícita de paneles.

El [banco de pruebas por contornos](test/GenericScanTest.kt) es independiente
de la textura de la plantilla del ensayo inicial. En 100 cuadros sintéticos
se localizaron 120/120 LCD, sin propuestas sobrantes, con IoU mínima de 0,981
(redondeada). Se usaron 40 cuadros de un LCD cuadrado, 40 con un segundo
LCD panorámico y 20 negativos con fondos lisos, rectángulos uniformes,
círculos o paneles cortados. Se variaron inclinación, tamaño y polaridad.

En otra secuencia se eligió una de dos carcasas sintéticas. La calibración
funcionó tras sobrescribir el búfer del llamador y permitió detectar y seguir
las dos copias con contenido distinto. Se rechazaron una propuesta de otro
escaneo, un índice de esquina inválido, un escaneo cerrado, un cuadro con la
secuencia de calibración y una referencia sin textura estática suficiente.

No se deduce el modelo por los bordes. Otros objetos rectangulares con textura
pueden dar propuestas falsas. Sigue pendiente aplicar esta vía a material
real autorizado, validar el encuadre y conectar la selección en Android.

**Compilación y regresión**. El primer intento devolvió
`local functions are not yet supported in inline functions`. Se eliminó
`inline` de la función compartida de inspección. La compilación agrupada
posterior contra la API oficial de Android 4.9.0 pasó en el entorno JVM del
informe, con los dos paquetes verificados y `./synoptik/engine/test.sh`.
Pasaron 15/15 casos de #210, 120/120 LCD para cada detector de plantilla,
simulación 4K y 5.000 cuadros de resistencia con dos paneles. Esta última
prueba tardó 33,96 s y registró un error máximo de esquina de 0,1471 px.
La serie de 25.000 cuadros corresponde a la revisión anterior indicada al inicio.
