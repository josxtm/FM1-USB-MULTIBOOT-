# FM1 MUSIC LAB · MASTER PROTOCOL V1.0
**Identificador:** MUSIC-LAB-MASTER-001 · **Fecha:** 2026-12-29 · **Idioma:** español · **Estado:** F01–F03 preparados; diseño y piloto NO iniciados.  
**Norma de autoridad:** [Guion consolidado V0.17, issue #290](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/290), copia íntegra en EVIDENCIAS/V0.17.md. Es una reconstrucción normativa, no transcripción del hilo. Esta V1.0 consolida los 15 requisitos; pasa a aprobación editorial en F05. No confundir con STUDIO LAB ni copiar su diseño.

## 0. Orden universal de activación
**GENERAR GUÍA FM1 MUSIC LAB DE: [ESTILO MUSICAL]**

Una única orden identifica el género. Si el usuario precisa subgénero/tempo/instrumentación, prevalece. Si no, el productor identifica la variante musical pertinente y registra sus supuestos; no impone 126 BPM a todos los géneros. Resolver autónomamente fuentes y catálogo existente. No solicitar confirmación en fases ordinarias autorizadas; detener ante derechos, integridad, seguridad, coste, falta de fuente o incompatibilidad real. La orden no concede nuevas licencias, conexión hardware, acceso a archivos ajenos, publicación privada, cambios de permisos, merges ni gastos. DOT responsable; CODEX excluido; NEXUS sólo asistencia puntual acreditada, no dependencia. Dirección y auditoría independiente por los hilos normales existentes, con aceptación humana separada. No activar agentes adicionales sin mandato.

## 1. Fases y puertas
| Fase | Entregable y evidencia | Puerta |
|---|---|---|
| F00 | V0.17 consolidado y trazabilidad | APPROVED_REQUIREMENTS |
| F01 | protocolo, esquemas, QA, flujo/índice, gestión de fuentes | READY_FOR_REVIEW |
| F02 | diez páginas equivalentes de fundamentos comunes, glosario bilingüe, ejercicios/soluciones y referencias | COMMON_CONTENT_READY |
| F03 | biblioteca SVG normalizada, especificación de gráficos y sonido, pruebas estáticas | GRAPHIC_LIBRARY_READY |
| F04 | maqueta editorial representativa, en ambos formatos, sin curso completo | DESIGN_REVIEW |
| F05 | aprobación expresa del propietario del diseño y correcciones | DESIGN_ACCEPTED |
| F06 | piloto completo Melodic Techno; investigación, producción, audio original y PDF tablet/phone | PILOT_READY_FOR_QA |
| F07 | QA01–QA08, correcciones diferenciales | READY_FOR_OWNER |
| F08 | aceptación del procedimiento para continuar | PROCEDURE_ACCEPTED |
| F09 | colección por órdenes individuales de género, revisar sólo deltas | COLLECTION_ACTIVE |

INIT-001 termina F01–F03. No generar PDF, maqueta editorial completa ni iniciar piloto. La aprobación del guion F00 no certifica resultados futuros.

## 2. Investigación por género (una vez; reutilizar evidencia)
1. Consulta índice de volúmenes, fuente normativa, biblioteca común y expedientes del género; evitar duplicados por estilo/revisión/idioma. Usar revisiones de teoría sólo en lectura.
2. Ficha de alcance: historia y contexto, subgéneros, diferencias con vecinos, innovaciones rítmicas/armónicas/tímbricas, bandas de tempo como rangos fundamentados (no reglas absolutas), artistas/obras representativas, equipo o técnicas únicamente acreditadas.
3. Fuentes expertas/primarias: manuales de fabricantes, documentación musical, entrevistas y masterclasses del artista, publicaciones especializadas; registro autor, título, URL, fecha/revisión, sección/minuto y afirmaciones respaldadas. Comparar y distinguir DOCUMENTADO, OBSERVADO, INFERIDO, PROPUESTO. No inventar citas, ajustes, minutajes, timbres ni capturas. Revisión de fecha si cambia; no reconsultar fuentes sin delta. Referencias de obras sólo para escucha analítica, con minutajes verificados en fuente autorizada por separado; no descargar ni copiar música protegida, no reconstruir motivos, hooks, samples ni transcribir faltantes. Ejercicios y composiciones originales, inspirados únicamente en rasgos generales del género.
4. Definir objetivos comprobables, dificultad y herramientas universales. Si falta evidencia, marcada NOT_TESTED o BLOCKED, nunca PASS. Cualquier audio individual original futuro usa el método autorizado del curso; no se sustituye audio FM1 por simulación presentada como real. Nunca convertir observaciones de terceros en pruebas propias.

## 3. Arquitectura del curso
Núcleo universal desde cero, independiente de DAW, firmware y equipo. El bloque común se copia **idéntico en contenido** desde F02, con IDs C01–C10 y mismo significado de ejemplos y glosario en todos los volúmenes. Paginación adaptada, no reescribir en cada género. Tras C01–C10 incorporar ejemplos específicos (G-xxx) y anexo FM1 (A-xxx). No jerga antes de definición, referencia interna al concepto común.
| Bloque | Tablet orientativo | Materia |
|---|---:|---|
| 00 | 10 | Fundamentos comunes (C01–C10) |
| 01 | 5 | Historia e identidad sonora |
| 02 | 8 | Artistas y escucha analítica |
| 03 | 4 | Arquitectura sonora y roles por pista |
| 04 | 8 | Ritmo, groove y percusión |
| 05 | 8 | Bajos y relación con kick |
| 06 | 8 | Teoría aplicada |
| 07 | 8 | Melodías y arpegios |
| 08 | 10 | Síntesis por instrumento |
| 09 | 6 | Modulación y automatización |
| 10 | 6 | Efectos |
| 11 | 6 | Mezcla y frecuencias |
| 12 | 8 | Estructura y arreglo |
| 13 | 12 | Taller original acumulativo |
| 14 | 10 | Laboratorio creativo |
| 15 | 8 | Anexo FM1 específico |
| 16 | 5 | Glosario y referencia |
| Total orientativo | 130 | 100–150 tablet y 160–250 phone estimadas; ni mínimo ni máximo rígidos |

Adaptar número de ejemplos y páginas a complejidad real. Sin relleno, repetir sólo cuando una variante ayuda. Cada capítulo abre con objetivos y prerrequisitos; cierre con resumen, errores típicos, autoevaluación y enlace a respuesta razonada.

### 3.1 Metodología híbrida C (proyecto + módulos independientes)
Un **proyecto original** a partir de sesión vacía, con etapas verificables: tempo/compás y referencia de escala → ritmo base y acentos → bajo relacionado sin enmascarar kick → acordes/melodía/arpegio → patches INIT desde cero → modulación/efectos → arreglo por compases → mezcla → revisión → tema original terminado. Cada etapa conserva su instantánea/ID, notas, octavas, compás y duración, posición de eventos, parámetros/unidades, ganancia, cadena y cambios; no sustituir por clips existentes. Evitar depender de un plugin comercial. No forzar que todos géneros tengan bajo cuatro al suelo. El proyecto es didáctico, no reproducción de una obra. No reutilizar músicas protegidas ni referencias reconocibles.
En paralelo ejercicios independientes: cambiar una variable cada vez, variantes intercambiables por contexto (tempo, subdivisión, armonía, articulación), comparación A/B a igual ganancia percibida cuando procede, diagnóstico, solución razonada. Lentes recurrentes: qué, para qué, cómo funciona, cómo construir, cómo suena, cómo modificar. Antes/durante/después, errores comunes, preguntas de escucha y reto creativo. Toda variante debe declarar qué permanece constante.
Las fichas no sólo describen: indican acciones observables, valores y unidades, resultado esperado, resultado medido si existe, limitaciones, próximo paso. En síntesis D partir de preset inicializado, mostrar ruta de señal, oscilador/filtro/ADSR/modulación, justificar cada ajuste, escuchar comparativa, alternativas sustractiva/FM/wavetable si proceden, integrar en patrón y diagnosticar. No trasladar porcentajes inventados entre máquinas ni entre escala/Hz/dB; si control sin unidad física, indicar valor nativo y rango documentado. Sin capturas inventadas.
Artistas D: historia, etiquetas, escucha analítica por pasaje conseguido legalmente (minutaje y edición exactos), rasgos generales observados y fuente; hipótesis etiquetadas; ejercicio original que enseña el rasgo, no copia. Laboratorio D: patrones/bajos/progresiones/arpegios/estructuras y variantes/retos según género. Cantidad flexible. Evaluación D: ejemplo correcto/incorrecto explicado, ejercicios guiados, problemas típicos de groove, bajo, melodía, arreglo/mezcla, claves razonadas, rúbrica 0 no demostrado / 1 parcial / 2 reproducible.

## 4. Ficha estándar de lección
IDs estables: C## fundamento, G##-L### género-lección, A## FM1, GR-### gráfico, AU-### audio, EX-### ejercicio, SRC-### fuente. Campos mínimos en LESSON-SCHEMA.json. 
1. Objetivo didáctico observable y conocimiento previo.
2. Qué escuchar/observar; concepto explicado en castellano, término inglés entre paréntesis.
3. Representación técnica rotulada con unidades/leyenda y relación con notas/tiempo; distinguir ESQUEMA de MEDICIÓN.
4. Receta reproducible: estado inicial, notas y octavas (Do4=C4=MIDI60, LA4/A4=440 Hz), duración/fracción, compás/BPM, patrón/pistas, parámetros y unidades, ruta y acciones ordenadas, captura real sólo si procede.
5. Escucha A/B original, señal objetivo y pregunta guía; explicación escrita suficiente aun sin audio.
6. Variantes, diagnóstico, forma de modificar y solución; resultado esperado frente a observado.
7. Referencias, estado de validación y vínculo a índice, cuatro rutas y siguiente capítulo. No pies técnicos de logs en el recorrido docente; IDs/evidencias en índice técnico.

## 5. Navegación D
Índice general pulsable, marcadores PDF por capítulos, índice temático (concepto→ID/página de cada edición), glosario bilingüe, fichas de parámetros y resumen por capítulo, vuelta al índice y siguiente. Cuatro recorridos: **Aprendizaje** (desde cero), **Producción** (taller y recursos), **Diagnóstico** (problema→causa→prueba→corrección), **Experimentación** (variantes y retos). Todas las páginas con ID lógico idéntico entre PDF tablet/phone. Las páginas pueden subdividirse en phone sin cambiar contenido, valores ni gráficos. Registrar mapa ID→página física y paridad; no confiar sólo en OCR. Al abrir cada archivo sin red, explicación y recetas completas siguen accesibles.

## 6. Diseño editorial D y doble edición
Identidad independiente de STUDIO LAB, fondos predominantemente claros, premium técnico de libro, composición de texto/visual según tema (sin porcentajes fijos). Paleta por género para cubierta/acento; roles musicales con colores estables y etiquetas, no depender sólo del color. Tipografía grande, contraste, jerarquía, espacio útil y limpieza; tablas cortas, bloques visuales de densidad moderada. No reproducir HTML R1 rechazado. F04 será muestra comparativa de portada, teoría, paso práctico, gráfico, mezcla y navegación en ambas orientaciones; F05 aprobación explícita. F01 define especificación no diseño aprobado.
- Tablet PDF apaisado **16:10**: perfil digital propuesto 1600×1000 unidades lógicas, 720×450 pt, márgenes y grilla de 12 columnas, cuerpo 13–16 pt a revisar F04. No escalar una página A4. 
- Phone PDF vertical **reamaquetado** (propuesta 390×844 lógicos, 292,5×633 pt; confirmar en F04): una columna, bloques de texto, tablas partidas y gráficos sobre ancho disponible; tipografía legible sin zoom continuo. No girar o miniaturizar tablet. Paridad de lección, recetas y material; navegación y páginas adaptadas.
- PDF es el formato exclusivo de guía final. Los recursos auxiliares (WAV, MP3, MIDI, presets, proyectos, ZIP offline) van aparte, no otro HTML como guía; biblioteca SVG y Markdown son materiales preparatorios. Nombre piloto exacto: FM1-MUSIC-LAB-01-MELODIC-TECHNO.pdf y FM1-MUSIC-LAB-01-MELODIC-TECHNO_phone.pdf. Volúmenes siguientes, índice secuencial y slug estable. Sin generar en INIT.

## 7. Biblioteca técnica D
Usar gráficos vectoriales F03, reusables y versionados, y capturas reales de equipo sólo si acreditadas. Teclado real y octavas correctas; grid de instrumentos con patrón, acento, velocity y gate; piano roll con ejes y silencios, notas/duración exactas; ondas, espectro y ADSR/LFO con unidades; rutas de audio y modulación diferenciadas; mixer con rango, EQ, efectos y arreglo por compases. Esquemas etiquetados, sin inventar medición. Gráficos de mediciones sólo derivados de audio realmente generado/analizado; guardar script, ventana, fs, unidad, parámetros y SHA de fuente. Formas de onda matemáticas de enseñanza son ESQUEMA, no captura ni FFT medida.

## 8. Sonido original D
Sistema en AUDIO-STANDARD.md y AUDIO-MANIFEST-TEMPLATE.json: ejemplos originales por concepto, instrumento/patch INIT, patrón, A/B, etapas, composición original final, variantes. Asociar AU-IDs al gráfico/ejercicio. No copiar melodía, forma reconocible, ganchos, pasajes ni loops de obras. No descargar audio protegido. Si se analiza material autorizado, usar sólo material aportado para el análisis, se mantiene separado de la fuente de ejercicios; referencias de artistas son citas de escucha, no descargas. Ejemplos básicos técnicos pueden describirse determinísticamente; los ejercicios/tema originales se generan durante F06 con método autorizado y coste cero. No declarar archivo o QR verificable antes de existir. MP3 escucha/WAV análisis, enlace clicable y QR verificado a recurso real accesible por el propietario; PDF autosuficiente sin audio y sin red. Sin servicios externos de QR/acortamiento. En INIT sólo sistema y especificaciones, NO render ni canción.

## 9. Universo FM1 y anexo
Cuerpo universal primero. Apéndice por género/versiones: equivalencias PC/DAW → FM1, SEQTIK, DSP, equipos externos MIDI. Identificar firmware, versión/hash, motor, preset real/INIT, rutas MIDI, parámetros/unidades, compatibilidad y estado (DOCUMENTED/VERIFIED_VIRTUAL/VERIFIED_PHYSICAL/NOT_TESTED/BLOCKED). No declarar equivalencia o pasar audio sin evidencia. Aplicar MUSIC THEORY CORE para clases de altura/acordes/escalas sin duplicar catálogo ni reasignar IDs (documentación [CORE](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/docs/fm1-practice/fm1-practice/knowledge-base/music-theory-core/README.md)); no inferir acordes únicos ni tonalidad automática. SEQTIK STUDIO Native Synth para interpretación cuando admitido; STOCK FM1 Emulator 0.6.0/NEXUS ASSISTED sólo asistencias de capturas previamente admitidas, no requisitos del cuerpo universal. DSP008 audio gated no afirmar activación. No transferir proyectos/MIDI ni conectar hardware creativo sin autorización específica; nunca móvil del propietario como banco instrumental, tablet sólo con permiso separado. Equipos externos y presets/MIDI/proyectos únicamente si compatibilidad acreditada; si no, ejemplo universal y limitación.

## 10. Custodia D (Drive/GitHub, no Dropbox)
Drive privado del propietario: MWAVE-FM1/FM1 MUSIC LAB/; recursos comunes una sola vez (versión immutable), volumen por género/edición, audio WAV/MP3, MIDI/presets/proyectos sólo si compatibles/validados, ZIP offline. ID de versión + hash, no sobreescribir; nombres con revisión de recursos, final PDF según nombre especificado; almacenar revisiones aceptadas de manera inmutable. Registro de tamaño, SHA256 y ubicación privada; comprobar cuota disponible/coste cero y visibilidad, nada de permisos nuevos. Comprobación por relectura independiente. GitHub en repo FM1: protocolos, scripts, IDs/catálogo, versiones, auditorías y evidencias sanitizadas, ramas documentales/PR si procede; expediente #290, no links privados ni audio/material restringido en público, no datos personales, no merge. Drive no implica permiso para la cuenta de otro titular. Biblioteca opcional como entrega al propietario, no sustituye Drive. QR se genera localmente y decodifica de nuevo antes de declarar válido, acceso real verificado sin abrir públicamente. Si falta cuota o no se puede validar, informar bloqueo.

## 11. Ocho puertas QA obligatorias
QA01 Exactitud técnica/musical; QA02 Profundidad/claridad; QA03 Progresión; QA04 Gráficos; QA05 Audio correspondiente; QA06 revisar **todas las páginas** y legibilidad tablet/phone; QA07 Navegación/enlaces/QR/integridad; QA08 Auditoría independiente y aceptación usuario. Criterios medibles en QA-GATES.md. Estado separado por alcance: PASS / FAIL / NOT_EXECUTED / BLOCKED / NOT_APPLICABLE justificado. En INIT no declarar QA05–QA08 final; audio, PDF, QR, aceptación quedan para fases autorizadas. Cierre definitivo sólo tras F07–F08 y aceptación expresa, no se confunde aceptación editorial con mediciones. Corregir sólo carencias, conservar previos, repetir sólo test afectado. Informar resultado real, evidencias nuevas, restricciones y siguiente puerta.

## 12. PREPRESS obligatorio (F07-PREPRESS-001; revisión de control R1)
Norma adicional de Dirección [#290 · 8199729165](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/290#issuecomment-8199729165). No sustituye F01–F06 ni la aceptación de F05. Se aplica a este piloto y a todos los géneros futuros antes de construir o regenerar una edición de entrega. No se aprueba la colección por completar la preparación.

- **C01. Correspondencia explícita.** Cada ID (incluido C01–C10, talleres y anexo) tendrá una fila con texto, datos fuente/versionados, compás y eventos exactos cuando correspondan, variante y constantes, patch, gráfico, AU-ID/receta, práctica, diagnóstico y estado. Prohibido seleccionar gráficos por título, palabras clave, un compás fijo o fallback decorativo. Los esquemas generales deben estar justificados y etiquetados con unidades y límites; nunca aparentar mediciones. Cada A/B comparte ejes, escalas y constantes (si se cambian varias variables indicar experimento multivariable). Separar notas de patrón, tick absoluto/local, gate en ticks y ms; Do4=C4=MIDI60. Revisar todas las filas y cada figura, no sólo los casos detectados por QA. Las figuras antiguas pueden permanecer en biblioteca inmutable, no se incorporan automáticamente.
- **C02. Composición por función.** Mantener identidad editorial aprobada. A/B comparado en el mismo campo visual cuando sea viable, rutas con flujo/orden, análisis con datos y gráficos a anchura útil, taller por checkpoints, diagnóstico con hipótesis/prueba/corrección. Distribución real por función y densidad, no un patrón único. Dividir contenido sin reducir tipo ni agregar relleno; comprobar previsualizaciones representativas en ambos perfiles antes de permitir PDF.
- **C03. Legibilidad efectiva.** Rótulos técnicos esenciales mínimos **11 pt tablet / 12 pt phone** DESPUÉS de cualquier escalado; cuerpo 12–14 pt tablet / ≥14 pt phone (preferir 13–14 tablet), títulos y jerarquía proporcional. Ornamentos/paginación aparte. Diseños nativos 800×500 y 390×844, escala 1:1, no miniaturizar SVG. Medir fuentes, límites, solapamientos, ejes y recortes; partir figuras o paginar. Aceptación final exige revisión visual de toda la edición regenerada en ajuste de ancho; preflight vectorial no sustituye QA06.
- **C04. Artistas y tiempos.** Registro de obra, versión/edición, URL autorizada, timestamp mm:ss, evento, método y evidencia. Diferenciar marca de localización en set, capítulo de tutorial y evento interno verificado en obra. No descargar música protegida, no reconstruir pasajes, ni inventar marcas o transferirlas entre versiones. Si no existe análisis publicado específico o verificación lícita, BLOCKED_TIMESTAMP; una marca documental o ejercicio original no cierra el control. Proponer alternativas documentadas a Dirección. No permitir PDF definitivo mientras C04 siga bloqueado.
- **C05. Audio y recursos.** Estado por vínculo EXACT (en el alcance de receta), PARTIAL, RELATED (contextual), NEW_AUDIO (pendiente), nunca usar un clip tímbrico como A/B. Registrar notas, eventos, parámetros, duración, niveles, variables/constantes, semántica y hash. Cotejar cada AU con MP3/WAV, manifiesto, ZIP, Drive por relectura y acceso autorizado (sin alterar permisos). Decodificar todos los QR; comprobar que etiqueta, URL, archivo y receta coinciden, no sólo que la URL exista. Distinguir auditoría objetiva/relectura de escucha humana requerida. Preparar receta de audio faltante, no generar audio ni rellenar recursos fuera de autorización. QA08 es independiente, no auto-certificable.

**Puertas fail-closed:** PREPRESS_SOURCE_READY sólo para fuentes y evidencias revisables; NO_GO_PDF_REBUILD hasta cierre verificable C01–C05 y autorización expresa posterior. F07 no genera PDF nuevo ni otro género, ni cambia el R1. Al autorizar nueva edición, usar nombres/revisiones distintos, validación diferencial, QA01–QA07 sobre cambios efectivos y auditoría QA08/aceptación humana antes de F08/F09. No confundir prueba de diseño con build ni aceptación definitiva. Conservar matriz y dictamen por control, diferencias, faltantes y hashes; bloquear si falta correspondencia, fuente, integridad o seguridad. No reutilizar un PASS de edición anterior para una edición cambiada.
