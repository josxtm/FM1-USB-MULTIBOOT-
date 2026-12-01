# Arquitectura

ANALIZER es un proyecto Android independiente. No ejecuta el sintetizador ni programa el instrumento.

| Capa | Componentes | Responsabilidad |
|---|---|---|
| Android/Compose | MainActivity, Pages, Workbench | Ciclo de vida, navegación, importación/exportación, estados de UI. |
| Transporte/captura | Transport, CaptureEngine | Puertos, eventos, diario y sesión; RX ONLY inicial. |
| Núcleo Kotlin/JVM | Analyzer, Discovery, Midi, QueryGate | Interpretación, detección, límites y autorización del ensayo activo. |
| LCD | FrameBuffer, LatestFrame, MirrorPackets | Decodificación RGB565 y reproducción; origen SCREEN documentado. |
| Datos | Catalog, Firmware, Knowledge, DocumentaryKnowledge | Identidades, genealogía, referencias separadas de permisos. |
| Almacenamiento | Journal, OfflineCapture, AtomicFile en MainActivity | Capturas, sesiones y restauración documental. |
| Compatibilidad | SharedCompatibilityPanel, módulo shared/compatibility/android | Panel y almacén compartido presentes en código; validación extremo a extremo pendiente. |
| Herramientas | tools/import_practice_knowledge.py, synthetic_session.py, audit_sources.py | Proyección documental, fixtures y auditoría de fuentes fuera de APK. |

```mermaid
flowchart LR
  FM1[FM-1] --> RX[Captura RX]
  RX --> CORE[Análisis y decodificación]
  CORE --> JOURNAL[Sesión y evidencias]
  JOURNAL --> OFF[Reproducción offline]
  CORE --> COMP[Compatibilidad por firmware]
  COMP -. resultado verificado .-> SCREEN[FM1 SCREEN]
  KB[Base documental] --> IMPORT[Importador]
  IMPORT --> DOC[Referencias sin TX]
```

El ensayo activo pasa por QueryGate; la importación documental y los perfiles no habilitan comandos. [Seguridad](SECURITY.md) · [Protocolos](docs/PROTOCOL_SPECIFICATIONS.md) · [Fuentes](docs/RESEARCH_EVIDENCE.md).
