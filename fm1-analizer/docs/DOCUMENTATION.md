# FM1 DOCUMENTATION STANDARD v1.0 — aplicación a ANALIZER

La portada resume funciones y estado. Mantener los documentos técnicos existentes y evitar duplicar información. El CHANGELOG principal es el historial vigente; docs/CHANGELOG.md conserva antecedentes.

- Registrar cada intento relevante de compilación o validación, incluido el fallido, por fecha UTC, versión real cuando conste, fuente/checkout, PR, run/job y resultados. Separar CI de código sin APK de distribución instalable.
- Registrar archivo, versionCode, SHA-256, certificado y enlace solo con evidencia; distinguir hash de APK, ZIP y digest de Actions. Si falta evidencia, NO ACREDITADO.
- Clasificar pruebas PASS/FAIL/SKIPPED/NO ACREDITADO, distinguiendo fixtures, índice real, emulador Android y hardware. Conservar intentos fallidos y enlazar su corrección.
- Actualizar CHANGELOG, ficha de build, KNOWN_ISSUES y estado cuando corresponda. Buscar incidencia antes de abrir otra; cerrar solo con evidencia.
- No convertir coincidencias de fuentes o resultados documentales en compatibilidad física o permisos TX. Conservar referencias, identidad, versión y límites; sanitizar capturas, logs y datos sensibles.
- No subir secretos ni publicar release sin autorización. Mantener las ramas y los permisos existentes.
- AUTO-RESOLVED debe mantener esta documentación dentro del ciclo ordinario; no crear una nueva automatización.

[Plantilla e índice](builds/README.md) · [Changelog](../CHANGELOG.md) · [Errores](../KNOWN_ISSUES.md).

Referencias de formato: [GitHub README](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes), [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), [Diátaxis](https://diataxis.fr/).
