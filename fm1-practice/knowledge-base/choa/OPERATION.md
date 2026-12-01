# Arquitectura y operación de CHOA

## Flujo y responsabilidades

~~~mermaid
flowchart LR
  B[Lotes y registros] --> A[Auditoría completa]
  I[Índices y referencias] --> A
  A --> H[Handoff CHOA]
  P[Línea base verificada] --> D[Delta de hallazgos]
  H --> D
  H --> C[CHOCOR]
  D --> C
~~~

El diagrama es una arquitectura lógica, no telemetría observada. La auditoría completa es obligatoria; la comparación incremental ayuda a priorizar y no la sustituye.

| Componente | Responsabilidad |
|---|---|
| [sync_audit.py](../sync_audit.py) | Reconstrucción de datos, verificación de índices, dependencias, referencias, integración y ZIP. |
| [validator.py](../cho/validator.py) | Reglas de módulos, destinos, evidencia, dependencias y referencias. |
| [handoff.py](../cho/handoff.py) | Hallazgos conflict, unassigned y dependency_blocked; IDs estables derivados de tipo, módulo e identidad. |
| [delta.py](../cho/delta.py) | Comparación de handoffs completos por ID y hash de contenido normalizado. |
| [choa_baseline.py](../choa_baseline.py) | Recuperación de baseline exacta mediante API de Actions y validación de artefacto. |

## Ciclo operativo

1. Fijar revisión auditada, inventario y referencias; consultar contrato y auditoría anterior.
2. Validar entradas y registros. Reconstruir índices y comparar las salidas, verificar referencias de integración y paquete.
3. Publicar sync-audit JSON/MD y los informes existentes. Los errores invalidan la auditoría; los avisos requieren revisión, no borrado de datos.
4. Generar choa-chocor-handoff.json y .md. Cada finding conserva identidad, módulo, evidencia y objetivo. Si ya hay tarea registrada, enlazarla. Si no hay tarea y existe una sola solicitud activa candidata, producir propuesta; no equivale a aceptación o despacho.
5. Recuperar baseline correspondiente al SHA base, si existe. El recuperador exige workflow, rama, evento push, SHA y éxito exactos, identidad de artefacto, digest, límites de tamaño y source_commit del handoff. No reutilizar un archivo sobrante.
6. Publicar choa-findings-delta.json y .md; si la baseline no es válida, conservar inventario completo y motivo. Un hallazgo no observado no se cierra automáticamente.
7. CHOCOR revisa propuestas y dependencias. El propietario conserva autoridad de ejecución. Registrar novedades, limitaciones y próxima prioridad en el informe ordinario.

## Reproducción de auditoría

En copia autorizada de la revisión exacta, con Python 3.12 y las referencias Git requeridas disponibles, seguir [operación central](../OPERATION.md). Para una validación de entradas desde raíz:

~~~sh
python3 fm1-practice/knowledge-base/sync_audit.py --out /tmp/choa-check --validate-only
~~~

La auditoría completa requiere índices generados y referencias fijadas. El [workflow de sincronización](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/workflows/fm1-practice-knowledge.yml) contiene el procedimiento real, incluida recuperación opcional de baseline. No lanzar otro workflow para documentar.

El motor no modifica lotes ni código de otros productos, no certifica comportamiento físico y no convierte propuestas en tareas aceptadas. [Criterios](TESTING.md) · [Historial](HISTORY.md).
