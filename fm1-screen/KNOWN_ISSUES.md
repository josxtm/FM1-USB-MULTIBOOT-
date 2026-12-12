# Errores conocidos y limitaciones

Registro de incidencias verificado el 1 de diciembre de 2026. **Abierto** significa que falta evidencia de resolución en el alcance indicado; **histórico** no implica que el fallo siga presente.

| ID | Estado | Compilación / síntoma | Evidencia y seguimiento |
|---|---|---|---|
| SCREEN-001 | Corregido por software, #92 | Revisión posterior de 031: CI móvil y tablet no localiza Abrir configuración. | [Issue #90](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/90) · [CI 46274438571](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46274438571). La corrección de idioma inicial pasó [CI 46551044662](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46551044662) en ambos emuladores en-US; prueba física pendiente. |
| SCREEN-002 | Pendiente de prueba física | 016, SKIFF Atlatl 1.2.5: Clock sin imagen; visor externo se congelaba a ~5 s. 017/018 recibieron LCD según propietario. | [Fase 3](docs/FASE-3-COMUNICACIONES.md), [latencia](docs/FASE-4-LATENCIA.md). No extrapolar a 031 ni declarar eliminado el fallo físico. |
| SCREEN-003 | Histórico, guion corregido | 013/014: fallo al localizar DEMO en móvil; 015 documenta ambas pruebas satisfactorias. | [Changelog](CHANGELOG.md). Evidencia de documentos históricos. |
| SCREEN-004 | Histórico, revalidado | 029: guion Android multilínea y panel 028 abierto durante comparación móvil; corrección de guion y revalidación. | [Informe 029](docs/INFORME-FINAL-COMP029.md) · [CI 46192160336](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46192160336). |
| SCREEN-005 | Limitación de distribución | APK debug con certificado diferente entre compilaciones; Android puede impedir actualización directa. | [Ficha 031](docs/builds/031.md), [Instalación](docs/INSTALLATION.md). Exportar datos antes de cambiar firma. |
| SCREEN-006 | Limitación técnica | LCD por Bulk no acreditado en las fuentes inspeccionadas; BLE y telemetría dependen del emisor. | [Protocolos](PROTOCOLS.md) · [Compatibilidad](FIRMWARE-COMPATIBILITY.md). |
| SCREEN-007 | Investigación host-only | FELUCCA LIVE reconstruye los parámetros de la pista seleccionada y los globales en una vista virtual. La navegación y la pantalla físicas siguen sin acreditarse. | [BRIDGE-01, límites y pruebas](docs/FELUCCA-BRIDGE-01.md) |
| SCREEN-008 | Corregido en laboratorio, pendiente de nueva auditoría | En la [PR #202](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/202#issuecomment-7640236368) se aceptaban DUMPs obsoletos y de otra pista. FL sin fuente independiente sigue sin acreditar sincronización en vivo. | [BRIDGE-02, contrato y regresiones](docs/FELUCCA-BRIDGE-02.md) |

No abrir issues duplicadas para síntomas históricos ni cerrar una incidencia solo por éxito de compilación. Registrar correcciones con SHA, CI y prueba aplicable en CHANGELOG y ficha de compilación.
