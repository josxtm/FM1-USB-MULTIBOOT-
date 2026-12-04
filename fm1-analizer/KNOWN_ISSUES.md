# Incidencias y limitaciones

Auditoría 2026-12-01. No confundir un antecedente corregido con un fallo actual ni una prueba pendiente con una regresión demostrada.

| ID | Estado | Síntoma / alcance | Evidencia |
|---|---|---|---|
| AN-001 | Histórico, corregido | Preparación SDK solicitaba paquete retirado tools | [CI 46190701407](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46190701407), [informe](docs/TEST_REPORT.md). |
| AN-002 | Histórico, corregido | sdkmanager ausente en PATH; preparación SDK revisada | [CI 46191337418](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46191337418), éxito posterior 004. |
| AN-003 | Histórico, alternativa validada | Emulador local sin KVM agotó tiempo de arranque | [Informe 004](docs/builds/004.md): emuladores GitHub correctos. |
| AN-004 | Histórico, corregido | YAML duplicado #80 impedía CI | [PR #80](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/80) · [CI 46540105903](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46540105903). |
| AN-005 | Pendiente de prueba física | Congelación Atlatl observada en visor de referencia; hipótesis de renovación/cola/cobertura | [Protocolos](docs/PROTOCOL_SPECIFICATIONS.md); no atribuir causa definitiva ni resolución a ANALIZER. |
| AN-006 | Pendiente de integración | Persistencia Android del índice real y contrato SCREEN no acreditados por CI reciente | [Validaciones](docs/builds/documentary-validation.md) · [Roadmap](ROADMAP.md). |
| AN-007 | Limitación | Firma debug de runner puede diferir en actualizaciones | [Instalación](docs/INSTALLATION.md). |

No se crean issues duplicadas para antecedentes resueltos. Cuando exista una nueva regresión verificable, buscar primero una issue existente y registrar entorno, versión, commit, resultado y evidencia. Cerrar solo con prueba aplicable.
