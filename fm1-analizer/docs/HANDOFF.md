# Continuación de FM1 ANALIZER

Repositorio `josxtm/FM1-USB-MULTIBOOT-`. Rama `feat/fm1-analizer-android`. El módulo vive en `fm1-analizer/` y el workflow en `.github/workflows/fm1-analizer-android.yml`.

La recuperación local quedó en `edbfa141abf08fd090a32281714f937a61acfecd`. La base es `5d722d42c1d77adceddf9f890f0034846441c3e1`, la rama principal del repositorio. FM1 SCREEN se consultó en `697cdfd30dcecfbd80a747aaa1ca46409ef80d16`. Su rama y el PR #25 son independientes.

Desde el módulo, ejecutar `./gradlew :core:test :app:lintDebug :app:assembleDebug`. El APK usa la identidad `com.josxtm.fm1analizer`. La publicación de CI comprueba nombre, versión y firma.

El laboratorio abre en RX ONLY. La prueba activa requiere una decisión del usuario y pasa por `QueryGate`. La genealogía, el catálogo y los perfiles operan como datos. La reproducción consume archivos localmente.

La primera distribución completa de esta revisión es la compilación 004. GitHub concatena su número de ejecución al versionCode para mantener trazabilidad. Cada ZIP incluye el commit, el APK firmado, su SHA-256 y el código fuente correspondiente. Las APK de este workflow usan una firma de depuración del runner. Exporta las sesiones antes de sustituir una APK si Android rechaza la actualización por diferencia de firma. [Distribución 004](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46191647622/artifacts/15282431069)

El borrador de integración usa la rama principal como base. FM1 SCREEN sigue en su rama de referencia. [PR #28](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/28)
