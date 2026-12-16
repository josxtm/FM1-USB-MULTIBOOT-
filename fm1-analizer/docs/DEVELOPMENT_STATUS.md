# Estado de desarrollo

Instantánea 2026-12-01, [código auditado](https://github.com/josxtm/FM1-USB-MULTIBOOT-/commit/db8e1767f806ba05e3a32df27f813e244606d5d9).

| Área | Estado |
|---|---|
| Base Android | Kotlin/JVM, Compose, JDK 17 y SDK 35. |
| Captura y protocolos | RX ONLY inicial, V1/V2/fm1-base, diagnóstico y ensayo limitado Atlatl con consentimiento. |
| Distribución | [004](builds/004.md), última APK completa localizada. |
| CI reciente | [46540521543](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46540521543) PASS: 12 pruebas, índice real de 10 entradas y Android correcto; APK/emulador omitidos. |
| Conocimiento | Importador incremental integrado (#80); persistencia Android implementada en código, falta ensayo real tras reinicio. |
| Compatibilidad | ANALIZER evalúa firmware/protocolo; panel compartido existente, intercambio extremo a extremo pendiente. |
| Física | No acreditada en ANALIZER; captura física de SCREEN no la sustituye. |
| AUTO-RESOLVED | [Procedimiento local](AUTO-RESOLVED.md), certificación ordinaria separada. |

[Validaciones posteriores](builds/documentary-validation.md) · [Roadmap](../ROADMAP.md) · [Errores](../KNOWN_ISSUES.md).
