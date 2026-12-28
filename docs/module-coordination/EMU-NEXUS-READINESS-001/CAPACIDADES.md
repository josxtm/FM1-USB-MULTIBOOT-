# EMULATOR LAB · Ficha de capacidades R1

EMU-NEXUS-READINESS-001 · [Índice de evidencias y registro GitHub](README.md) · Revisión documental pendiente de aceptación.

**Decisión de uso.** STOCK 0.6.0 activo como referencia. CUSTOM 0.6.1 en standby. Según la [resolución de independencia](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/276#issuecomment-8068439241), NEXUS y E05 siguen independientes hasta integración explícita. La captura puntual no depende de sus servicios, colas ni RPC. Esta ficha describe antecedentes y no define una interfaz ni concede permisos.

## F03 · Qué se puede acreditar

| Nivel | Capacidad y evidencia | Frontera |
|---|---|---|
| Acreditada | [Piloto Felucca 1.8.4](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/276#issuecomment-8073311946) con arranque nativo público sin eventos y recibo verificado | Una captura bajo condiciones fijadas. Sin servicio universal o privado |
| Acreditada | [Melodee 1.6.1 R4](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/276#issuecomment-8076525086) con navegación diferencial, paridad PPM/PNG y conservación de R3 | Sólo recorridos recuperados y marcas verificadas |
| Acreditada | [004 R1](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/276#issuecomment-8080596183) con seis arranques y 17 rutas, LCD RGB 240 × 240 | Los HTML, overlays y QA offline son trabajo posterior de STUDIO LAB |
| Parcial | Identificación de páginas y controles en [003](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/276#issuecomment-8079267917) y 004 | 111/274 familias vinculadas en 004, incluidas 17 parciales. Estados condicionales pendientes |
| Pendiente | Audio, notas, PLAY/REC, muestras externas, persistencia, hardware, equivalencia física y otros motores | NOT_EXECUTED en el alcance 004. Ausencia de prueba no determina compatibilidad |
| Pendiente | Nuevas versiones, automatización general e integración entre módulos | Sin admisión heredada, adaptador ni ejecución prevista en R1 |

## F04 · Recorrido observado de la evidencia

1. **Admisión.** [Perfil R1](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/276#issuecomment-8073575968) y [admisión 004](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/276#issuecomment-8080299948). Entradas identificadas por versión, procedencia pública, bytes, SHA-256, motor, commit, alcance y límites por instancia. La autorización histórica quedó acotada a su campaña.
2. **Dependencias.** El piloto registró Ubuntu 22.04.5, seis fuentes fijadas, inventario de 158 paquetes y manifiesto de 5661 entradas. Bubblewrap, montaje de sólo lectura, supervisor sin privilegios, sin red externa dentro del aislamiento ni USB/audio físico. H01–H06 por instancia en las campañas. El entorno del proveedor puede variar. El workflow archivado está inactivo y el manifiesto completo no se exportó.
3. **Entrada y salida.** En Felucca, perfil native-felucca-184, 2800 ms virtuales y events=[] produjeron lcd.ppm y recibo. El retorno ZIP de 5999 B se vinculó al run y commit mediante manifiesto, CRC y hashes. En 004 se separaron arranque y rutas de navegación con marcas. Las matrices vinculan capturas a páginas. La deduplicación RGB conserva la distinción entre marca e imagen.
4. **Clasificación.** JOINT_NEUTRAL_PASS acredita condiciones previas. CAPTURE_VERIFIED acredita el retorno concreto. SUCCESS corresponde al trabajo CI. GO_USE_VISUAL / PARTIAL delimita la consulta. VALIDATED_DUAL corresponde a custodia en dos destinos. Ninguno concede aceptación editorial o GO_FINAL_VISUAL.
5. **Bloqueos.** [HTTP 503 de fmini-b](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/276#issuecomment-8080459662) ocurrió antes del motor. El cierre 004 acredita su recuperación. [HADAL](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/276#issuecomment-8078488566) muestra que ejecutar sin recuperar el retorno deja una laguna de evidencia. Registrar por separado fallo, fase y recuperación. Sin retorno verificable, dejar pendiente. Toda nueva ejecución requeriría autorización específica y controles en la misma VM.

## Referencias cruzadas para consulta

| Módulo | Fuente reutilizable | Límite de interpretación |
|---|---|---|
| STUDIO LAB | [Catálogo R1](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/276#issuecomment-8078702306), lotes [003](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/276#issuecomment-8079267917) y [004](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/276#issuecomment-8080596183) para localizar guías y páginas | 48 talleres de 004 propuestos, sin ejecución acreditada |
| SEQTIK | [DUELL 1.6.2](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/276#issuecomment-8080596183) para identificar M01 al saltar el asistente | Apertura automática, sin selección ni reproducción de patrón |
| SYNOPTIK | [Patchwerk 1.0.3](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/276#issuecomment-8080596183) para distinguir 8 páginas de 10 referencias parciales | Inventario de 85 módulos sin validación individual |
| FLASH STUDIO | [Perfil fijado](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/276#issuecomment-8073575968) y [versiones admitidas](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/276#issuecomment-8080299948) para contrastar identidad y procedencia | Un arranque emulado no acredita flasheo, escritura segura o compatibilidad USB |
| MUSIC ANALIZER | [ZP12 3.0](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/276#issuecomment-8080596183) como referencia de SAMPLE A1 vacío | Sin grabación ni señal para análisis sonoro |

**Siguiente decisión.** El propietario debe valorar esta entrega documental. Sólo tras su aceptación corresponde proponer por separado la investigación SOUND ENGINE. Queda fuera de esta misión.
