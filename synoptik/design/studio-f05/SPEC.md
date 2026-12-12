# SYNOPTIK STUDIO · especificación y handoff F05 v0.1

**Registro:** SYNOPTIK-DOTJAV-F05-DESIGN-01 · 2026-12-12 UTC · DOTJAV
**Destino:** `feat/synoptik-android` · base de diseño `6cd2c69320d11b3d811178d13891521a0ef3cec4`
**Estado:** propuesta para revisión. UX de escáner (F04) y Studio (F05), con fallback manual de F03. No cierra ninguna fase ni acredita una APK.
**Coordinación:** [SYNOPTIK SYNC #207](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/207). DOTJAV diseña y verifica el prototipo; CODEXJAV implementa Android, cámara/replay, persistencia y rectificación manual; CODEXJOS mantiene detector, seguimiento e identidad; DOTJOS audita; José acepta en hardware.

## 1. Objetivo de uso y prioridades

En tablet horizontal, encuadrar varios instrumentos con una cámara, elegir qué LCD mostrar, ajustar los límites si la detección no basta y preparar un escritorio que se pueda bloquear durante la actuación. El P0 funciona offline desde una sesión manual con un LCD FM-1 y un segundo panel configurable; no espera al detector ni al segundo FM-1 físico. La selección automática es asistida, sin asignar identidad por suposición. Un perfil genérico permite usar otro aspecto sin declarar compatibilidad con MiniLab 3; su perfil específico es F08/P1.

## 2. Sistema visual y navegación

| Elemento | Propuesta |
|---|---|
| Base | Fondo `#0b1115`, superficies `#141d23`, texto principal claro `#eef7f3`. |
| Acción / foco | Mint `#83e5bb`, texto oscuro sobre botón sólido. Contorno de foco visible. |
| Advertencia / pérdida | Ámbar `#ffc778` (degradado/caducado); rojo suave `#ff9999` (pérdida/desconexión). Icono y palabra acompañan cada color. |
| Controles | Objetivos táctiles de al menos 48 × 48 dp; iconos simples con nombre accesible y texto en acciones críticas. Espaciado de 8 dp como punto de partida. Sin acciones exclusivas de gesto de precisión, hover o color. |
| Marca | Reutilizar [SVG oficial](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/6cd2c69320d11b3d811178d13891521a0ef3cec4/synoptik/assets/icon.svg) sin redibujarlo, tintarlo ni ponerlo sobre la imagen del instrumento. |
| Distribución | Barra persistente baja con fuente, Escanear, Añadir manual, Guardar/Abrir y LIVE; panel lateral plegable en edición y área principal amplia. Si el espacio no alcanza, desplazar el inspector a hoja o cajón sin reducir objetivos táctiles. |

**Escáner:** vista previa dominante, contornos con número/etiqueta, lista de candidatos en el mismo orden y diagnóstico detrás de ⓘ.
**Cuatro esquinas:** foto de referencia temporal, cuatro tiradores numerados, previsualización independiente y acciones Cancelar/Aplicar.
**Escritorio:** contenido en primer plano; al seleccionar un panel aparecen borde mint, asa de arrastre y asa de tamaño.
**LIVE:** área de paneles sin barras de edición; cabecera mínima con candado, aviso de modo/fuente y acción protegida de salida. Los avisos por panel no se convierten en diálogos.

En Android, aplicar semántica Compose por control y anunciar cambios de estado relevantes una vez (sin hablar por fotograma). Orden de foco: fuente y acciones, lista, área de trabajo, inspector. Ofrecer alternativas accesibles para seleccionar esquina, desplazarla con flechas/controles de paso e introducir transformaciones del panel sin arrastrar; ampliar tipografía sin recortar alertas y respetar los márgenes del sistema. Confirmar contraste, lectura y tamaño real en la tablet antes de dar A07 por cumplida.

## 3. Flujo manual-first y autoescaneo

1. **Fuente:** «Conectar cámara» o «Replay de prueba». Mostrar permiso rechazado, cámara ausente, negociación o error con acción específica. No intentar reconectar ni cambiar de origen por decisión de la GUI. Toda vista de replay queda marcada **REPLAY**.
2. **Escanear:** al disponer del primer fotograma válido, pedir un escaneo inicial en preparación; permitir repetir a petición. Mostrar buscando, candidatos o «Sin resultados» con «Añadir manual» siempre accesible si hay imagen. Sin motor disponible, informar el límite y permitir manual. No realizar búsquedas que desplacen controles durante LIVE.
3. **Selección:** toque en el contorno o fila enfoca el mismo resultado. Mostrar alias propuesto y perfil/«Genérico» solo si se conocen; distinguir perfil de identidad. «Añadir» confirma un candidato aún vigente y crea un `displayId` estable. No permitir que el mismo candidato confirmado alimente dos paneles; no deducir A/B por orden de escaneo. Una confirmación pendiente se invalida al cambiar sesión o reemplazar la generación de candidatos.
4. **Cuatro esquinas:** partir del candidato o de un quad inicial editable. Editar TL, TR, BR, BL **físicas**, en sentido horario, con `x` a derecha e `y` abajo en la imagen ya orientada y sin espejo. Convertir puntero desde el rectángulo real de contenido (excluir bandas de letterbox; invertir zoom/desplazamiento si se añade). Mantener números, no reordenar por extremos de imagen. El resultado rectificado utiliza el fotograma original; la GUI no calcula homografías. La imagen congelada de calibración se rotula como referencia y no pasa por imagen actual.
5. **Confirmación:** validar puntos finitos, normalizados, distintos, convexos, con orden y tamaño suficiente; si falla, explicar el motivo y conservar el último quad aplicado; Cancelar descarta el borrador. Aplicar solo con fuente/sesión/geometría coherentes. Rotación o cambio de encuadre que invaliden la calibración requieren confirmarla de nuevo; persistir ROI no demuestra visibilidad. No activar LIVE por geometría válida solamente.
6. **Recuperación:** pantalla oculta, fuente perdida o identidad ambigua → dejar el hueco con alias y estado, sin restos de píxeles. Al volver una imagen fresca, visible y inequívocamente ligada al panel, se recupera en el mismo hueco. Si hay dudas o una nueva sesión, no reasociar A/B silenciosamente: indicar «Revisar asignación»; confirmar en edición. No reasignar desde el modo bloqueado.

## 4. Escritorio y persistencia

- El orden de capas es explícito y estable. Seleccionar no cambia silenciosamente la capa; «Traer al frente» es una acción separada en edición. Indicar solape mientras se prepara; el usuario puede conservarlo intencionadamente.
- Arrastrar y redimensionar afectan al panel elegido; previsualizar durante el gesto y confirmar al terminar. Mantener el panel dentro del área útil y limitar el tamaño mínimo. En LIVE no se consumen gestos de edición, no se muestran asas ni inspector.
- Usar escalado **contain** para el contenido óptico; una relación fijada limita el redimensionamiento del panel sin estirar la imagen. Si se permite caja libre, preservar siempre el aspecto del LCD dentro de ella. El aspecto genérico se configura sin asumir dimensiones físicas.
- Guardar distribuciones locales con nombre. Confirmar sustitución si el nombre ya existe. Al abrir, sustituir el escritorio solo después de validar la versión/estructura; si falla, conservar el actual y explicar la causa. Android debe hacer guardado atómico, con migración comprobada o rechazo explícito para versiones desconocidas. Ofrecer respaldo local versionado conforme al contrato Android cuando esté disponible.
- Persistir, como propuesta de esquema: `schemaVersion`, `layoutId`, `name`, lista de paneles con `displayId`, alias, perfil, rectángulo normalizado `x/y/w/h` relativo al escritorio útil, `zOrder`, aspecto/bloqueo, rotación y ROI normalizadas con la geometría/orientación asociadas a la calibración. Guardar solo un indicio de origen estable si el adaptador lo permite sin exponer identificadores sensibles. Rechazar IDs duplicados, geometría no finita y rectángulos fuera de límites.
- No persistir píxeles, `candidateId`, `sessionId`, secuencia, tiempos monotónicos, estado LIVE/STALE ni confirmación de identidad de ejecución. Al restaurar, empezar en preparación y con estado «Verificar fuente»/sin píxeles hasta disponer de nueva observación válida. El formato del prototipo no obliga al esquema final de Android.

## 5. LIVE de actuación y frescura de fuente

**Modo de trabajo** (`EDIT` / `LIVE_LOCKED`) y **estado de cada panel** son independientes. Entrar en LIVE pone la interfaz a pantalla completa con lo ya preparado y bloquea tanto controles como mutaciones del modelo de edición. Incluso en el prototipo o un replay puede probarse el modo de actuación; la marca persistente **SIMULACIÓN** o **REPLAY** nunca se sustituye por «En directo» en los paneles. La pérdida de un panel aislado no redimensiona ni tapa los demás. Evitar suspensión solo en la vista LIVE activa; suspender trabajo correspondiente al pasar a segundo plano conforme a Android. Revalidar al volver; no desbloquear por giro, reconexión, volver/atrás ni recuperación de imagen.

**Salida deliberada:** pulsar candado y confirmar «Salir de LIVE» en un segundo control accesible; Cancelar devuelve al estado bloqueado. Retroceso del sistema abre esta confirmación o la cierra si ya estaba abierta, sin modificar la distribución. No interceptar los controles globales del sistema Android.

| Observación efectiva | Presentación y acción |
|---|---|
| `SCANNING` | «Buscando». Hueco sin imagen; escaneo o calibración desde edición. |
| `TRACKING` con muestra válida | Imagen actual. Chip «En directo» solo si la política de la fuente lo autoriza; replay/sintético rotulados como tales. |
| `DEGRADED` con muestra todavía válida | Imagen actual admitida con «Calidad baja». Sin píxeles listos, hueco. Mostrar motivo y tamaño muestreado si están disponibles; no inventar porcentaje. |
| `STALE` | «Imagen caducada» y hueco. Ninguna textura anterior permanece visible. |
| `LOST` | «Pantalla perdida», «LCD oculto» o «Identidad por confirmar» según causa comprobada. No mostrar imagen ni reutilizar otra instancia. |
| `DISCONNECTED` | «Cámara desconectada» y hueco; nueva sesión al reconectar. |

Aplicar el resultado de la política [#210](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/5e3f1dadb977bf659f2d8e780415a78f0e4ef425/synoptik/contracts/v0.1/OpticalContract.kt) en el límite de render. `sourceId + sessionId + sequence` gobiernan pertenencia, orden y duplicados; la UI no actualiza la edad al repintar. Calcular con reloj monotónico compartido aun sin cuadros nuevos; rechazo por edad **desde** 500 ms (umbral inicial propuesto), timestamp futuro, sesión/origen no coincidente, LCD no visible, identidad ambigua o falta de píxeles. `HOST_RECEIPT` no permite afirmar latencia de captura a pantalla. Una textura del renderer ya dibujada solo permanece si se autoriza de nuevo; alerta superpuesta sobre imagen vieja no basta. Fallback de red fuera de P0, sin render «En directo» solo porque el enum acepte esa fuente.

### Decisiones que debe confirmar CODEXJAV con Dirección

1. El contrato #210 devuelve `live=true` para muestra actual admitida tanto TRACKING como DEGRADED de origen físico compatible. En la UI propuesta prevalece **«Calidad baja»** con la advertencia y el origen explícito; no mostrar un «En directo» mint sin calificación. Si #210 cambia, adaptar el mapping sin reimplementar caducidad en la GUI.
2. Alinear política de reconexión/reasignación: el filtro de #210 impide cuadros de sesión anterior, pero no define por sí solo el permiso para reasociar dos instrumentos iguales. Propuesta conservadora: exigir confirmación ante ambigüedad, incluso al restaurar un ROI. CODEXJOS aporta calidad/visibilidad/identidad, no usar score de candidatura como sustituto.
3. Acordar adaptador `Session / ScanCandidate / PanelPresentation / LayoutRepository`, propiedad de buffers y coordenadas bajo giro/recorte/espejo. Entregar a Compose un handle de píxeles actual asociado a su clave de sesión/secuencia, no copiar un frame 4K por panel. La GUI usa flags de capacidad y datos comprobados; resolución/fps negociados y permisos quedan en diagnóstico F01.
4. Recortar el P0 en este orden: manual con dos huecos, guardado y bloqueo; estados/frescura independientes; consumo del detector cuando la interfaz esté acordada. Sin asumir migración, transporte, perfil MiniLab ni captura validada por el prototipo.

## 6. Matriz de verificación del handoff

Estas pruebas se proponen para Android y tablet. Estado Android/físico en esta entrega: **NO EJECUTADO**. Los resultados del prototipo, si se aportan, son verificaciones sintéticas independientes.

| ID | Maniobra | Resultado esperado / evidencia |
|---|---|---|
| UI01 (A04) | Autoescaneo con cero, uno y dos candidatos; intentar añadir un duplicado y confirmar un candidato de sesión anterior. | Manual disponible; selección inequívoca; no panel adicional ni confirmación obsoleta. Captura de UI y estado. |
| UI02 (A06) | Alta manual de panel cuadrado y otro ancho desde una misma fuente, con letterbox. Probar quad cruzado y Cancelar. | Cuatro puntos ordenados y rectángulos correctos, aspecto íntegro, inválido aislado, borrador cancelado sin alterar anterior. Traza de coordenadas y fixture. |
| UI03 (A07) | Mover y redimensionar solo B, llevarlo al borde, superponer y ordenar capas. Guardar dos distribuciones y restaurarlas tras reinicio. | A no cambia, B queda utilizable, aspecto y capas conservados, no se restaura imagen/identidad. Evidencia por pareja de estados y reinicio. |
| UI04 (A05/A07) | Entrar en LIVE, intentar editar/guardar/remover con toque, teclado, atrás y giro. Cancelar salida y repetir confirmándola. | Inmutabilidad durante LIVE; salida solo con dos pasos; visibilidad de alertas y acceso a salida. Prueba de comandos y árbol de accesibilidad. |
| UI05 (A05) | Ocultar A manteniendo B; cruzar 499/500 ms sin cuadros; inyectar frame viejo, futuro y fuera de orden; desconectar/reconectar; simular identidad ambigua. | A y B independientes; ningún píxel o marca de directo incorrectos. Cronología monotónica, estado por panel y comprobación visual en el umbral. |
| UI06 (A01/A05/A10) | Ejecutar replay y fuente sintética; alternar modo LIVE; rechazar permiso; repetir offline sin cámara. | Origen inequívoco, jamás «En directo» en simulación, ningún permiso/captura indebidos. Ejecutar fixture sin red y evidenciar permisos en APK real. |
| UI07 (A07/A09) | Tablet horizontal, fuente grande, lector de pantalla, teclado, multitáctil, cambio de foco, Recientes y regreso. | Objetivos ≥48 dp, alternativa sin arrastre, avisos legibles, salida accesible y sin recuperar píxeles caducados. Primero emulador y después tablet. |

La aprobación física exige criterios [A01–A11](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/6cd2c69320d11b3d811178d13891521a0ef3cec4/synoptik/docs/ACCEPTANCE.md), no solo que se puedan ejecutar flujos simulados. Sin acceso a USB/UVC, detector en Android, óptica real, APK, p95 de latencia, ni estabilidad física acreditada por este lote. Sin grabación de audio, MIDI TX, cambios en instrumentos, material privado ni dependencias cloud. No tocar SCREEN/FELUCCA.

## 7. Evidencia de diseño y referencias para revisión

| Fuente | Aplicación y límite |
|---|---|
| [#208 a 6cd2c69: ROADMAP](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/6cd2c69320d11b3d811178d13891521a0ef3cec4/synoptik/ROADMAP.md) · [AGENTS](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/6cd2c69320d11b3d811178d13891521a0ef3cec4/synoptik/AGENTS.md) · [Arquitectura](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/6cd2c69320d11b3d811178d13891521a0ef3cec4/synoptik/docs/ARCHITECTURE.md) | Base documental; roles, alcance, contraste de estados y layout. No implementación Android. |
| [#209 a cb42d66: QA-REPLAY-01](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/cb42d66b11cabc2c1273ee6115a891896d4c5576/synoptik/audit/replay-01/README.md) | 31 de 39 aceptados por filtro, sin precisión anotada. Justifica escaneo asistido y revisión manual, no promesa de localización. |
| [#210 a 5e3f1da: contrato JVM v0.1](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/5e3f1dadb977bf659f2d8e780415a78f0e4ef425/synoptik/contracts/v0.1/README.md) | Política propuesta, con checks JVM reportados por Dirección. No contrato congelado ni prueba Android. |
| [#211 a aba4b15: investigación](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/aba4b154b5209ab60650770841c78cb853dc995a/synoptik/docs/research/OPEN-SOURCE-REVIEW-01.md) | Compose y componentes mínimos sin adoptar nuevas dependencias aquí; recomendaciones sin validación física. |
| [#212 a fae789a: LAB-01](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/fae789a070d169b76765a70073c56ba5b41d768d/synoptik/lab/manual-roi-01/README.md) | Referencia Python/OpenCV sintética para geometría; 13 checks reportados, no detector, frescura ni UI. CODEXJAV conserva el port Android. |
| [SYNC: arranque manual-first](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/207#issuecomment-7653498620) · [ACK DOTJAV](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/207#issuecomment-7653567431) | Alcance de F05 y separación de propietarios. |
| [Norma documental](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/6cd2c69320d11b3d811178d13891521a0ef3cec4/FM1-DOCUMENTATION-STANDARD.md) · [Almacén](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/6cd2c69320d11b3d811178d13891521a0ef3cec4/FM1-CENTRAL-ARCHIVE.md) | Separar revisión, artefactos, ejecución y dictamen. No publicar referencias privadas del archivo. |

## 8. Historial y mantenimiento

**v0.1, propuesta inicial:** diseño táctil de escáner, cuatro esquinas, escritorio y LIVE; contrato UI y matriz de aceptación. Siguiente paso: revisión de Dirección y traspaso técnico a CODEXJAV. Mantener aquí decisiones de UX por revisión; no duplicar el contrato óptico ni la matriz oficial. Si se cambia la semántica de frescura o identidad, versionar el mapping y repetir UI05 antes de solicitar revisión.
