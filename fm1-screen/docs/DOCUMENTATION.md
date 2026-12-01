# FM1 DOCUMENTATION STANDARD v1.0 — aplicación a SCREEN

La portada resume funciones, estado y enlaces. Los detalles viven en manual, arquitectura, protocolos, seguridad y pruebas existentes. No duplicar documentación técnica ni cambiar versiones para rellenar una ficha.

## Mantenimiento obligatorio en los cambios de SCREEN

- Actualizar CHANGELOG en Unreleased mientras no se publique una compilación nueva; al validar una revisión, registrar fecha y versión efectivas.
- Cada intento de compilación que genere una evidencia relevante o fallo tendrá entrada en la ficha de su número de compilación, identificada además por commit y run. No borrar intentos fallidos.
- Actualizar KNOWN_ISSUES, enlazar una issue existente o abrir una única nueva si procede. La causa es hipótesis hasta comprobarla; el cierre exige evidencia.
- Registrar versión, fecha UTC, SHA de fuente/checkout, PR, workflow, resultados por prueba, artefacto (si existe), SHA-256 de APK y certificado si se verificaron, cambios y limitaciones. Distinguir digest del ZIP y SHA de APK.
- Actualizar el README solo cuando cambie el estado acreditado o la última referencia. Un commit de documentación no implica release ni compilación nueva.
- Sanitizar logs y no incluir claves, sesiones privadas ni datos personales. Conservar evidencia mínima en Git: Actions puede caducar.
- Con AUTO-RESOLVED, si no hay acceso a un resultado, marcar NO ACREDITADO y seguir otra tarea documental independiente; nunca inventar una versión.
- Mantener rama de producto y PR de integración; no fusionar a main ni publicar releases sin autorización.

[Índice de compilaciones y plantilla](builds/README.md) · [Changelog](../CHANGELOG.md) · [Errores](../KNOWN_ISSUES.md).

Referencias de formato: [GitHub README](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes), [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), [Diátaxis](https://diataxis.fr/).
