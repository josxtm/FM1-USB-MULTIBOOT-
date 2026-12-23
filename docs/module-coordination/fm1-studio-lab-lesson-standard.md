# FM1 STUDIO LAB — STD-LESSON-001 v1.0
Fecha: 2026-12-23. Estado: estándar didáctico propuesto; plantilla y dibujo físico todavía no validados.

## 1. Misión
Enseñar a utilizar firmwares compatibles y crear música de forma progresiva, como un profesor visual. Reutilizar [SOP-EMU-LCD-001](fm1-studio-lab-emulator-sop.md) para todas las capturas auténticas. No SYNOPTIK, hardware físico ni imágenes LCD inventadas.

## 2. Tipos de lección
Iniciación y orientación; diseño de sonido; ritmos y arpegiador; secuencias por pasos; arreglos SONG; automatización; guardado y recuperación; ejercicios musicales. Cada lección identifica firmware, versión, perfil, nivel, requisitos, objetivo musical, estado inicial y resultado verificable. No trasladar instrucciones entre firmwares sin comprobarlas. Un catálogo de pantallas no equivale a una lección.

## 3. Unidad didáctica
Cada paso presenta simultáneamente: número y objetivo; acción física inequívoca; captura LCD auténtica del estado esperado; dibujo frontal del FM1 con control resaltado; explicación de qué hace y por qué; comprobación observable y corrección de errores cuando esté verificada. Indicar estado previo cuando sea necesario. Mostrar valores de ejemplo como ejemplos, no ajustes universales. Si una acción produce audio, diferenciar observación gráfica y evidencia sonora. No prometer resultados no comprobados. Si faltan capturas, marcar NOT_VERIFIED y excluir de lección validada.

## 4. Composición visual
Escritorio: LCD a izquierda, texto contiguo, dibujo FM1 a derecha; móvil: disposición apilada manteniendo orden y legibilidad. LCD 240 × 240 en perfil Felucca; escalado proporcional sin deformar. Dibujo vectorial frontal reutilizable (SVG embebido), no fotografía ni sustituto de la captura. Usar mapa de controles con identificadores semánticos estables, coordenadas y correspondencias verificadas por revisión física/documentación autorizada y perfil emulado. No confundir identificador virtual y posición física. Hasta validar el mapa, etiquetar prototipo y no publicar instrucciones físicas como verificadas. No representar dos LCD por instancia sin evidencia.
Resaltado: rojo tenue #E65B5B con opacidad de relleno 0.22, contorno #C84B4B; no depender solo del color: etiqueta textual y gesto. Mantener el resto del dibujo neutro, sin tapar nombres. Una acción principal por paso; combinación solo si verificada. Pulsación corta: etiqueta PULSA; larga: MANTÉN y duración comprobada; giro: flecha y sentido con número de pasos o valor objetivo; teclas: nota/posición verificada; combinación: orden y simultaneidad explícitos. No confundir encoders con knobs ni inventar posición de controles.

### Leyenda gestos v1.0

Aplicar [STD-GESTOS-001 — Leyenda gestos](fm1-leyenda-gestos.md) a todas las nuevas guías visuales y revisiones: misma simbología de giros, pulsaciones y secuencias, leyenda visible, rojo para el control y mint para el gesto. La convención aprobada el 23/12/2026 no sustituye la verificación por firmware. 

## 5. Contrato de paso (conceptual, no API desplegada)
lesson_id, step_id, firmware_profile, objective, prerequisites, action {control_id, gesture, direction, count, duration_ms, target_value}, observed_screen {run_id, frame_index, png_sha256}, diagram {revision, control_id, highlight, gesture_label}, explanation_es, expected_result, observed_result, evidence_status, troubleshooting, next_step. Los campos no aplicables quedan nulos. Validar consistencia entre texto, control, gesto, captura y evidencia. Conservar vínculo al manifiesto técnico sin incluir referencias privadas en GitHub.

## 6. Lección de referencia propuesta
Felucca 1.8.4: crear una canción corta. Partir de estado limpio; elegir sonido; entrar en SEQ; introducir notas; salir de escritura; comprobar reproducción; guardar patrón/proyecto en ranura compatible; abrir SONG y asignar patrón; configurar secciones/repeticiones; reproducir; comprobar avance y final; guardar el trabajo. Usar los pasos exactos y capturas del ensayo R7 solo después de recuperar y verificar sus evidencias; no asumir que esta secuencia conceptual sustituye a la receta comprobada. La lección debe terminar con un ejercicio reproducible y un resultado observable. Automatización puede ser una lección posterior, no requisito de iniciación.

## 7. Entrega y aceptación
Un ZIP versionado contiene exclusivamente un HTML autónomo con imágenes PNG y SVG integrados, índice, navegación por pasos y modo impresión; sin dependencias externas. En móvil no exigir scroll horizontal; texto legible, alternativas textuales y controles accesibles. Verificar identidad de todas las capturas, correspondencia de todos los resaltados, secuencia reproducible desde estado declarado y apertura real en plataformas objetivo. Revisar explicaciones musicalmente y no presentar una prueba sintética como captura. Conservar manifiesto y limitaciones integrados. Aplicar archivo v1.4 y transporte vigente según SOP.
Estados separados: DOCUMENTED, TEMPLATE_VALIDATED, CONTROL_MAP_VALIDATED, LESSON_VERIFIED, ARCHIVE_STATUS. El registro documental no acredita dibujo terminado, tutorial docente ejecutado ni integración automatizada. Pendientes: localizar y verificar dibujo de guías visuales existente; validar plantilla/mapa; construir primera lección con R7; comprobar segundo firmware y navegadores. No activar agentes ni ampliar alcance sin autorización.
