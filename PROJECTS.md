# Inventario central de proyectos

Fuente estructurada: [PROJECTS.json](PROJECTS.json). Cada fila representa un producto, servicio transversal o investigación; no una afirmación de que exista un tablero de GitHub Projects.

| Proyecto / servicio | Rama y entrada | Evidencia | Alcance |
|---|---|---|---|
| FM1 PRACTICE !! | [docs/fm1-practice](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/docs/fm1-practice/fm1-practice/README.md) | `documentation_verified` | Biblia y aprendizaje offline; el ZIP maestro privado no está publicado. |
| FM1 ANALIZER !! | [feat/fm1-analizer-android](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/feat/fm1-analizer-android/fm1-analizer/README.md) | `source_verified` | APK Android de análisis, protocolos y diagnóstico. |
| FM1 SCREEN !! | [feat/fm1-screen-android](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/feat/fm1-screen-android/fm1-screen/README.md) | `source_verified` | APK Android de visualización de pantalla; compatibilidad física por firmware pendiente de inventario validado. |
| FM1 WIFI !! | [fm1-wifi-connectivity-20261129](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/fm1-wifi-connectivity-20261129/fm1-practice/knowledge-base/batches/2026-11-29-connectivity-wifi-v0.1.0.json) · [PR #40](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/40) | `documentation_verified` | Lote de investigación Wi-Fi nativo dirigido a ANALYZER. La PR #40 está abierta al registrar esta referencia. Activación física propia pendiente. |
| FM1 MULTIBOOT OS | [feat/fm1-autonomous-flash-multiboot-5x2r](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/feat/fm1-autonomous-flash-multiboot-5x2r/README.md) | `source_verified` | Investigación y prototipos de multiboot; no certifica instalación física segura. |
| FM1 MANAGER TO USB | [feat/android-fm1-manager-to-usb](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/feat/android-fm1-manager-to-usb/android/README.md) | `source_verified` | Gestión Android de firmwares y experimentos de transporte. |
| FM1 ZERO W | [zero-w-android](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/zero-w-android/zero-w-android/GUION.md) | `source_verified` | Variante Raspberry Pi Zero y control desde Android; arranque y conectividad físicos no certificados. |
| CHO — CHOA y CHOCOR | [docs/fm1-practice](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/docs/fm1-practice/fm1-practice/knowledge-base/README.md) | `merged_verified` | CHOA audita el conocimiento. CHOCOR coordina solicitudes, respuestas y tareas de los proyectos. Comparten hallazgos y propuestas mediante GitHub. |
| Base de conocimiento centralizada | [docs/fm1-practice](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/docs/fm1-practice/fm1-practice/knowledge-base/CONTRACT.md) | `documentation_verified` | Contrato v2, lotes, índices y auditoría; fuente común. |
| FM1 Knowledge Radar | [docs/fm1-practice](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/docs/fm1-practice/fm1-practice/knowledge-base/README.md) | `documented_workflow` | Flujo de aportaciones documentales descrito en la base; no certifica una automatización externa. |
| FM1 Firmware Radar | [docs/fm1-practice](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/docs/fm1-practice/fm1-practice/knowledge-base/catalogue/README.md) | `documentation_verified` | Catálogo y versiones; no equivale a manuales completos. |
| Compatibilidad SCREEN / ANALIZER | [feat/fm1-compatibility-sync](https://github.com/josxtm/FM1-USB-MULTIBOOT-/tree/feat/fm1-compatibility-sync) | `source_verified` | Rama de sincronización de compatibilidad; estado operativo no certificado. |
| FM1 Emulator / QA | [docs/fm1-practice](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/docs/fm1-practice/fm1-practice/knowledge-base/emulator/README.md) | `documentation_verified` | Documentación y flujo QA; no sustituye pruebas físicas. |

## Ramas observadas durante el inventario

- `docs/ecosystem-project-registry`
- `docs/fm1-practice`
- `docs/fm1-practice-visual-v083`
- `docs/fm1-research-20261129-a`
- `feat/android-fm1-manager-to-usb`
- `feat/android-ram-loader`
- `feat/android-sd-catalog`
- `feat/fm1-5y-selector-sd-feasibility`
- `feat/fm1-5z-native-selector-sdboot`
- `feat/fm1-6a-rom-hardware-diagnostics`
- `feat/fm1-6b-hardware-preflight`
- `feat/fm1-6c-strict-rom-transport`
- `feat/fm1-6d-sd-card-package`
- `feat/fm1-analizer-android`
- `feat/fm1-autonomous-flash-multiboot-5x2r`
- `feat/fm1-compatibility-sync`
- `feat/fm1-coverflow-architecture`
- `feat/fm1-coverflow-prototype`
- `feat/fm1-knowledge-sync-agent`
- `feat/fm1-manager-details-pane-redesign`
- `feat/fm1-manager-v1-1-updates-progress-ui`
- `feat/fm1-screen-android`
- `feat/fm1-sd-readonly-catalog`
- `feat/fm1-usbc-msc-readonly-explorer`
- `feat/fm1-usbc-multiphase-host-fat32-final-prep`
- `feat/fm1-usbc-phases-6-8-disconnect-diagnostics`
- `feat/fm1-usbc-ram-loader-hardware-test`
- `feat/mboot24-midi-ram-android`
- `feat/modular-fm1-knowledge-sync`
- `feat/route-practice-legacy-knowledge`
- `feat/usb-host-sd-diagnostics`
- `fix/fm1-manager-flat-library-availability`
- `fm1-compatibility-data`
- `fm1-emulator-qa-runner-fix`
- `fm1-practice-coverage-v050`
- `fm1-practice-docs-v060`
- `fm1-practice-emulator-qa-v010`
- `fm1-practice-integrator-v2`
- `fm1-practice-knowledge-base-v1`
- `fm1-practice-pipeline-v2`
- `fm1-wifi-connectivity-20261129`
- `goose/fase3b-4a-preflight`
- `main`
- `test/fm1-manager-integral-validation`
- `zero-w-android`

Las ramas auxiliares, históricas y de pruebas no son automáticamente productos nuevos. El workflow de inventario genera un informe actualizado de ramas y discrepancias; los cambios semánticos al registro requieren revisión mediante PR.
