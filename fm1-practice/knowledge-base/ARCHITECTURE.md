# Arquitectura de la base de conocimiento central

La base central es la memoria verificable de MWAVE-FM1. Conserva conocimiento reutilizable, evidencias y procedencia. No es el maestro privado de PRACTICE, ni un ejecutor remoto de aplicaciones.

~~~mermaid
flowchart LR
  R[Radar y Knowledge] --> B[Lotes inmutables]
  M[Resultados reutilizables de módulos] --> B
  B --> V[Validación y consolidación]
  V --> I[Índices separados]
  I --> P[PRACTICE]
  I --> A[ANALIZER]
  V --> Q[CHOA: auditoría]
  Q --> C[CHOCOR: dependencias]
  C -. coordinación real .-> M
~~~

El diagrama declara relaciones de responsabilidad; no certifica entregas ni tráfico. SCREEN consulta compatibilidad producida por ANALIZER.

| Componente | Responsabilidad |
|---|---|
| `batches/` | Datos y fuentes versionados; conservar originales y aportaciones históricas. |
| `project-registry.json`, `module-registry.json` | Inventario fijado, capacidades, destinos y dependencias. |
| `legacy-routing.json` | Excepciones históricas explícitas; no generalizarlas. |
| `build.py`, `cho/` | Validar, normalizar, consolidar y enrutar conforme a [CONTRACT v2](CONTRACT.md). |
| `sync_audit.py` | Reconstruir y comparar índices, revisar dependencias, referencias, integración y ZIP. |
| `cho/index_fingerprints.py` | Huella canónica completa para detectar cambios; huellas parciales diagnósticas. |
| `choa_baseline.py` | Recuperar línea base exacta por SHA de ejecución push satisfactoria, comprobando identidad y digest; alternativa de inventario completo si falla. |
| `coverage.py` | Cobertura sobre instantánea e índice concretos, no cobertura global. |
| `coordination/` | Solicitudes, respuestas, tareas y evidencias persistentes. |
| Actions | Generar paquete versionado, informes y artefactos; sincronizador de solo lectura respecto a Git. |

## Separación de salidas

| Archivo generado | Alcance |
|---|---|
| all-index.json | Índice global con destinos y conflictos. |
| practice-index.json | PRACTICE y shared. |
| knowledge-index.json | Alias de PRACTICE para consumidores históricos. |
| analyzer-index.json | ANALIZER y shared; no importar el índice global como sustituto. |
| index-fingerprints.json | SHA-256 de bytes y JSON canónico, conteos y huellas por sección, metadatos y commit. |
| conflict-report.json / .md | Variantes en conflicto y precedencia; no prueba de verdad. |
| sync-audit.json / .md | Estado, conteos, errores, avisos y procedencia. |

El paquete KB de Actions puede contener varios archivos: **no es el ZIP privado de un único HTML** de PRACTICE. Los índices, huellas e informes son salidas generadas, no fuentes editables. La precedencia y el alcance de shared se rigen por el contrato. Véase [arquitectura CHO](CHO-V2-ARCHITECTURE.md), [operación](OPERATION.md) y [mantenimiento](DOCUMENTATION-MAINTENANCE.md).
