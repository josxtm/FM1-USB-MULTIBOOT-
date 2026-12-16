# Compilación y distribución

Requisitos: JDK 17, Android SDK 35, Build Tools 35.0.0, Gradle Wrapper del proyecto. Desde fm1-analizer:

```bash
./gradlew :core:test :app:compileDebugKotlin :app:lintDebug
python3 -m unittest discover -s tools -p 'test_import_practice_knowledge.py' -v
./gradlew :app:assembleDebug
python3 tools/synthetic_session.py FM1-SINTETICO.zip
```

[Workflow](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/workflows/fm1-analizer-android.yml): PR/push verifican importador sintético, índice real y código Android; la distribución APK se solicita explícitamente mediante workflow_dispatch con apk o full. Full añade emuladores teléfono/tablet. El número de ejecución se usa como versionCode, versionName 1.0. La ejecución local sin -Pfm1Build usa el valor por defecto 1 y no es una distribución oficial.

Para proyectar un índice documental desde una revisión autenticada de la base:

```bash
python3 tools/import_practice_knowledge.py /ruta/analyzer-index.json /ruta/documentary.json --manifest /ruta/index-fingerprints.json
```

El manifiesto es opcional; hashes no autentican procedencia por sí solos. El CI reciente no pasa --manifest en la prueba de índice real. Mantener un único productor por ruta. La sustitución atómica por archivo no garantiza exclusión entre productores.

Registrar fuente, APK, hash, certificado, metadatos y resultados. No publicar release sin autorización. [Ficha 004](builds/004.md) · [Pruebas](TESTING.md).
