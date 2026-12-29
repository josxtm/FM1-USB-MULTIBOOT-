# FM1 MUSIC LAB · F07 PREPRESS-001
Orden del propietario del 29/12/2026 y [mandato de Dirección](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/290#issuecomment-8199729165). Base F06 16fa0b5f6fced1004715e0fcb81cd9711026a85b. Revisión de fuentes, no revisión nueva de guía. **NO_GO_PDF_REBUILD / NO_GO_FINAL_RELEASE / NO_GO_COLLECTION**. PREPRESS_SOURCES_DELIVERED, no QA08 PASS.

## Matriz de los cinco controles
| Control | Corrección y nueva evidencia | Dictamen y condición residual |
|---|---|---|
| C01 | Registro explícito 86/86 IDs (10 comunes, 76 género, incluye 8 etapas +6 labs); matriz JSON/CSV; 39/39 etiquetas históricas inspeccionadas por edición y reconciliadas con registro. Nuevas figuras con fuentes del proyecto/receta y variantes explícitas. Se eliminan reglas por título y fallback de GR de género. | PASS_SOURCE_MAPPING; alcance de audio según C05; revisión final de PDF no realizada. |
| C02 | Composición diferenciada (comparación, procedimiento, análisis, taller, diagnóstico), misma paleta/fonts R2; A/B en campo común, división por altura real, redistribución sin añadir páginas para reducir colas escasas. PNG/SVG representativos reales en 800×500/390×844, motor vectorial exacto. | GO_PREPRESS_LAYOUT, revisión editorial independiente y todas las páginas futuras pendientes. Cuatro colas muy breves según heurística pueden justificarse/revisarse; no se certifica ausencia absoluta de espacios. |
| C03 | Etiquetas a escala nativa 11 pt tablet/12 phone; cuerpo 13/14. Bounds de todos los dibujos planificados, pruebas de cajas de texto SVG en muestras, sin solapes/recortes reportados. | PASS_SOURCE_THRESHOLDS en páginas de lección, no certificación PDF final, no prueba en dispositivo físico. |
| C04 | Fuente maestra con edición, URL, marca, tipo de evidencia y límite; descripciones oficiales comprobadas textualmente. Tale Of Us Endless sólo contextual. | BLOCKED_TIMESTAMP: no se acredita evento interno de obra con minutaje real. Propuestas a Dirección: anotaciones de escucha autorizada del propietario o análisis publicado específico. No se convierte timestamp de set en evento del máster. |
| C05 | Correspondencia 86/86 (37 exactas en alcance, 41 parciales, 7 contextuales, 1 nueva receta sin render). Relectura actual de 37/37 MP3 privados con bytes iguales al ZIP original y SHA; 91+91 QR R1 cotejados con ID visible, URL, destino y recibo de decodificación F06; no se repite decodificación histórica de bytes idénticos. Correcciones de metadatos y semánticas. | PASS_OBJECTIVE_INTEGRITY / PARTIAL_SEMANTIC_AUDIO. G07-04 requiere autorización de audio específico; otras variantes no renderizadas etiquetadas en matriz. Escucha humana NOT_EXECUTED; ejecución de QR de PDF futuro pendiente. |

## Casos diferenciales reproducibles
- C01: modelo histórico 100/200 Hz separado del audio 220/440 Hz; GR-002 es modelo, no FFT.
- G02-03: c14/c15 hats p7 V70→50 y fantasma p16 V42, local 3629 ticks. No técnica medida de artista.
- G05-01: compases 5–8, C2/Ab1/Eb2/Bb1, pasos 3/7/11/15, gate 240 ticks y V86, sin genérico de teclado.
- G07-04: comparación visual en ejes iguales, c17 A/B con sólo gate C5 480→240; E♭5 y C5, 360/480 vs 360/240, 178,57/238,10/119,05 ms. AU-G-LEAD es referencia aislada C4/G4, no audio del A/B. Receta pendiente independiente.
- G09-02: rampa propuesta 450/600/900/450 Hz, diferente del audio de corte fijo 900/450 y del ADSR reiniciado por nota.
- G14-05: c32 A hats 3/7/11/15; B quita sólo eventos >=13, c33 kick inalterado; AU-LAB-RETURN corresponde a c31–33.
- Errata de C10: el audio original cambia timing y gain juntos; no atribuir causalidad a una sola variable. C09 wet efectivo 0,30 en common; metadatos aclarados, bienes R1 intactos.

## Validación reproducible
check_prepress.py ejecutado sobre los 86 IDs y 2 mediciones; comprueba exactitud del cambio A/B, raíces, acentos/microtiming, retorno, fuente de automatización, correspondencia, hashes R1, 37 bytes+ZIP, 182 QR históricos, mapa de fuentes y dos puertas fail-closed. preview.py usa SVG nativo y render real Inkscape (no PDF ni navegador); pruebas de cajas de texto de muestras y revisión de contactos visuales. La prueba browser headless quedó no disponible por binario Chromium ausente; sustituida únicamente para prueba vectorial prepress con rasterización Inkscape, no se declara prueba de navegador. Todos los diagramas y cuerpo están al tamaño lógico final; no existe PDF recién creado. QA06 de nuevas ediciones y QA08 quedan pendientes.
Se reutiliza auditoría independiente: 150 CRC, 148 manifiestos, 37 pares decodificados, 801 MIDI exactos; no repetir los ensayos ya cerrados. No nuevos audios, PDF, géneros, APK, CODEX, Dropbox, permisos, merges o coste. No audio protegido descargado; evidencia temporal de metadato/texto público únicamente.

## Recomendación
Entregar paquete de fuentes privado para auditoría. Dirección debe decidir autorización específica de recursos A/B necesarios, verificar pasajes/ediciones o aprobar alternativa documentada, y revisar resultados gráficos. Sólo entonces autorizar un rebuild diferencial con nuevas revisiones inmutables y QA del PDF. No iniciar F08/F09.
