# Historial de compilaciones y validaciones

Auditoría: 2026-12-01. En ANALIZER, el CI ordinario puede validar código sin generar APK. No asignar un número de compilación instalable a un run que omite el ensamblado. Esta tabla no es un catálogo de releases.

| Revisión o intento | Resultado acreditado | Evidencia |
|---|---|---|
| Antecedentes anteriores a 004 | Dos ejecuciones fallaron en preparación SDK; otras versiones no recuperadas | [004 y antecedentes](004.md) |
| v1.0 comp004 | APK, JVM, lint, teléfono y tablet correctos con fixtures | [Ficha 004](004.md) |
| 2026-11-29, contrato v2 | Nuevas pruebas sintéticas del importador; informe histórico conserva pendientes | [Informe](../TEST_REPORT.md) |
| 2026-11-30, regresión documental | CI 46328717290/46328711784 satisfactorios según informe, sin APK | [Validaciones](documentary-validation.md) |
| 2026-11-30, índice real | CI 46345792720 correcto, sin APK | [Validaciones](documentary-validation.md) |
| PR #80, importador incremental | CI 46540105903 y 46540521543: 12 pruebas, 10 entradas, repetición sin escritura y Android correcto | [Validaciones](documentary-validation.md) |

Las numeraciones históricas distintas de 004 no se han reconstruido individualmente. No atribuirles cambios por proximidad numérica.

## Plantilla
```markdown
# ANALIZER — versión / revisión
Fecha UTC · estado · versión real (o sin APK)
## Cambios
Añadido / cambiado / corregido / seguridad, según corresponda.
## Intentos y evidencias
Fuente y checkout, PR, workflow/run/job, archivo y versión.
SHA-256 de APK / ZIP y certificado, si se verificaron.
JVM, importador, índice real, lint, APK, emulador móvil/tablet, física:
PASS / FAIL / SKIPPED / NO ACREDITADO.
## Errores
Síntoma, entorno, causa confirmada o hipótesis, issue/log.
## Seguimiento
Corrección, commit, reejecución y resultado.
## Limitaciones
Pruebas no realizadas y alcance de compatibilidad.
```

[Reglas de mantenimiento](../DOCUMENTATION.md).
