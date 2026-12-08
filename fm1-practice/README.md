# FM1 PRACTICE !!

**Aprende, experimenta y crea con M-VAVE FM-1.**

Biblioteca y entorno de aprendizaje musical en español, diseñado para trabajar offline desde un navegador. Entrega privada en ZIP versionado con un único HTML autónomo; tablet Android en horizontal como dispositivo prioritario.

[Instalación](docs/INSTALLATION.md) · [Guía de usuario](docs/USER_GUIDE.md) · [Historial](CHANGELOG.md) · [Errores y límites](KNOWN_ISSUES.md) · [Plan de desarrollo](ROADMAP.md)

## Funciones principales

| Área | Finalidad |
|---|---|
| Aprender | Conceptos de síntesis, MIDI, secuencias, escalas, acordes y glosario. |
| Firmwares | Fichas, características, versiones, fuentes, manuales y tutoriales. |
| Practicar | Ejercicios guiados, laboratorios sonoros, secuenciador y herramientas didácticas. |
| Producir | Rutas y ejercicios para crear patrones y música; estilos electrónicos como etiquetas justificadas, no estadísticas de popularidad. |
| Biblioteca offline | Navegación local, contenido y recursos autorizados; los enlaces externos son opcionales y necesitan red. |
| Conocimiento | Consume el índice específico PRACTICE de la base central; no sustituye al módulo ANALIZER. |

Las funciones reflejan el alcance del producto y antecedentes registrados, no una prueba independiente de todas ellas en la última entrega.

## Versiones y estado

| Referencia | Estado de evidencia |
|---|---|
| v0.9.1 (28-11-2026) | Inventario histórico conservado en [registro de entregas](docs/releases/README.md). |
| v1.3.0-RC35–RC37 | Últimas versiones privadas registradas en el README anterior: normalización visual, compactación y documentación. RC37 comunicada; integridad ZIP y sintaxis JS comunicadas, no revalidadas aquí. |
| RC17 | Último ciclo de producción consultado, 01-12-2026 00:59 UTC, informó acceso a una referencia RC17; no produjo RC18. No sustituir RC37 por una versión anterior ni afirmar que RC17 es el maestro vigente. |
| v2.0.0 FINAL | Objetivo, no entrega certificada. |

**Maestro privado vigente: pendiente de reconciliar.** Esta revisión no ha recuperado ni validado los bytes del ZIP RC37. No generar una entrega desde un maestro antiguo por conveniencia. El historial conserva ambas observaciones y sus diferentes niveles de evidencia.

## Primeros pasos

1. Obtén el ZIP privado autorizado y verifica el manifiesto/hash cuando exista.
2. Descomprime y abre el HTML de la misma versión en el navegador; permite audio tras una interacción explícita si el navegador lo requiere.
3. Selecciona Aprender, Firmwares, Practicar o Producir. Usa la guía y las prácticas de la versión disponible.
4. Si el navegador no permite acceso local o falla el audio, consulta [resolución de problemas](docs/TROUBLESHOOTING.md).

## Documentación

| Usuarios | Desarrollo |
|---|---|
| [Guía de instalación](docs/INSTALLATION.md) | [Arquitectura](ARCHITECTURE.md) |
| [Manual de usuario](docs/USER_GUIDE.md) | [Producción y empaquetado](docs/BUILD.md) |
| [Errores](KNOWN_ISSUES.md) | [Pruebas](docs/TESTING.md) |
| [Historial](CHANGELOG.md) | [Registro de entregas](docs/releases/README.md) |
| [Plan](ROADMAP.md) | [AUTO-RESOLVED](docs/AUTO-RESOLVED.md) |
| [Seguridad y privacidad](SECURITY.md) | [Mantenimiento documental](docs/DOCUMENTATION.md) |

## Repositorio y responsabilidades

La rama `docs/fm1-practice` contiene documentación, scripts e infraestructura; no el código completo del maestro privado. [Base central](knowledge-base/README.md) · [Contrato v2](knowledge-base/CONTRACT.md) · [Responsabilidades](knowledge-base/MODULE-RESPONSIBILITIES.md).

Radar descubre fuentes, Knowledge contrasta y clasifica, PRACTICE transforma evidencias en aprendizaje, CHOA audita y CHOCOR coordina. No duplicar investigaciones ni presentar una recepción de índice como incorporación privada.

No subir ZIP maestro ni recursos de terceros sin licencia, no generar APK sin autorización literal GENERAAPK, no modificar firmware, bootloader ni otros productos. No fusionar a main por conveniencia.

[Instantánea auditada](https://github.com/josxtm/FM1-USB-MULTIBOOT-/commit/3740c9b86ffd1795bd4677e422f336dd504c94e9) · [Historial previo del README](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/3740c9b86ffd1795bd4677e422f336dd504c94e9/fm1-practice/README.md).

## Arquitectura común FM1 UNIVERSE

Consultar [mapa maestro](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/main/FM1-UNIVERSE.json) y [documentación](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/main/FM1-UNIVERSE.md) de `main` integrado antes de trabajar o representar relaciones. Fijar SHA, preservar IDs y etiquetar como obsoleta cualquier copia que no pueda actualizarse. No sustituir contratos técnicos, permisos, estados, telemetría ni aristas operativas de AUTO-RESOLVED. No reactivar módulos ni ampliar alcance por esta referencia.
