# FM1 Radar

Función de descubrimiento de **FM1 Knowledge Radar**, no producto ni agente independiente. Localiza fuentes, registra novedades de firmware y entrega evidencia trazable para que FM1 Knowledge contraste y clasifique. No determina compatibilidad física ni sustituye ANALIZER.

| Función | Alcance |
|---|---|
| Descubrimiento | Web, GitHub, notas de release, manuales, YouTube, foros y comunidades; disponibilidad de acceso según fuente. |
| Identificación | Autor, firmware, variante, versión/tag, fecha, revisión y URL; no fusionar por nombre. |
| Evidencia | Separar fuente localizada de fuente leída; conservar afirmación del autor y límites. |
| Catálogo auxiliar | Reutilizar la instantánea compartida; una petición diaria UTC como máximo según procedimiento vigente. |
| Entrega | Lotes no duplicados según CONTRACT v2 y hallazgos contrastables para Knowledge. |
| Continuidad | Registrar búsquedas fallidas y pendientes reales; recuperar resultado previo antes de repetir. |

## Estado acreditado en la auditoría del 01-12-2026
- Instantánea `catalogue/latest.json` del 30-11-2026: 355 entradas Hub y 154 externas (selección auxiliar, no censo de firmwares únicos ni cobertura documental). Ambos estados ok, lista de errores vacía. Blob `3e096d16f5d71dd3ed50437a31dbdb3a962b2661`.
- Último ciclo ordinario consultado: 01-12-2026 00:26 UTC. Informó revisión del contrato y cierre histórico SQ-80 único; no publicó lote nuevo ni recalculó cobertura. No acredita todas las fuentes externas disponibles.
- `catalogue/investigations.json` está vacío en esta revisión: no significa ausencia de lagunas o búsquedas fallidas.
- PR #104: sincronizador y catálogo correctos; no demuestra consulta externa nueva ni una entrega privada.

## Documentación
[Operación y arquitectura](OPERATION.md) · [Historial y validación](HISTORY.md) · [Errores y hoja de ruta](KNOWN_ISSUES.md) · [Catálogo auxiliar](../catalogue/README.md) · [Registro de investigaciones](../catalogue/INVESTIGATIONS.md) · [Contrato](../CONTRACT.md) · [Mantenimiento permanente](../DOCUMENTATION-MAINTENANCE.md).

La página HTML Radar conservada en este directorio es material auxiliar histórico. No crea otro módulo. La tarea compartida Knowledge Radar tiene frecuencia de cuatro horas según configuración consultada; no cambiarla ni generar una tarea nueva. No descargar ni instalar firmware. La consulta del catálogo y la preparación de lotes son actividades distintas.

[Revisión auditada](https://github.com/josxtm/FM1-USB-MULTIBOOT-/commit/e8c4839d1c6ecdc5089752c41171e9f6e894d856).

## Fuentes permanentes

[Directorio de fuentes — canales, webs, repositorios y comunidades](SOURCE-REGISTRY.md): recuperar en cada ciclo autorizado, revisar novedades según prioridad y restricciones de acceso, y registrar resultados en los inventarios existentes. Las nuevas fuentes aportadas por Jose se añaden al directorio sin crear automatizaciones adicionales.

## Inventario audiovisual

[YouTube FM1 Radar — inventario acumulativo](YOUTUBE-INVENTORY.md): búsquedas, referencias, prioridades y estados de verificación. Recuperar antes de cada nuevo ciclo autorizado y contrastar IDs, fechas y duplicados. No equivale a conocimiento validado ni modifica la programación.

### Extracción y control documental — 2026-12-04

- [Lote 001 — extracción inicial](YOUTUBE-TECHNICAL-EXTRACTION-2026-12-04.md).
- [Lote 002 — SLOOP, SHRUB y SAMPLA](YOUTUBE-TECHNICAL-EXTRACTION-002-2026-12-04.md).
- [Lote 003 — ProClipper y cola pendiente](YOUTUBE-TECHNICAL-EXTRACTION-003-2026-12-04.md).
- [Auditoría documental y directiva lingüística](YOUTUBE-DOCUMENTATION-AUDIT-2026-12-04.md): 102 IDs, 28 revisados (21 técnicos, 5 parciales, 2 sin subtítulos), 74 pendientes. Las correcciones de la auditoría prevalecen sobre interpretaciones de los lotes históricos; material de investigación pendiente de contraste y promoción conforme al contrato.

### Directiva obligatoria de idioma — aclaración del usuario

El idioma de los vídeos, subtítulos y demás fuentes originales es indiferente: investigar en cualquier idioma sin excluir fuentes por esa razón. Toda documentación elaborada, almacenada para consulta y entregada al usuario o a los módulos debe traducirse al castellano: títulos descriptivos, apuntes, transcripciones elaboradas, tutoriales, procedimientos, glosarios, fichas, explicaciones e informes. El inglés solo es un recurso excepcional y provisional cuando sea materialmente imposible traducir un fragmento; registrar la limitación y conservarlo pendiente de traducción. No exigir subtítulos en español o inglés para procesar un vídeo: utilizar cualquier pista disponible y traducir su contenido. Conservar URL, identificadores, idioma de origen y nombres exactos de controles o código como metadatos técnicos, acompañados de explicación en castellano. Si no se puede recuperar contenido o traducirlo con fiabilidad, conservar la referencia y registrar el bloqueo en castellano, sin descartar el hallazgo. Aplicar también a la documentación existente cuando se revise. Véase la [directiva y auditoría](YOUTUBE-DOCUMENTATION-AUDIT-2026-12-04.md).
