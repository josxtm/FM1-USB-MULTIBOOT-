# Estado de descubrimiento y verificación

Revisión: 2026-11-29. Este documento registra evidencia de repositorio; no es un informe de QA ni de ejecución física.

| Proyecto | Evidencia | Alcance / pendiente |
|---|---|---|
| FM1 PRACTICE !! | documentation_verified | Biblia y aprendizaje offline; el ZIP maestro privado no está publicado. |
| FM1 ANALIZER !! | source_verified | APK Android de análisis, protocolos y diagnóstico. |
| FM1 SCREEN !! | source_verified | APK Android de visualización de pantalla; compatibilidad física por firmware pendiente de inventario validado. |
| FM1 WIFI !! | documentation_verified | Lote de investigación Wi-Fi nativo dirigido a ANALYZER. La PR #40 está abierta al registrar esta referencia. Activación física propia pendiente. |
| FM1 MULTIBOOT OS | source_verified | Investigación y prototipos de multiboot; no certifica instalación física segura. |
| FM1 MANAGER TO USB | source_verified | Gestión Android de firmwares y experimentos de transporte. |
| FM1 ZERO W | source_verified | Variante Raspberry Pi Zero y control desde Android; arranque y conectividad físicos no certificados. |
| CHO — CHOA y CHOCOR | merged_verified | CHOA audita el conocimiento. CHOCOR coordina solicitudes, respuestas y tareas de los proyectos. Comparten hallazgos y propuestas mediante GitHub. |
| Base de conocimiento centralizada | documentation_verified | Contrato v2, lotes, índices y auditoría; fuente común. |
| FM1 Knowledge Radar | documented_workflow | Flujo de aportaciones documentales descrito en la base; no certifica una automatización externa. |
| FM1 Firmware Radar | documentation_verified | Catálogo y versiones; no equivale a manuales completos. |
| Compatibilidad SCREEN / ANALIZER | source_verified | Rama de sincronización de compatibilidad; estado operativo no certificado. |
| FM1 Emulator / QA | documentation_verified | Documentación y flujo QA; no sustituye pruebas físicas. |

## Criterios
- source_verified: se localizaron archivos de código o scripts en la rama, no implica compilación ni ejecución correcta.
- documentation_verified: documentación o infraestructura localizada.
- merged_verified: PR de infraestructura confirmada como fusionada en su rama destino.
- documented_workflow: proceso descrito, ejecución externa no comprobada.
- research_unverified: investigación identificada, implementación no localizada.

Pendiente general: auditar releases/APK, últimos workflows de producto y matriz de pruebas físicas por firmware. No se han auditado tableros GitHub Projects. El inventario no reemplaza estados técnicos propios de cada rama.
