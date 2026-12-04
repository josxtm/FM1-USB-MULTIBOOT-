# Guion maestro FM1 ANALIZER v2.0

Aprobado por el propietario el 2026-12-04. Evolución incremental del código existente. RX ONLY; no modificar hardware, bootloader, Flash, main ni otros módulos. No reactivar automatizaciones. Seguridad y regresiones desde F01. Emulación no equivale a prueba física.

| Fase | Objetivo | Peso | Criterios de aceptación (5 por fase) |
|---|---|---:|---|
| F01 | Consolidación | 5% | Inventario; dependencias; compilación; CI; regresiones |
| F02 | Conocimiento | 5% | Importación; deduplicación; conflictos; persistencia; recuperación |
| F03 | Identificación | 5% | USB; versión; huella; ambigüedad; validación |
| F04 | Genealogía | 5% | Origen; forks; variantes; diferencias; trazabilidad |
| F05 | Inspector estático | 5% | Cabecera; hash; metadatos; límites; inválidos |
| F06 | Atlas de protocolos | 8% | Inventario; parsers; detección; integridad; desconocidos |
| F07 | Comunicaciones | 7% | Captura; filtros; tiempos; pérdidas; exportación |
| F08 | LCD | 7% | V1; V2; fm1-base; cobertura; rendimiento |
| F09 | Diagnóstico | 8% | Renovación; colas; congelación; recuperación; diagnóstico |
| F10 | Laboratorio virtual | 8% | Adaptadores; fixtures; ejecución; reproducibilidad; límites |
| F11 | Sesiones | 6% | Grabación; reproducción; comparación; simulación; integridad |
| F12 | Discovery Lab | 6% | Agrupación; campos; correlación; hipótesis; validación |
| F13 | Compatibilidad | 8% | Identidad; capacidades; evidencias; perfiles; intercambio |
| F14 | Integración transversal | 7% | Contrato v2; destinos; deduplicación; auditoría; integración |
| F15 | GUI | 4% | Tablet; móvil; navegación; fluidez; accesibilidad |
| F16 | Validación integral | 6% | Seguridad; JVM; Android; física; documentación |

Cada criterio requiere evidencia reproducible, revisión exacta y resultado. Peso igual dentro de cada fase; avance global ponderado solo tras acreditar criterios. Baseline pendiente, no asignar cero a desconocidos. F01 iniciada: CI push 46764713285 success para 64d2c3d; revisar jobs, inventario, dependencias y regresiones antes de cierre. F02: conectar prueba de persistencia al CI específico. Reutilizar base central, fm1-emu y Emulator/QA, fuentes fijadas en [evidencias](docs/RESEARCH_EVIDENCE.md); comprobar licencias. Compartir solo por CONTRACT v2 y revisión CHOA/CHOCOR. Informe al cierre de cada fase.

## Hoja de ruta histórica conservada

# Hoja de ruta

Instantánea 2026-12-01. No cambia prioridades ni permisos de desarrollo.

| Prioridad | Objetivo | Aceptación |
|---|---|---|
| 1 | Importación documental Android | APK nueva autorizada, importar proyección del índice real, cerrar/reabrir y comprobar restauración AtomicFile; entrada inválida conserva datos válidos. |
| 2 | Contrato ANALIZER → SCREEN | Identidad y versión exactas, resultado trazable, evidencia y límites; intercambio y deduplicación verificados, sin activar TX. |
| 3 | Diagnóstico Atlatl | Sesión física del propietario autorizada, correlación RX/TX/LCD, cancelación y retorno RX ONLY; no declarar causa de congelación sin evidencia. |
| 4 | Compatibilidad y genealogía | Revisar variantes originales/parcheadas, documentación de emisor y telemetría por revisión. |
| 5 | Calidad | Mantener fichas por compilación, errores, hashes, pruebas y límites. |

[Próximos pasos históricos](docs/NEXT_TASKS.md) · [Estado](docs/DEVELOPMENT_STATUS.md) · [Errores](KNOWN_ISSUES.md). No reactivar proyectos pausados ni publicar release sin autorización.
