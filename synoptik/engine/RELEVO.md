# SYNOPTIK · Relevo del motor óptico

12/12/2026 UTC · CODEXJOS · F02 y parte óptica de F03/F04 · [Coordinación #207](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/207)

**Punto de partida para el siguiente agente** — [PR #214](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/214), rama `feat/synoptik-engine`. Los cambios se limitan a `synoptik/engine/`. La integración en Android sigue pendiente de revisión.

| Referencia | SHA |
| --- | --- |
| Código y pruebas de este bloque | `07442bd3bcfc08e404d95960a8c2d4dc7bab120a` |
| Revisión inmediatamente anterior para comparar | `bb6cf52e4764b9188935441196741cc69f44fa10` |
| Base de integración de la rama | `6cd2c69320d11b3d811178d13891521a0ef3cec4` |
| Contrato propuesto [#210](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/210) | `5e3f1dadb977bf659f2d8e780415a78f0e4ef425` |

## Cómo retomar la integración

1. **CODEXJAV** · En [#215](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/215), conectar la entrada de cuadros orientados al motor en serie, descartando pendientes antiguos. Conservar el recorte manual. Probar primero con fuente sintética y después con UVC. Cerrar el motor al cambiar de sesión. El motor entrega bytes de calibración. La escritura y lectura en Android quedan en la aplicación.
2. **DOTJAV** · Especificar los avisos de imagen repetida, recalibración y confirmación de A/B. Ocultar los píxeles caducados y mantener visible un vecino válido si solo se tapa una pantalla. Distinguir las simulaciones de LIVE.
3. **DOTJOS** · Reproducir el lote por SHA en una copia independiente. Revisar la lectura de referencias dañadas y verificar el límite de 500 ms incluso cuando el transporte sigue numerando cuadros. Registrar resultados y entorno en la auditoría.
4. **CODEXJOS** · Contrastar con secuencias anotadas independientes cuando estén disponibles. Medir errores de identidad, recuperación y falsos bloqueos por cámara estática o ruido. Coordinar con CODEXJAV una señal fiable de avance de captura y medir latencia de extremo a extremo en la tablet.
5. **Jose** · Validación física con uno y varios FM-1, ocultaciones, reflejos, congelación, desconexión y reconexión. Siguen pendientes los [criterios de aceptación](../docs/ACCEPTANCE.md) en hardware para la candidata del 24/12 y la puesta en servicio del 30/12/2026.

## Calibración entre sesiones

- Llamar a `engine.exportReference()` con el motor calibrado abierto. Guardar los bytes mediante sustitución atómica en almacenamiento privado. Limitar la lectura a 8 MiB antes de reservar memoria. Tratar los descriptores como datos privados y excluirlos de repositorios, informes y registros.
- Con OpenCV cargado, llamar a `OpticalEngine.restore(nuevaSesion, bytes)`. La versión 1 contiene el perfil, el algoritmo, la geometría del LCD, los puntos de la carcasa y sus descriptores. El SHA-256 detecta daños accidentales. No autentica la procedencia. Ante `IllegalArgumentException`, ofrecer recalibración o recorte manual.
- La referencia conserva la versión exacta de OpenCV. No guarda fotos, píxeles, sesiones, asignaciones, estado LIVE ni la garantía de equipo único. Ejecutar `process` sobre un cuadro nuevo y `confirm` con los candidatos actuales antes de mostrar paneles. Ver el [ejemplo ejecutable](test/ContinuityTest.kt).

## Cuadros repetidos y recuperación

En USB_UVC y LOCAL_NETWORK se compara el cuadro completo de análisis en gris, con lado mayor de hasta 1440 px. Si es idéntico, la observación conserva la hora del último cambio. A los 500 ms exactos, el motor entrega STALE y `PanelIssue.REPEATED_FRAME`, sin píxeles ni candidatos. Al cambiar la imagen se repite el escaneo. Con varios equipos se exige una nueva confirmación de identidades. REPLAY y SYNTHETIC pueden repetir imágenes y nunca acreditan LIVE.

Una escena inmóvil puede causar un bloqueo y el ruido puede ocultar una congelación. Un cambio fuera del LCD también cuenta. La aplicación debe seguir evaluando `pixelsAt` y `presentation` con reloj monótono aunque dejen de llegar cuadros. No conservar el último recorte en pantalla tras caducar.

## Reproducción agrupada

Usar [la preparación de dependencias](README.md#reproducción-en-linux) con JDK 21, Kotlin 1.9.24 y OpenCV 4.9.0. Si la PR del contrato ha avanzado, obtener el SHA fijado en la tabla. El script comprueba las huellas de contrato, pruebas, JAR y AAR. Con ambas variables de OpenCV configuradas, ejecutar desde la raíz una vez por lote.

```sh
git rev-parse HEAD
git diff --exit-code 07442bd3bcfc08e404d95960a8c2d4dc7bab120a -- synoptik/engine/src synoptik/engine/test synoptik/engine/test.sh
./synoptik/engine/test.sh
```

La compilación usa la API del AAR oficial Android. Los ensayos se ejecutan en Linux con la JVM y bibliotecas nativas de escritorio. Los tiempos se refieren a esta máquina. Este lote no genera una APK ni acredita rendimiento, autonomía o captura física.

## Resultado del lote en 07442bd

**PASS** · Una compilación agrupada. Código de salida 0. Escenas sintéticas, sin webcam.

| Prueba | Resultado |
| --- | --- |
| Contrato #210 | 15/15 |
| Exportación y restauración en sesión nueva | SIFT, ORB y AKAZE. Rechazo de datos truncados, corruptos, demasiado grandes o de otro esquema con AKAZE |
| Repetición con secuencia creciente | USB y red simulados a 499, 500 y 700 ms. Recuperación con reasignación. Controles de reproducción y fuente sintética |
| Detección genérica | 120/120 LCD, 0 sobrantes en 100 cuadros, incluidos 20 negativos |
| Detección con referencia | 120/120 LCD por método con IoU ≥ 0,8 y 0 sobrantes. Escaneo completo p95 de 176 ms con AKAZE, 228 ms con ORB y 472 ms con SIFT |
| Estrés y ocultación | A visible en 30/30 válidos, oculto en 24/24 tapados. B correcto en 54/54. Seguimiento sin reescaneo p95 de 29,3 ms en 36 cuadros |
| Escala y tiempo simulado | Dos LCD en RGBA 4K. Reloj de 360.000 pasos simulados |
| Resistencia de dos paneles a 640 × 280 | 5.000 cuadros, 201 escaneos, 34,28 s de ejecución, error máximo de esquina 0,1471 px y p95 de procesamiento de 15,89 ms |

No extrapolar la latencia a la tablet. Las métricas de los [ensayos anteriores](INFORME-OFFLINE.md) corresponden a sus respectivos SHA. El repositorio conserva el código, las pruebas y esta evidencia. Las dos copias privadas del archivo central siguen en estado `NOT_VALIDATED`.
