# Validaciones documentales posteriores a comp004

**No constituyen nuevas distribuciones APK.** Fuente de referencia integrada: [db8e176](https://github.com/josxtm/FM1-USB-MULTIBOOT-/commit/db8e1767f806ba05e3a32df27f813e244606d5d9), PR #80 fusionada en la rama ANALIZER.

| Revisión/run | Pruebas y alcance |
|---|---|
| [46328717290](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46328717290), [46328711784](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46328711784) | Informe histórico: regresión documental, fixtures y código correctos, sin APK. |
| [46345792720](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46345792720) | Índice consolidado real, fixtures y código correctos. Build 141607648170; APK y emulador omitidos. |
| [46540105903](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46540105903), head fa50983 | 12 pruebas Python PASS (0,016 s), 10 registros updated/unchanged; BUILD SUCCESSFUL, Android/Kotlin/lint PASS. Build 142276248641; APK/emulador omitidos. |
| [46540521543](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46540521543), PR #28 en revisión integrada | 12 pruebas Python PASS (0,024 s), 10 registros updated/unchanged; BUILD SUCCESSFUL, Android/Kotlin/lint PASS. Build 142277677235; APK/emulador omitidos. |

Los dos últimos runs fueron inspeccionados por logs y pasos. [Artefacto de validación #80](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46540105903/artifacts/15436196455) · [Validación integrada](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46540521543/artifacts/15436811111). No son APK.

## Cambios y corrección

- Importador valida contrato v2, destino, conflictos, fuentes y opcionalmente manifiesto de huellas; fuerza TX/físico desactivados.
- Escritura atómica por archivo y detección de contenido idéntico. Cinco pruebas nuevas de regresión; la proyección todavía se ejecuta en cada ciclo, no se mide ahorro de CPU.
- El YAML de #80 contenía un bloque duplicado y una línea truncada. [Corrección fa50983](https://github.com/josxtm/FM1-USB-MULTIBOOT-/commit/fa50983d7ba5b9bc70df3240cd40ca703bb5c339); los dos CI posteriores son satisfactorios.
- El código Android incluye restauración y escritura mediante AtomicFile; falta prueba de persistencia del índice real instalado.

## Pendientes

El CI real no usa la opción --manifest, que sí tiene prueba de fixture. No se garantiza exclusión entre escritores concurrentes. APK nueva, restauración Android, integración ANALIZER→SCREEN y prueba física no acreditadas. [Informe transversal original](../IMPLEMENTACION-TRANSVERSAL-006.md) · [Roadmap](../../ROADMAP.md).
