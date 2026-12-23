# FM1 STUDIO LAB — Leyenda gestos v1.0

**ID:** STD-GESTOS-001 · **Fecha:** 2026-12-23 · **Responsable documental:** DOTJAV  
**Estado:** convención visual aprobada por el propietario; incorporación al estándar y adopción por módulos pendientes de integración y revisión individual.  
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
