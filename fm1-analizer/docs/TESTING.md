# Pruebas y aceptación

| Nivel | Evidencia actual |
|---|---|
| JVM | Núcleo y protocolos; 25 pruebas en 004 según informe. |
| Importador Python | 12 pruebas en CI 46540105903/46540521543; incluye invariantes TX/físico, repetición y fallo de sustitución. |
| Índice real | 10 entradas, updated y luego unchanged en ambos CI; no acredita persistencia en APK. |
| Android | Compilación Kotlin y lint correctos en último CI consultado. |
| APK y emuladores | 004 acreditada; últimas revisiones omitieron ensamblado y emuladores. |
| Física | No acreditada en ANALIZER. |

[Comandos](BUILD.md) · [Historial](builds/README.md) · [Plan físico](TEST_REPORT.md).

Para validar importación Android: usar una APK identificada, proyectar índice real, importar, comprobar referencias y ausencia de autorización TX, reiniciar y verificar persistencia; probar entrada inválida y recuperación sin pérdida de última versión válida. Para intercambio SCREEN: conservar identidad, versión, origen y evidencia; verificar recepción y deduplicación sin confundir datos con capacidades físicas.

No declarar PASS sin ejecutar; distinguir FAIL, SKIPPED y NO ACREDITADO. No sustituir pruebas físicas por fixtures.
