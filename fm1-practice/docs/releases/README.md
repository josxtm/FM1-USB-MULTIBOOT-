# Registro de versiones, entregas y validaciones

Fecha de auditoría: 2026-12-01. El maestro privado no se ha descargado ni validado en esta revisión. El archivo RC37 no se ha localizado de forma concluyente. No inferir disponibilidad actual por el número de versión.

| Referencia | Evidencia |
|---|---|
| v0.9.0 / v0.9.1 | Historial conservado; inventario 0.9.1: 40 perfiles / 800 apartados, 15 prioritarios, 49 prácticas / 183 pasos, 15 rutas / 6 etapas, 5 cursos, 8 recetas, 33 referencias visuales (28 con hash Git), 15 pendientes de los 18 revisados, 257 verificados documentalmente. Cifras históricas, no cobertura vigente. |
| RC2 privada | Ensayo de integración descrito en base central: 31 tutoriales, 28 enlaces exactos, 3 accesibles desde módulo, 60 páginas originales y 47 recursos/63 archivos embebidos conservados; Chromium offline comunicado, no Android/FM1. |
| RC17 | Referencia que la automatización informó haber localizado el 01-12-2026 00:59 UTC. No generó RC18 ni realizó integración efectiva. No confundir con maestro actual. |
| RC35–RC37 | Cambios visuales y documentales registrados; RC37, 30-11-2026, último número registrado en README previo. Integridad/sintaxis comunicadas, pruebas visuales/funcionales pendientes. |
| 2.0.0 FINAL | Objetivo, no entrega. |

[README histórico fijado](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/3740c9b86ffd1795bd4677e422f336dd504c94e9/fm1-practice/README.md) · [Base central](../../knowledge-base/README.md).

## Validación de infraestructura pública

- [PR #79](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/79), merge eb6b0f990d3bf4069b257a9067503c664e5d8cc2, [CI 46529643076](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46529643076) y [CI 46529642964](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46529642964) satisfactorios: integración no redundante, huella y ZIP de un HTML.
- [PR #84](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/84): resolución SQ-80, lote confirmado por blob f6507202f60148b0b615e045328e414e30aa8aeb; acuse único registrado. Incorporación privada NO ACREDITADA.
- [PR #89](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/89), [CI 46540703876](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46540703876): sincronizador correcto. No es CI del maestro privado.

## Plantilla de entrega o intento
```markdown
# PRACTICE — versión / intento
Fecha UTC · estado · versión real o sin entrega
Maestro previo: versión y hash verificados, sin ruta privada pública
Índice: revisión / huella / auditoría
## Cambios y objetivos
## Resultado
ZIP/HTML versionados, inventario y SHA-256 si existen.
Integridad, sintaxis, rutas, audio, móvil/tablet/iPad y física:
PASS / FAIL / SKIPPED / NO ACREDITADO.
## Errores / causa / alternativa
## Seguimiento y limitaciones
```

[Reglas](../DOCUMENTATION.md) · [Pruebas](../TESTING.md).
