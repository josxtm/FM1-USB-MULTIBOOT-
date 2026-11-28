# Continuación de FM1 ANALIZER

Repositorio `josxtm/FM1-USB-MULTIBOOT-`. Rama `feat/fm1-analizer-android`. El módulo vive en `fm1-analizer/` y el workflow en `.github/workflows/fm1-analizer-android.yml`.

La recuperación local quedó en `edbfa141abf08fd090a32281714f937a61acfecd`. La base es `5d722d42c1d77adceddf9f890f0034846441c3e1`, la rama principal del repositorio. FM1 SCREEN se consultó en `697cdfd30dcecfbd80a747aaa1ca46409ef80d16`. Su rama y el PR #25 son independientes.

Desde el módulo, ejecutar `./gradlew :core:test :app:lintDebug :app:assembleDebug`. El APK usa la identidad `com.josxtm.fm1analizer`. La publicación de CI comprueba nombre, versión y firma.

El laboratorio abre en RX ONLY. La prueba activa requiere una decisión del usuario y pasa por `QueryGate`. La genealogía, el catálogo y los perfiles operan como datos. La reproducción consume archivos localmente.
