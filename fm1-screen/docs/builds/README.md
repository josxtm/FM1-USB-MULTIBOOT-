# Historial de compilaciones de FM1 SCREEN

Fecha de auditoría: 2026-12-01. Índice de las compilaciones localizadas en la documentación y CI consultados. Una fila sin evidencia no representa una compilación publicada; los huecos deben reconstruirse desde commits/logs originales, no por inferencia.

| Comp. | Estado / evidencia | Referencia |
|---|---|---|
| 001–011 | Sin ficha ni CI individual recuperados en esta auditoría | Pendiente de reconstrucción histórica. |
| 012 | 15 pruebas JVM y lint según documento histórico | [Changelog](../../CHANGELOG.md) |
| 013 | Núcleo Kotlin/JVM, GUI, protocolo y perfiles; fallo móvil DEMO documentado retrospectivamente | [Changelog](../../CHANGELOG.md) |
| 014 | APK/JVM/lint correctos según documento; fallo visual móvil | [Changelog](../../CHANGELOG.md) |
| 015 | Móvil y tablet correctos según documento | [Changelog](../../CHANGELOG.md) |
| 016 | Área táctil y ensayo físico sin LCD | [Fase 3](../FASE-3-COMUNICACIONES.md) |
| 017 | Duplicación Atlatl comunicada por propietario | [Fase 3](../FASE-3-COMUNICACIONES.md) |
| 018 | Perfiles, rendimiento y latencia; prueba física histórica comunicada | [Fase 4](../FASE-4-LATENCIA.md) |
| 019 | Acceso por engranaje y panel | [Fase 5](../FASE-5-CONFIGURACION.md) |
| 020 | Sin ficha individual recuperada | Pendiente. |
| 021 | Referencia anterior según informe 027 | [Informe 027](../INFORME-FINAL-COMP027.md) |
| 022–026 | Hitos agrupados en PR #25; sin CI/ficha individual acreditados aquí | [PR #25](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/25) |
| 027 | APK y resistencia correctas; tablet falló inicialmente, revalidación móvil/tablet correcta | [Informe 027](../INFORME-FINAL-COMP027.md) · [CI inicial](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46167288809) · [Revalidación](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46168111397) |
| 028 | APK correcta; visual y resistencia omitidos en run consultado | [Informe 028](../INFORME-FINAL-COMP028.md) · [CI](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46183621534) |
| 029 | APK correcta, móvil falló inicialmente; revalidación de ambos emuladores correcta | [Informe 029](../INFORME-FINAL-COMP029.md) · [CI inicial](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46190794784) · [Revalidación](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46192160336) |
| 030 | Sin ficha individual recuperada | Pendiente. |
| 031 | Referencia visual correcta; dos intentos fallidos y corrección #92 validada en móvil/tablet | [Ficha 031](031.md) |
| 032 | En desarrollo, no compilación 032 acreditada | [Plan y ficha](032-in-progress.md) |

## Plantilla para una nueva ficha
```markdown
# FM1 SCREEN vX.Y · comp. NNN
Fecha UTC / estado (en desarrollo, intento, validada o fallida)
## Cambios
- Añadido / cambiado / corregido / seguridad (solo aplicables).
## Intento de compilación
- Commit de fuente / checkout exacto, PR, workflow y run/job.
- APK / versión / certificado / SHA-256 / enlace (si existe y se verificó).
- Resultado: JVM, lint, APK, móvil, tablet, resistencia, física (PASS/FAIL/SKIPPED/NO ACREDITADO).
## Errores y diagnóstico
- Síntoma exacto, etapa, entorno, referencia a issue/log, causa confirmada o hipótesis.
## Corrección y seguimiento
- Commit correctivo, reejecución y resultado. No borrar el intento anterior.
## Limitaciones
- Pruebas no realizadas, compatibilidad no acreditada, pendientes.
```

[Changelog](../../CHANGELOG.md) · [Reglas de mantenimiento](../DOCUMENTATION.md).
