# Cambios de FM1 ANALIZER

El historial separa compilaciones instalables y revisiones validadas sin APK. [Historial original](docs/CHANGELOG.md) conservado íntegro.

## [Unreleased] — código validado a 2026-12-01

### Añadido
- Importación documental del índice ANALIZER, proyección de referencias sin TX ni prueba física; vista y persistencia AtomicFile presentes en código. Su restauración en Android queda por validar.
- Importador incremental: verificación opcional de huellas, omisión de escritura idéntica y sustitución atómica; cinco pruebas de regresión nuevas. [PR #80](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/80).
- Panel compartido de compatibilidad presente en código; intercambio físico con SCREEN pendiente de acreditación.
### Corregido
- YAML duplicado de #80 reparado en [fa50983](https://github.com/josxtm/FM1-USB-MULTIBOOT-/commit/fa50983d7ba5b9bc70df3240cd40ca703bb5c339). CI 46540105903 y 46540521543: 12 pruebas Python, índice real (10 entradas, updated/unchanged), core/Android correctos.
### Documentación
- FM1 DOCUMENTATION STANDARD v1.0: portada, manuales, seguridad, estado, historial y errores. No implica nueva APK.
### Limitaciones
- CI de código omitió ensamblado, empaquetado y emulador; sin validación física nueva. [Ficha de validaciones](docs/builds/documentary-validation.md).

## v1.0 comp004

- Recuperación del proyecto Android, Gradle/Lint/Actions, Discovery Lab, detección pasiva de tres familias LCD, ensayo Atlatl autorizado, importación offline y exportación.
- Catálogo y genealogía separan firmware original y variantes Big Screen.
- 25 pruebas JVM, APK, teléfono/tablet Android 16 con captura sintética correctos según informe y CI. [Ficha 004](docs/builds/004.md).
- Antecedentes: fallos de preparación SDK y arranque local sin KVM; no se ocultan del historial.

[Historial técnico original](docs/CHANGELOG.md) · [Informe de pruebas](docs/TEST_REPORT.md).
