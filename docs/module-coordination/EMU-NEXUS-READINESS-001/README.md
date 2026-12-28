# EMU-NEXUS-READINESS-001 · Índice R1

[Directiva del propietario](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/276#issuecomment-8151347191) · F01–F04 · Pendiente de aceptación documental · [Ficha de capacidades y usos por módulo](CAPACIDADES.md)

## F01 · Registro común en GitHub

Copiar estos campos al hilo de origen. Mantener el identificador entre directiva y resultado. En cada revisión citar la anterior y delimitar qué cambia. Son campos documentales.

| Campo | Directiva | Resultado |
|---|---|---|
| Identidad | Misión, revisión, responsable, enlace al mandato | Mismos datos, enlace al commit y entregables |
| Alcance | Módulos, perfil, versiones, objetivos y exclusiones | Observado por versión, denominador y pendientes |
| Evidencia | Catálogo, antecedentes, pines y criterio de reutilización | Fuente, run si existe, archivo, bytes, SHA-256, custodia y límites |
| Decisión | Estado inicial, autorización, presupuesto, condición de parada | Dictamen, fallos y recuperación, coste, bloqueo y quién decide |

**Aplicación R1.** NEXUS, un agente. REQUESTED → entrega para revisión del propietario. F01 y F02 aquí, F03 y F04 en la ficha. Sólo lectura de antecedentes y publicación documental, coste adicional 0 €. Sin ejecución, adaptación ni merge. El comentario de entrega fija el commit. La aceptación sigue abierta.

## F02 · Selección de evidencia

Consultar el [catálogo maestro R1](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/90d46aa11efbd85d9f7426b9f709e2cbc97509f3/docs/module-coordination/FM1-STUDIO-LAB-CATALOGO-MAESTRO.md) y [su alcance](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/276#issuecomment-8078702306), después los lotes 003 y 004 posteriores. Buscar por firmware y versión exactos, contrastar el objetivo con la página realmente observada y citar la fila y el expediente. Conservar como pendiente cualquier diferencia. Una coincidencia de nombre o de imagen no demuestra equivalencia funcional.

### Perfil de referencia

[Felucca 1.8.4](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/276#issuecomment-8073311946) · [CI 51828040709](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/51828040709) · [EMU-GHA-NATIVE-STOCK-001-R1](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/276#issuecomment-8073575968). Arranque sin eventos, una LCD verificada. Intento consumido. El ZIP de consolidación contiene perfil, SOP, receta, pines, workflow archivado y evidencias. No contiene motor, firmware, rootfs ni el manifiesto completo de /usr.

- FM1-EMULATOR-LAB-GHA-NATIVE-STOCK-001-R1.zip · 166738 B · SHA-256 `ca297d8eba9a338af7becc0b2ebed95df85ae39e2f6bda2ea84d14e859f3510b`
- lcd.ppm · 172815 B · SHA-256 `a870d5390fe74c3fdd9afe2fe83fd97bd6313bc9683093e3ef7f9031fbced5a4`
- [Melodee 1.6.1 R4](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/276#issuecomment-8076525086) documenta ampliación diferencial sobre R3, 27 recorridos adicionales y 136 RGB nuevos. Conservar la base al citar el incremento.

### Atlas STOCK 0.6.0 · alcance visual parcial

RGB cuenta imágenes distintas dentro de cada versión. Las marcas incluyen arranque. La última columna mide objetivos o familias con referencia LCD según cada expediente. No sumar denominadores como si fueran funciones homogéneas.

| Lote y expediente | Firmware y versión | RGB | Marcas | Vinculadas / candidatas |
|---|---|---:|---:|---:|
| [001](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/276#issuecomment-8078052392) | DARK1 1.0.7 | 70 | 76 | 20/44 |
| [001](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/276#issuecomment-8078052392) | DUB 1.6.1 | 34 | 37 | 29/43 |
| [001](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/276#issuecomment-8078052392) | FRASIL 3.5 | 66 | 80 | 59/99 |
| [001](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/276#issuecomment-8078052392) | HYP1 1.5.83 | 53 | 60 | 20/26 |
| [001](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/276#issuecomment-8078052392) | LOOM 0.25 | 58 | 79 | 56/73 |
| [001](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/276#issuecomment-8078052392) | NACHTFAHRT 1.0.2 | 27 | 31 | 24/33 |
| [001](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/276#issuecomment-8078052392) | NIAGARA 0.4 | 24 | 36 | 20/27 |
| [001](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/276#issuecomment-8078052392) | PERF1 1.1.0 | 61 | 65 | 40/52 |
| [002](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/276#issuecomment-8078488566) | DEMAKE 0.4.25 | 34 | 36 | 34/45 |
| [002](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/276#issuecomment-8078488566) | FIMBA 0.7.0 | 11 | 24 | 12/18 |
| [002](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/276#issuecomment-8078488566) | HADAL1 1.0.1 | 22 | 60 | 20/28 |
| [002](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/276#issuecomment-8078488566) | OFFWORLD 0.5.0 | 16 | 18 | 8/14 |
| [002](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/276#issuecomment-8078488566) | SLOOPDUB 1.8 | 45 | 70 | 60/87 |
| [002](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/276#issuecomment-8078488566) | STRANGERSYNTH 0.10.0 | 18 | 20 | 10/16 |
| [003](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/276#issuecomment-8079267917) | AMB-1 1.3.3 | 23 | 29 | 7/12 |
| [003](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/276#issuecomment-8079267917) | KARMA 3.1.6 | 26 | 31 | 23/48 |
| [003](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/276#issuecomment-8079267917) | MYCELIUM (beta) 1.0-test | 20 | 32 | 15/20 |
| [003](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/276#issuecomment-8079267917) | OberVave 3.8 | 28 | 31 | 22/32 |
| [003](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/276#issuecomment-8079267917) | Penumbra 1.14 | 29 | 31 | 17/23 |
| [003](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/276#issuecomment-8079267917) | Ravel 1.48.0 | 29 | 31 | 21/54 |
| [003](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/276#issuecomment-8079267917) | X0X 1.3.1 | 23 | 32 | 13/21 |
| [004](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/276#issuecomment-8080596183) | DUELL 1.6.2 | 24 | 33 | 27/51 |
| [004](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/276#issuecomment-8080596183) | FMini-1 2.6.0 | 12 | 21 | 12/26 |
| [004](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/276#issuecomment-8080596183) | Frodhes 0.9.17 | 31 | 41 | 32/40 |
| [004](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/276#issuecomment-8080596183) | Patchwerk 1.0.3 | 23 | 32 | 18/101 |
| [004](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/276#issuecomment-8080596183) | TRIBE 0.3-beta | 12 | 21 | 7/29 |
| [004](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/276#issuecomment-8080596183) | ZP12 3.0 | 19 | 31 | 15/27 |

- 001 documenta 39 recorridos. Quedan subpáginas y estados condicionales.
- 002 recuperó 22 recorridos. Excluye los 1800 frames de HADAL sin retorno.
- 003 acredita 7 arranques y 22 recorridos. Las 118/210 familias vinculadas no acreditan los 42 talleres propuestos. Los retornos bloqueados de Ravel y Penumbra se sustituyeron por rutas acotadas.
- 004 distingue 94 páginas y 17 referencias parciales entre 274 candidatas. Las parciales corresponden a Frodhes (7) y Patchwerk (10). Los 85 módulos inventariados de Patchwerk no se recorrieron individualmente.

### MULTIFIRMWARE 004 R1 · trazabilidad

[Admisión específica](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/276#issuecomment-8080299948) → [Arranque 51871905480](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/51871905480), [atlas 51872283892](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/51872283892), [recuperación 51872809442](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/51872809442), [delta 51873005632](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/51873005632). [Cierre y custodia](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/276#issuecomment-8080596183)

6/6 arranques y 17/17 recorridos finales, 10200 frames de navegación, 121 RGB y 179 marcas. 23/24 jobs SUCCESS. HTTP 503 en fmini-b antes del motor, recuperación exacta acreditada. Seis HTML, 24/24 validaciones offline y 48 talleres propuestos sin ejecución acreditada. GO_USE_VISUAL / PARTIAL.

| Archivo | Bytes | SHA-256 | Custodia |
|---|---:|---|---|
| FM1-STUDIO-LAB-MULTIFIRMWARE-VISUAL-EXTENDED-004.zip | 8247178 | `515962408ce8101193a3f32b8057896622af37bd375862a120806bea2ce2c999` | VALIDATED_DUAL |
| FM1-DUELL-1.6.2-NATIVE-EVIDENCIAS-R1.zip | 891524 | `05c62982baec5cc0887a23f4310a4e4f9e617fafb0578c076ff841ddeab095c1` | VALIDATED_DUAL |
| FM1-FMINI-1-2.6.0-NATIVE-EVIDENCIAS-R1.zip | 667385 | `049aa972a166250705df45f0194ecc11017bd96dbbd435253235f51b872f9760` | VALIDATED_DUAL |
| FM1-FRODHES-0.9.17-NATIVE-EVIDENCIAS-R1.zip | 1357294 | `a6f1fb670b798178b53fd52b93ec912167d5cf9dc91eb68eeb4130a401033922` | VALIDATED_DUAL |
| FM1-PATCHWERK-1.0.3-NATIVE-EVIDENCIAS-R1.zip | 1295107 | `6d2565a2e835652fd41611467871c52a6dbd32bccc8ecdde4ce95e0935a5060e` | VALIDATED_DUAL |
| FM1-TRIBE-0.3-beta-NATIVE-EVIDENCIAS-R1.zip | 375737 | `1d31a33fb89da10923425a6fa251420a572ab07a20388c8dff5fde6cfb745bc0` | VALIDATED_DUAL |
| FM1-ZP12-3.0-NATIVE-EVIDENCIAS-R1.zip | 417745 | `bdb784cec0525f341dc1915db22e4263aa5e850e89a75b42d731356b1b2ebf65` | VALIDATED_DUAL |

Los hashes, CRC y VALIDATED_DUAL proceden de las actas originales (Library y Dropbox). Esta revisión no volvió a descargar ni validar los ZIP privados. Los enlaces conducen a registros públicos, sin localizadores privados.
