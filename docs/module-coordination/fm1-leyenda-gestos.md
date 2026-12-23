# FM1 STUDIO LAB — Leyenda gestos v1.0

**ID:** STD-GESTOS-001 · **Fecha:** 2026-12-23 · **Responsable documental:** DOTJAV  
**Estado:** convención visual y perfil aplicado aprobados por el propietario; incorporación al estándar y adopción por módulos pendientes de integración y revisión individual.  
**Relación:** extensión de [STD-LESSON-001](fm1-studio-lab-lesson-standard.md), compatible con [SOP-EMU-LCD-001](fm1-studio-lab-emulator-sop.md) y [FM1 DOCUMENTATION STANDARD v1.0](../../FM1-DOCUMENTATION-STANDARD.md).

## 1. Decisión y alcance

Desde esta fecha se utilizará el nombre **Leyenda gestos** para el lenguaje visual común de todas las guías visuales del universo MWAVE-FM1. Aplicación en todas las nuevas guías y en revisiones futuras de las existentes, incluso si corresponden a otro firmware, equipo musical o interfaz táctil. Adaptar el dibujo y los controles al equipo y revisión real; conservar el significado de los símbolos. No regenerar masivamente las versiones históricas ni reactivar proyectos pausados. La convención no acredita funciones del firmware ni habilita ejecución, hardware o permisos.

## 2. Lámina de referencia aprobada

![Leyenda gestos: giros, pulsaciones cortas, largas, dobles, simultáneas y secuencia numerada](assets/fm1-leyenda-gestos-v1.svg)

[Fuente vectorial reutilizable](assets/fm1-leyenda-gestos-v1.svg). Lámina conceptual evaluada por el propietario el 23/12/2026, 18:42 hora peninsular. Los valores +3, −2 y 2 s y los nombres de controles son ejemplos ilustrativos, no instrucciones de un firmware.

## 3. Vocabulario visual

| ID estable | Gesto | Símbolo visual y etiqueta | Semántica |
|---|---|---|---|
| ROT_CW | Giro horario | Arco con punta en sentido horario, visto desde el frontal; GIRA DERECHA / +N pasos | Girar el control a la derecha; N solo si la cantidad de pasos está acreditada. |
| ROT_CCW | Giro antihorario | Arco con punta antihoraria; GIRA IZQUIERDA / −N pasos | Girar a la izquierda; el signo expresa sentido físico, no necesariamente incremento del parámetro. |
| PRESS | Pulsación corta | Un punto y flecha hacia el botón; PULSA ×1 | Pulsar y soltar una vez. |
| HOLD | Pulsación larga | Reloj; MANTÉN + duración | Mantener y liberar según la instrucción verificada. |
| DOUBLE | Doble pulsación | Dos puntos y dos flechas; PULSA ×2 | Dos pulsaciones con liberación entre ambas; ventana temporal solo cuando esté acreditada. |
| CHORD | Pulsación simultánea | Dos controles resaltados unidos con «+»; JUNTOS | Acciones solapadas; indicar si hay que mantener uno, pulsar otro y soltar en un orden concreto. |
| SEQUENCE | Secuencia ordenada | Insignias 1, 2, 3 y flechas rectas entre acciones | Ejecutar de izquierda a derecha (arriba a abajo en móvil), nunca en paralelo. |

Teclas musicales: reutilizar PRESS/HOLD/CHORD según el gesto y añadir nombre de nota u octava comprobados o posición física. Un encoder pulsable admite PRESS y ROT_CW/ROT_CCW por separado; no asumir que es pulsable. Para un control continuo no inventar detentes: indicar sentido y valor final observable. Si aparece un gesto no cubierto (p. ej. arrastre), documentar su símbolo y significado en una extensión versionada; no reutilizar un símbolo con una semántica distinta.

## 4. Composición y accesibilidad

- **Rojo:** identifica el control físico o visual afectado, con resaltado tenue de STD-LESSON-001: #E65B5B, relleno 0.22, contorno #C84B4B. El resto del panel queda neutro. No cubrir etiquetas.
- **Mint (#70F2CC):** indica la acción, punta de flecha, reloj, puntos y números de orden. Los conectores de secuencia pueden ser neutros como en la lámina. No usar rojo para representar el sentido del movimiento.
- Forma, flecha, número y etiqueta legibles hacen el gesto interpretable sin distinguir colores. Cada símbolo tiene equivalente textual en español y, en HTML, texto accesible. Evitar depender de emoji de plataforma; usar vector embebido o iconos equivalentes.
- Incluir una sección «Leyenda gestos» accesible desde el índice o comienzo de la guía; en cada paso, situar símbolo y etiqueta junto al control realmente resaltado. Mantener el diseño de tres zonas LCD / explicación / panel y su adaptación móvil, sin tapar LCD ni nombres. El dibujo del control no sustituye la captura LCD auténtica.
- La combinación de dos controles + JUNTOS se distingue visualmente de la lista numerada con flechas. No usar «+» entre acciones sucesivas. Si son necesarias varias acciones para un solo resultado, desglosarlas o numerarlas inequívocamente.

## 5. Integración en el contrato de paso

Conservar la estructura conceptual de STD-LESSON-001; añadir `gesture_legend_version: "1.0"` a los metadatos de guía. Correspondencia de `action.gesture` con los IDs de esta tabla. En una secuencia usar una lista ordenada de acciones individuales; en CHORD declarar los controles participantes y, cuando proceda, la relación temporal mantener/pulsar/soltar. Etiquetar dirección, cantidad, duración, objetivo y estado previo con datos comprobados. Campos inaplicables o no comprobados se conservan nulos; no completar por analogía. Esta extensión es documental, no un cambio de API o del runtime de ningún módulo.

Ejemplo conceptual (no reproducible como receta de firmware): SEQ/PRESS ×1 → KNOB 1/ROT_CW +3 pasos → SAVE/HOLD 2 s. En una guía verificada los tres gestos, nombres, cantidad y duración deben vincularse a evidencia propia del perfil.

## 6. Puerta de revisión por guía

- [ ] Indica `Leyenda gestos v1.0` y muestra su leyenda.
- [ ] Cada paso identifica equipo, versión, control y gesto; flechas y números coinciden con la acción escrita.
- [ ] Se distinguen giro horario/antihorario, corta/larga/doble, simultánea/secuencia; no depende solo del color.
- [ ] Cantidad, duración, combinación y resultado no exceden evidencia disponible; datos desconocidos no se inventan.
- [ ] Dibujo/control corresponde al perfil; captura de LCD conserva píxeles y procedencia según SOP.
- [ ] Símbolos y etiquetas no se solapan con controles o LCD en escritorio, tablet y móvil; HTML autónomo, navegación y alternativa textual.
- [ ] Registra revisión de guía, revisión de esta norma, resultados y limitaciones. Archivo privado conforme a CENTRAL ARCHIVE v1.4 cuando corresponda.

Registrar por separado CONVENTION_DOCUMENTED, GUIDE_APPLIED, GUIDE_QA, CONTROL_MAP_VALIDATED, LESSON_VERIFIED y ARCHIVE_STATUS. El ejemplo aprobado es diseño conceptual, no prueba de hardware, firmware ni compatibilidad de navegador. La adopción se acredita guía a guía.

## 7. Difusión y responsabilidades

STUDIO LAB mantiene la fuente de la convención. PRACTICE, FIRMWARE LAB, ARTIST LAB, AUTO PATCH, EMULATOR/QA, SCREEN, SYNOPTIK, SEQTIK, TRACK STUDIO y demás módulos con guías visuales reutilizan el patrón cuando sea pertinente en su ámbito autorizado. Los módulos de investigación pueden citarlo sin crear tutoriales nuevos. CHOA comprueba coherencia, no duplicación y evidencia; CHOCOR deriva dependencias reales en sus registros existentes. DIRECCIÓN registra la decisión y las adopciones comprobadas. No se asigna un nuevo agente, destino CHO, automatización ni actividad a proyectos pausados. No se modifica el maestro privado ni ramas de producto.

## 8. Historial y fuentes

- v1.0: nomenclatura, seis gestos y secuencia, color, posición, cantidades/tiempos y revisión transversal. Decisión del propietario el 23/12/2026.
- Base documental: [PR #276](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/276), revisión `d4b9625fb2fafdd095d3430099d54177c781780a`.
- Arquitectura: [FM1 UNIVERSE](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/main/FM1-UNIVERSE.md), blob `8944863fa505205419f8d356fbefac3f9cb1e559`; JSON blob `d72c3a46886098a4e37eabdfd6abc38ab0f491a0`.
- Lámina original propia, SVG 1440 × 1260, sin referencias externas. No se incluyen recursos privados, LCD inventados ni originales protegidos.


## 9. Perfil de aplicación aprobado (23/12/2026, 19:04 Europe/Madrid)

El propietario acepta el diseño utilizado en las seis guías corregidas y dispone que las siguientes se realicen siempre de esta manera. La semántica de **Leyenda gestos v1.0 / STD-GESTOS-001** no cambia; se fija el perfil aplicado como referencia de composición. Usar la [plantilla HTML autónoma del perfil aplicado](assets/fm1-leyenda-gestos-plantilla-v1.html), que reutiliza los estilos e iconos vectoriales de la entrega aceptada y los presenta en un ejemplo sintético sin materiales protegidos. No es una guía de firmware ni un mapa físico.

### 9.1 Composición reproducible obligatoria

1. Conservar diseño base de FM1 STUDIO LAB: fondo oscuro, LCD auténtico a izquierda, explicación «Qué hacer» y «Qué debes ver» en el centro, panel de referencia a derecha. En móvil apilar las zonas, mantener escala proporcional y lectura vertical. No sustituir capturas ni audios originales.
2. Insertar al inicio, antes del índice de pasos, un bloque visible `Leyenda gestos v1.0` con los siete símbolos de la lámina y explicación de rojo/control, mint/acción. Usar `#leyenda-gestos` como ancla única dentro del documento. Añadir acceso «ⓘ Leyenda» desde cada paso. No basta con un póster aislado.
3. En cada paso reconstruir **solo** el resaltado en el esquema de panel: marcar en rojo tenue todos los mandos y teclas que realmente intervienen, corregir resaltados que contradigan la acción escrita; dibujar el arco mint directamente alrededor del knob correspondiente cuando el sentido esté acreditado. El panel conserva su propio mapa/revisión: no trasladar posiciones entre instrumentos sin comprobarlas. En una observación sin actuación no resaltar un botón como si hubiera que pulsarlo. No cubrir etiquetas.
4. Debajo del panel, «Gestos del paso»: fichas compactas con icono mint a la izquierda, nombre del control y detalle breve a la derecha. Cuando haya varias acciones, mostrar números circulares mint y flecha vertical hacia la siguiente. La combinación simultánea usa una única ficha con «+» y detalla mantener/pulsar/soltar; no numerarla como dos acciones independientes. Las teclas sucesivas se pueden agrupar en una ficha con orden explícito de notas o posiciones (incluidas las repeticiones); no confundir posición física con altura resultante. Evitar la antigua etiqueta genérica que no expresa el gesto.
5. Conservar los textos originales de la lección, estado inicial, resultados, procedencia, avisos y límites. No inferir el giro, detentes, duración o pulsación a partir del control resaltado o de otra versión de firmware. Si solo se conoce el objetivo de ajuste, mostrarlo como tal. Las cantidades de ensayo virtual deben identificarse como virtuales, no como detentes físicos certificados.

### 9.2 Estados auxiliares del perfil aplicado

No sustituyen a los siete gestos de v1.0 ni atribuyen acciones nuevas al firmware. Se utilizan cuando la evidencia no permite una instrucción más específica.

| ID en HTML | Indicador | Regla |
|---|---|---|
| ROT_UNSPECIFIED | Círculo mint discontinuo y «?» | Giro hasta valor/estado conocido, sin flecha direccional ni cantidad inventada. |
| OBSERVE | Ojo mint | Esperar, escuchar o comprobar sin pulsar. No resaltar un control innecesario. |
| REFERENCE | Círculo discontinuo con aviso | Preparación o ajuste descrito sin gesto exacto. No inventar el mando. |
| CONDITIONAL | Mismo aviso, texto condicional explícito | Alternativa o ajuste solo si se cumple la condición; no resaltar como acción obligatoria. |

### 9.3 Implementación reusable

- Copiar del ejemplo HTML las reglas de estilo `.lg-*` y los SVG de la leyenda/fichas; el SVG es propio, embebido y sin llamadas externas. Mantener el tema y distribución de la guía anfitriona. Los colores y dimensiones del perfil son: #70F2CC, #E65B5B con opacidad .22, #C84B4B; fondo de ficha #101b2a; icono viewBox 0 0 36 36 de 34 × 34 CSS px; tarjetas con ajuste de texto y contraste. La leyenda se adapta a dos columnas en móvil, una bajo 340 px. Asegurar que un CSS previo de SVG no tape el icono ni el control; incluir atributos SVG explícitos de color y trazo.
- Identificar el contenedor de cada paso: `data-gesture-legend-version="1.0"`. La estructura `.lg-step-actions` contiene `.lg-step-title`, `.lg-action[data-gesture]`, el SVG `.lg-icon`, `.lg-action-control` y `.lg-action-detail`. Usar `.lg-order` en series y `.lg-connector` entre fichas; `.lg-panel-highlight` y `.lg-panel-motion` para el panel. Los IDs de `data-gesture` son los de secciones 3 y 9.2. Las fichas son descripción visual, no eventos ejecutables ni API desplegada.
- La plantilla tiene dos pasos sintéticos y hueco explícito para LCD auténtico. Sustituir solo ese hueco por una captura admitida y el esquema genérico por el dibujo autorizado del equipo. No copiar los controles A/B ni los valores de ejemplo como receta.
- Entrega de revisiones: mantener nombre de cada guía si lo pide el propietario, preservar original inmutable, empaquetar solo HTML corregidos en ZIP versionado, verificar CRC, nombres y contenido. Cada HTML contiene sus recursos embebidos. No publicar los paquetes de práctica, LCD, audios, fuentes protegidas o ubicaciones privadas en GitHub.

### 9.4 Validación de referencia y evidencia

Entrega privada de seis HTML (23/12/2026), aceptada visualmente por el propietario; evidencia agregada del productor DOTJAV:

| Guía / perfil | Pasos revisados | Fichas aplicadas |
|---|---:|---:|
| Felucca 1.8.4 R2 rediseñada | 15 | 42 |
| SHRUB 2.70 R4 | 23 | 28 |
| SKIFF 2.8 R2 | 19 | 25 |
| JIANT V10.9.61 R1 | 22 | 27 |
| SLOOP WASM R1 | 17 | 24 |
| SLOOP 2.8.5 R1 | 21 | 29 |
| **Total** | **117** | **175** |

ZIP: 11.392.378 bytes, SHA-256 `3cf7b7b0558653656d62854ae33ce6f00182d46ebbdd1087b4497c3a2e03ad9c`. Se verificaron 6/6 nombres exactos, CRC y relectura de entradas; 117 imágenes LCD y 15 audios permanecen idénticos en sus bytes embebidos; recursos data URI y scripts originales intactos, texto no afectado y anclas internas comprobados. Reversión de las intervenciones visuales reconstruye 6/6 originales byte a byte. Se inspeccionó una muestra gráfica de los seis tipos de paso sobre el dibujo referencial. El propietario reportó satisfacción con la entrega. **No se ha acreditado apertura en navegador objetivo, mapa físico, nuevas pruebas de firmware ni adopción de otros módulos.** La plantilla pública se verificó estructuralmente, sin recursos remotos ni scripts; no certifica el comportamiento de un navegador.

### 9.5 Control futuro

Cada productor usa el perfil aplicado en nuevas guías y en revisiones de las existentes. Por guía registrar la versión, nº de pasos/fichas, comprobación de medios conservados, mapa del equipo, revisión visual, navegación y pruebas de navegador por plataforma; informar cualquier limitación. No afirmar que una aprobación estética sustituye los gates de SOP-EMU-LCD-001, STD-LESSON-001 o archivo. CHOA revisa el contenido y coherencia; CHOCOR comunica dependencias; los módulos adoptan según sus ciclos autorizados. No duplicar maestros o guías privadas, no reactivar pausados, no alterar código ajeno ni habilitar hardware.

