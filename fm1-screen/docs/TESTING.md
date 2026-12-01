# Pruebas y criterios de aceptación

## Software
Con JDK 17 y SDK 35, desde fm1-screen:
```bash
./gradlew :core:test :app:testDebugUnitTest :app:lintDebug
./gradlew :app:assembleDebug
```
[Compilación y firma](COMPILACION-APK.md). El workflow ejecuta las pruebas de núcleo y Android, valida perfiles y firma/digest del APK. Las pruebas visuales de Android 16 se realizan en teléfono y tablet según el evento y la configuración del workflow. Los ensayos sintéticos de resistencia no son una medida de latencia óptica.

## Evidencia por revisión
Registrar por separado: compilación, JVM, lint, firma/hash, Android móvil, tablet, resistencia, prueba física. PASS solo si la etapa se ejecutó y fue satisfactoria; FAIL si falló; SKIPPED si se omitió; NO ACREDITADO si no hay evidencia. Mantener resultados fallidos incluso cuando un intento posterior pasa.

La referencia 031 pasó móvil y tablet; dos CI posteriores fallaron ambos. La corrección #92 pasó ambos emuladores en-US y conservó todas las comprobaciones (46551044662). [Ficha y logs](builds/031.md). La prueba física comunicada en 017/018 no acredita versiones nuevas. [Plan físico](../PHYSICAL-TEST-PLAN.md).

## Cierre
Un cambio en documentación no modifica código ni certifica una nueva APK. No reutilizar número de compilación para anunciar una versión nueva validada; identificar por commit, run, versión y hash. No publicar release sin autorización.
