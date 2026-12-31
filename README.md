# FM1-FLOW-LAB-002 · 0.3.0 experimental

Laboratorio Android ARM64 para comparar WAMR AOT y Wasmi con el instrumento original. Se recomienda probar primero WAMR con una pista. El banco Linux encontró margen para varias instancias y retrasos ocasionales. Falta medir esta versión en el teléfono.

[APK de prueba](release/FM1-FLOW-LAB-002-0.3.0-arm64.apk) · [Informe](REPORT.md) · [Datos](evidence/v3/results.csv) · [SHA-256](SHA256SUMS) · [Compilación y banco](android/BUILD.md) · [DIR-SYNC](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/264)

## Preparación

1. Comprueba la huella de la APK en el informe. Instala en Android 8 o posterior arm64-v8a. Puede actualizar la 0.2.0 oficial del banco, con idéntico paquete y certificado, mediante `adb install -r release/FM1-FLOW-LAB-002-0.3.0-arm64.apk`. La aplicación carece de permisos de red.
2. Guarda en el teléfono el JSON original y el archivo privado de extensión .aot para **aarch64** entregado por separado. Ambos se verifican por SHA-256 antes de la carga. No renombres ni edites el contenido. El JSON por sí solo permite usar Wasmi. El paquete público no contiene el instrumento ni su código nativo.
3. Activa modo avión, baja el volumen y pulsa **Abrir FMX**. Selecciona el JSON. Pulsa **Cargar AOT** y selecciona el archivo ARM64. El botón mostrará **WAMR AOT** y permitirá alternar con Wasmi. Si el selector no presenta el archivo, revisa que esté descargado en almacenamiento local. No se conserva una copia al reiniciar.
4. Si necesitas reconstruir el AOT, sigue la [receta privada](android/BUILD.md). La aplicación admite exclusivamente la huella fijada. No acepta código arbitrario.

## Medición repetible

- Toca el selector de pistas para recorrer 1, 2, 4 y 8. **Test ×16** dispara 16 notas sostenidas por pista con los parámetros originales y procesa 46.060 bloques de 256 tramas a 48 kHz. A ritmo nominal son 245,65 segundos. La prueba mantiene la pantalla despierta y termina automáticamente. No cambies de aplicación durante el ensayo. En caso de sobrecarga, pulsa **Silenciar** y registra el número de bloques alcanzado.
- Durante el test se ignoran los controles manuales y MIDI. **Iniciar** activa en cambio el modo manual. Los 16 botones, el barrido de filtro y los 30 parámetros afectan a todas las pistas. MIDI utiliza la primera salida disponible del controlador, todos los canales, notas y CC 20–49. CC 120 o 123 detienen el motor.
- Mantén pulsadas las cifras para copiar el modelo, API, motor, carga y lectura. Anota también versión, ruta, temperatura inicial, estado de batería, interrupciones y escucha. Alterna el orden de los motores y deja enfriar el dispositivo entre repeticiones.

| Indicador | Lectura |
|---|---|
| Tarde | Bloques del productor por encima de 5.333,33 µs. Incluye eventos y mezcla. |
| Media, máx y DSP | Microsegundos por bloque y porcentaje medio del presupuesto temporal. No representa uso total de CPU. |
| XRuns | Contador del flujo de salida Oboe. Un guion indica que el dato no está disponible. |
| Vacíos | Llamadas de salida sin suficientes datos y tramas completadas con silencio. Pueden coincidir con XRuns. No sumarlos como si fueran cortes distintos. |
| Búfer | Tamaño comunicado por Oboe en tramas. La cola de la aplicación es independiente. |

El programa detiene el flujo al término del cálculo. Los bloques producidos y las tramas reproducidas pueden diferir por el contenido restante de los búferes. El test no mide latencia acústica. No es una autorización de integración.

[Historial 0.2.0](HISTORY-0.2.0.md) · [Informe 0.2.0](REPORT-0.2.0.md) · [Historial 0.1.0](HISTORY-0.1.0.md) · [Cambios](CHANGELOG.md) · [Incidencias](KNOWN_ISSUES.md) · [Criterios pendientes](ROADMAP.md)
