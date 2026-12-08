# FM1 ANALIZER !!

**Laboratorio Android de análisis MIDI, LCD y compatibilidad del M-VAVE FM-1.**

Android 10+ · Kotlin/JVM + Jetpack Compose · GNU GPL v3 · Captura RX ONLY por defecto.

Investiga comunicaciones, decodifica imágenes RGB565 de 240 × 240, analiza sesiones y genera evidencias por firmware y versión. No es un programador de firmware ni sustituye el visor SCREEN.

[Instalación](docs/INSTALLATION.md) · [Manual](docs/USER_GUIDE.md) · [Protocolos](docs/PROTOCOL_SPECIFICATIONS.md) · [Cambios](CHANGELOG.md) · [Errores](KNOWN_ISSUES.md) · [Compilaciones](docs/builds/README.md)

## Estado y descargas

| Revisión | Estado acreditado | Evidencia |
|---|---|---|
| v1.0 comp004 | APK, JVM, lint, teléfono y tablet Android 16 validados con datos sintéticos | [Ficha](docs/builds/004.md) · [Distribución](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46191647622/artifacts/15282431069) |
| Código posterior, db8e176 | Importador documental idempotente/atómico integrado; 12 pruebas Python, índice real de 10 registros, core, compilación Kotlin y lint correctos | [Validaciones](docs/builds/documentary-validation.md) · [CI](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46540521543) |
| APK posterior a 004 | No acreditada en esta auditoría; CI reciente omitió ensamblado y emulador | [Plan](ROADMAP.md) |

Instantánea documental de 2026-12-01, [código auditado](https://github.com/josxtm/FM1-USB-MULTIBOOT-/commit/db8e1767f806ba05e3a32df27f813e244606d5d9). Los artefactos Actions pueden caducar. No confundir CI de código con distribución instalable ni prueba física.

## Funciones principales

| Área | Función |
|---|---|
| Conexión | Inspección USB y MIDI USB/BLE, captura pasiva. |
| Discovery Lab | Identidad, familia de tramas, cobertura, pérdidas y discontinuidades. |
| LCD | Recepción V1/V2/fm1-base, RGB565, reproducción y comparación offline. |
| Ensayo controlado | Exclusivamente candidato Atlatl USB autorizado, ventana y recuperación acotadas por QueryGate. |
| Firmware | Inspección de archivos, catálogo, genealogía y variantes. |
| Sesiones | Diario, importación de ZIP/FMA1/SysEx/MIDI y exportación de evidencias. |
| Conocimiento | Referencias documentales separadas del catálogo operativo; importación validada, sin autoridad TX. |
| Compatibilidad | Evaluación por firmware/protocolo; perfil declarativo y CSV para SCREEN; panel compartido existente en código, integración extremo a extremo pendiente. |

## Inicio rápido

1. Instala la APK de referencia siguiendo [instalación](docs/INSTALLATION.md).
2. Cierra SCREEN si ocupa el puerto. Conecta el FM-1 arrancado normalmente y selecciona el puerto en Conexión.
3. Mantén RX ONLY. Abre Discovery Lab para examinar las observaciones.
4. Si necesitas trabajar sin instrumento, importa una sesión de prueba y usa Reproducir.
5. Sella y exporta la captura o el informe. Consulta el [manual](docs/USER_GUIDE.md) y el [plan físico](docs/TEST_REPORT.md) antes de un ensayo activo.

## Documentación

| Usuarios e investigación | Desarrollo |
|---|---|
| [Manual](docs/USER_GUIDE.md) · [Instalación](docs/INSTALLATION.md) | [Arquitectura](ARCHITECTURE.md) · [Compilación](docs/BUILD.md) |
| [Protocolos](docs/PROTOCOL_SPECIFICATIONS.md) · [Genealogía](docs/FIRMWARE_LINEAGE.md) | [Pruebas](docs/TESTING.md) · [Informes históricos](docs/TEST_REPORT.md) |
| [Fuentes y atribuciones](docs/RESEARCH_EVIDENCE.md) | [Historial](docs/builds/README.md) · [Changelog](CHANGELOG.md) |
| [Seguridad](SECURITY.md) · [Diagnóstico](docs/TROUBLESHOOTING.md) | [Estado](docs/DEVELOPMENT_STATUS.md) · [Roadmap](ROADMAP.md) |
| [Conocimiento documental](docs/IMPLEMENTACION-TRANSVERSAL-006.md) | [AUTO-RESOLVED](docs/AUTO-RESOLVED.md) · [Mantenimiento](docs/DOCUMENTATION.md) |

ANALIZER es responsable de compatibilidad por firmware/protocolo; SCREEN consume resultados. CHOA audita conocimiento y CHOCOR coordina dependencias. RX ONLY es el estado inicial, no una autorización TX general. No modificar firmware, bootloader o hardware.

Rama `feat/fm1-analizer-android` · [PR #28](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/28) · [Actions](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/workflows/fm1-analizer-android.yml) · [Licencia](LICENSE).

## Arquitectura común FM1 UNIVERSE

Consultar [mapa maestro](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/main/FM1-UNIVERSE.json) y [documentación](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/main/FM1-UNIVERSE.md) de `main` integrado antes de trabajar o representar relaciones. Fijar SHA, preservar IDs y etiquetar como obsoleta cualquier copia que no pueda actualizarse. No sustituir contratos técnicos, permisos, estados, telemetría ni aristas operativas de AUTO-RESOLVED. No reactivar módulos ni ampliar alcance por esta referencia.
