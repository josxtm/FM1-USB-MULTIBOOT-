# STEPPA R2 · S09 · Diez fichas de práctica

**Estado: BORRADOR DOCUMENTAL, NO VALIDADO EN HARDWARE.** Guion [#142, revisión 251e9949](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/251e9949b9be3112ee8ccc7e83f26dc1f575d0af/fm1-practice/knowledge-base/reports/STEPPA-GUION-MAESTRO-v1.0.md). Orden P1–P10 preservado. Las rejillas e ideas musicales son ejercicios originales, no referencias de corpus ni recreaciones de artistas. No se ha tocado el maestro PRACTICE, firmware, bootloader o hardware. Sin ZIP/HTML integrado.

**Ficha del instrumento.** STEPPA **1.0.1** es un firmware de DanZai para M‑VAVE FM‑1 con patrones y canciones, edición secuencial, dos partes de bajo, batería, síntesis, FX y JAM. El modo de ensayo previsto es FM‑1 ya instalado y autorizado, nunca el instalador. Fuentes: [manual 1.0.1](https://danzaimusic.com/firmware/steppa/readme/), [referencia detallada STEP/PIANO](https://danzaimusic.com/firmware/steppa/install/), [reproductor de código](https://danzaimusic.com/firmware/steppa/play.html). La segunda página se cita por el texto del manual, **no** para instalar o restaurar nada. «Mesa offline» significa completar la rejilla, cálculo o protocolo en papel/archivo local, sin simular un resultado de STEPPA. Los nombres de pantalla son los rótulos del firmware. No activar USB, Bluetooth ni TX físico durante R2; cuando una ficha describe su extensión física, queda pendiente de autorización S08. Usar proyectos propios de prueba, sin sobrescribir canciones, slots ni presets anteriores.

## P1 · Reproducir un código

- **Objetivo:** comprobar qué identifica un código y diferenciar una base AUTO de una canción editada o un JAM. **Firmware:** STEPPA 1.0.1. **Dificultad:** inicial.
- **Modo:** mesa offline ahora; futuro ensayo en un FM‑1 ya preparado, sin red. El reproductor web es una alternativa **externa** que necesita cargar la página; no se presupone que funcione sin red.
- **Pasos:** prepara una tabla de dos pasadas con código, BPM mostrado, duración del patrón y observaciones de los primeros dos compases. Para un ensayo autorizado, elige una demo en `DEMOS` y pulsa `SAVE` mientras suena para ver su código; anótalo en privado. Desde `DEMOS` sin reproducción, abre `CODES` con `SAVE`, usa `OCT−` para entrar a `TYPE A CODE`, introduce el código y pulsa `PLAY`. Guardar el código de una demo no equivale a sobrescribir una canción. Compara escuchas iniciales sin mover el tempo, mute ni efectos.
- **Resultado esperado:** con el mismo código y mismo estado, reconoces la base y observas un tempo/patrón inicial congruente. No demuestra igualdad PCM ni restaura una improvisación.
- **Errores y evidencia:** si no coincide, revisa versión, transcripción y si estás en la demo o en una copia modificada; registra la diferencia, no ajustes hasta hacerla coincidir. Entrega la tabla sin divulgar código privado. [Manual: demos y códigos](https://danzaimusic.com/firmware/steppa/readme/).

## P2 · Primera canción de dos secciones

- **Objetivo:** montar una estructura mínima de cuatro compases con introducción y variante. **Firmware:** STEPPA 1.0.1. **Dificultad:** inicial.
- **Modo:** diseño offline en mesa; edición y escucha en equipo autorizado, pendientes.
- **Pasos:** dibuja A–A–B–B, con A y B de un compás. Diseña A con bombo y bajo; a B añádele un elemento rítmico. En proyecto de prueba, `START → NEW SONG` da una base generada, no un lienzo vacío. Elige un estilo apto (por ejemplo, techno o house si el menú lo ofrece), confirma un compás por patrón y usa dos patrones de trabajo. En `SONG`, coloca A y B con dos repeticiones cada uno; comprueba `PLAY SONG` antes de escuchar.
- **Resultado esperado:** A dura dos compases y el cambio a B llega en el inicio del tercero; la variante se distingue sin cambiar el tempo.
- **Errores y evidencia:** no confundas poner dos repeticiones con copiar el patrón dos veces y además duplicar repeticiones. Si solo suena el patrón seleccionado, comprueba el modo de reproducción. Evidencia: rejilla, número de repeticiones y verificación del cambio; no guardar sobre material anterior. [Manual: empezar y ordenar patrones](https://danzaimusic.com/firmware/steppa/readme/).

## P3 · Dos bajos con turnos claros

- **Objetivo:** separar un apoyo grave de una respuesta sin competir en cada ataque. **Firmware:** STEPPA 1.0.1. **Dificultad:** media.
- **Modo:** rejilla offline; escucha física pendiente de permiso.
- **Pasos:** prepara 16 pasos para un bucle minimal: BASS 1 en 1, 5, 9 y 13; BASS 2 en 4, 8, 12 y 16. Usa notas cortas de la escala del proyecto. En una copia de ensayo, selecciona `SPLIT` en la página `RECORD` y programa las líneas con `STEP`. Escucha una vuelta de cada pista en solo y otra con las dos al mismo volumen de referencia. Deja un hueco real entre el final de una nota y el ataque contrario.
- **Resultado esperado:** alternancia nítida; cuatro ataques por línea en el diseño. En JAM, `SPLIT` cambia la cuarta parte a BASS 2; no se prueba ni se deduce control de LEAD en ese modo.
- **Errores y evidencia:** si ambos selectores parecen señalar lo mismo, comprueba `JOINED/SPLIT`. Si se pisan aun con ataques alternos, acorta duraciones antes de subir volúmenes. Adjunta las dos rejillas y qué ocurre al hacer solo. [Manual: dos bajos](https://danzaimusic.com/firmware/steppa/readme/).

## P4 · Diseñar bajo y subgrave

- **Objetivo:** oír por separado un cambio de suboscilador y un cambio de filtro, sin atribuirlos a un preset o artista. **Firmware:** STEPPA 1.0.1. **Dificultad:** media.
- **Modo:** ficha A/B offline; programación y escucha en FM‑1 autorizado, pendientes.
- **Pasos:** anota una figura de una nota repetida y el nivel maestro de referencia. En la copia de prueba abre `EDIT` en la pista de bajo. A/B 1: modifica únicamente el nivel de `SUB`; deja su octava, filtro y amp envelope fijos. Restaura A. A/B 2: cambia únicamente `CUTOFF` en `FILTER` para probar un color más o menos brillante de acid/techno. Compara a volumen percibido semejante sin normalizar archivos de referencia.
- **Resultado esperado:** puedes describir por separado grave sostenido y brillo/contorno, e identificar qué control cambió.
- **Errores y evidencia:** más fuerte no siempre es más grave; distorsión, resonancia y altavoces pequeños también alteran la percepción. Si sub no se distingue, marca «no concluyente». Registra página, parámetro, valor mostrado y observación, no números objetivo universales. [Manual: páginas BASS](https://danzaimusic.com/firmware/steppa/readme/).

## P5 · Percusión con huecos para el bajo

- **Objetivo:** construir una rejilla techno de 16 pasos, con bombo de referencia y contraste de hi-hat. **Firmware:** STEPPA 1.0.1. **Dificultad:** inicial.
- **Modo:** rejilla offline; comprobación física opcional no ejecutada.
- **Pasos:** anota bombo 1‑5‑9‑13, caja 5‑13 y hat cerrado 3‑7‑11‑15. En un patrón de prueba, selecciona `DRUMS → STEP` y elige una voz antes de marcar su fila. Compara A con B, en la que solo quitas el hat de 15. Deja roll, azar y desplazamiento sin cambios para no añadir otra diferencia.
- **Resultado esperado:** cuatro bombos, dos cajas, cuatro hats en A y tres en B; la diferencia aparece al cierre del compás y no desplaza la caja.
- **Errores y evidencia:** no uses los números de canales MIDI como números de voz; si salen golpes inesperados revisa pista, voz, capas previas y efectos. Evidencia: rejilla por voz y conteo visual/auditivo de una vuelta. [Referencia STEP](https://danzaimusic.com/firmware/steppa/install/).

## P6 · Piano roll: nota, silencio y prolongación

- **Objetivo:** distinguir un nuevo ataque de una ligadura, y programar un motivo melódico corto. **Firmware:** STEPPA 1.0.1. **Dificultad:** media.
- **Modo:** rejilla y cursor teórico offline; verificación futura en equipo autorizado.
- **Pasos:** dibuja cuatro celdas: raíz, silencio, tercera de la escala, prolongación de esa tercera. En una pista `SYNTH` de ensayo, abre `PIANO` con `SEQ`; posiciona el cursor, introduce raíz, inserta `REST`, añade la tercera y extiéndela con `TIE`. Mantén las teclas separadas para no crear un acorde accidental. Vuelve al inicio y compara la rejilla con lo que ves.
- **Resultado esperado:** dos notas atacadas y una celda silenciosa antes de la segunda; el paso ligado no se cuenta como tercer ataque.
- **Errores y evidencia:** cursor ≠ paso que suena, y una cola audible ≠ nueva nota. Si una tecla quedó en la octava incorrecta, corrige en el motivo de prueba, no borres la pista completa. Entrega rejilla y duración esperada en pasos. [Manual PIANO](https://danzaimusic.com/firmware/steppa/install/).

## P7 · Automatización de knobs: cambios por paso y por sección

- **Objetivo:** distinguir edición por paso, cambio de sonido por patrón y automatización MIDI externa. **Firmware:** STEPPA 1.0.1. **Dificultad:** media.
- **Modo:** plan y tabla A/B offline. Verificar los dos primeros mecanismos físicamente requeriría permiso; captura/validación CC externa no acreditada.
- **Pasos:** planifica cuatro notas iguales de bajo en 1, 5, 9 y 13. En `STEP` ajusta solo el `TONE` de los pasos 5 y 13 con el control mostrado para el paso de bajo; conserva `Wobble rate` como control. En otro patrón de prueba, con `SOUND EDITS → THIS SECTION`, contrasta un solo ajuste de sonido del patrón con su vecino, sin mover valores por paso. Traza en papel dónde debería ocurrir cada cambio.
- **Resultado esperado:** los cambios de paso suceden en notas concretas; el sonido de sección cambia al entrar en ese patrón. Ninguno prueba grabación continua de knobs, CC exportados ni recuperación de automatización en un DAW.
- **Errores y evidencia:** si se alteran ambos patrones, revisa `THIS SECTION/ALL SECTIONS`. Si aparece otra diferencia, vuelve al mismo patrón base y cambia una sola variable. Registra paso, sección, valor mostrado y qué se mantuvo fijo. [Manual de STEP](https://danzaimusic.com/firmware/steppa/install/) y [edición por patrón](https://danzaimusic.com/firmware/steppa/readme/).

## P8 · Exportación MIDI: comparar sin perder la procedencia

- **Objetivo:** separar un SMF musical propio de un MIDI Maker que contiene eventos para inicializar plugins. **Versiones:** STEPPA 1.0.1 como origen de códigos; paquete de plugins/Maker identificado por el autor como 1.0; anotar revisión/hash real cuando esté autorizado. **Dificultad:** avanzada.
- **Modo:** mesa offline con CSV inventado propio. Maker web/local es externo y no equivalente a salida USB del FM‑1. Reproducción del plugin en host Windows y uso científico de derivados **BLOQUEADOS T2**.
- **Pasos:** diseña un compás de SMF propio y una tabla de expectativa con pista, canal, nota y tick. Practica la lectura de canal y un Note On velocidad cero con datos propios. Para una eventual sesión permitida, usar un código autorizado y conservar intacto el `.mid` exportado por el Maker; registrar origen, versión, tempo, huella y pista/canal de cada clase. No quitar o modificar las notas de inicialización ni asumir su equivalencia con notas musicales o CC. Anotar discrepancias de tempo y canal sin arreglarlas por el nombre del archivo.
- **Resultado esperado:** inventario reproducible del ejercicio propio y lista separada de hechos de export frente a aspectos que requieren el host. Ninguna certificación del render, determinismo, licencia ni máscara de corpus.
- **Errores y evidencia:** no identificar un evento como cabecera solo por su baja velocidad; no usar un archivo Maker desconocido sin procedencia ni derechos. Entrega tabla y hash del fixture que sea propio; no publicar originales externos. [Plugins/MIDI Maker del autor](https://danzaimusic.com/firmware/steppa/plugins/) · [Contrato S04](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/144).

## P9 · Mezclar stems sin alterar el origen

- **Objetivo:** preparar una mezcla por pistas alineadas con una referencia MIX separada. **Versiones:** STEPPA 1.0.1 y exportador STEMS 1.0.1 documentado; anotar versión real. **Dificultad:** avanzada.
- **Modo:** mesa/DAW offline con material propio independiente, si está disponible; no simula un export de STEPPA. La vía de archivo `.steppajam` local no necesita conectar el FM‑1, pero sí un JAM auténtico permitido y exportador autorizados: **BLOQUEADO T3**. No usar la vía USB en R2.
- **Pasos:** prepara una sesión a 44,1 kHz con buses DRUMS, BASS (o BASS 1/2), CHORDS, LEAD si procede, FX y MIX de referencia. Diseña dos escuchas: con todos y aislando graves/percusión. Para una prueba futura autorizada, conserva todos los WAV originales, verifica 24-bit estéreo, número de frames, origen común y opciones de cola/mute, importa al mismo inicio sin desplazamientos y compara contra MIX con éste fuera de la suma.
- **Resultado esperado:** un protocolo de alineación y comparación útil. Los solos pueden llevar efectos y no deben declararse suma exacta de MIX. Un JAM sobre canción guardada puede no contener el acompañamiento original; no confundirlo con AUTO.
- **Errores y evidencia:** si aparece sonido doblado, comprueba que MIX no se suma a las pistas. No ocultar desajustes con normalización, trim, padding ni alineación al oído. Registra opciones, geometría, diferencias y derechos; no subir audio privado. [STEMS del autor](https://danzaimusic.com/firmware/steppa/stems/).

## P10 · MiniLab 3: entrada musical y un único reloj

- **Objetivo:** rastrear teclado, pads y transporte sin conectar un instrumento ni activar JAM. **Versiones:** STEPPA 1.0.1; MiniLab 3 sin firmware/preset de hardware acreditado; LINK S07-R1 en simulación. **Dificultad:** avanzada.
- **Modo:** mesa offline o lectura de fixtures en memoria. Cualquier ensayo en Zero W/MiniLab/FM‑1 requiere S08 autorizado; JAM operativo no validado.
- **Pasos:** dibuja MiniLab → LINK → FM‑1 A/B con **un** maestro interno. Escribe cuatro filas esperadas para la simulación: tecla On/Off, On con velocidad cero, pad según canal de entrada declarado → batería canal 10 de salida, y un reloj competidor que se descarta. Añade el test de desenchufe como secuencia de estados: pérdida de identidad → desarmado → verificación → rearme manual sin arranque automático. En una sesión futura, comprobar primero el puerto musical exacto y los eventos observados del preset real; no reutilizar la etiqueta MCU/HUI, DAW, DIN Thru o ALV como prueba de ruta musical.
- **Resultado esperado:** tabla de rutas y estados consistente con el perfil de diagnóstico, sin bucles previstos ni envíos viejos a un dispositivo nuevo. JAM permanece sin TX, incluso con confirmación simulada.
- **Errores y evidencia:** no habilites dos fuentes de Clock, no conectes en paralelo DIN y USB, no supongas CC de fábrica y no uses SysEx ni el botón de envío de mapas. Cita el fixture y marca por separado lo pendiente en hardware. [MiniLab 3 oficial](https://support.arturia.com/hc/en-us/articles/6189475866396-MiniLab-3-General-Questions) · [LINK S07 y verificación](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/166).

**Puerta de integración.** El responsable PRACTICE debe localizar y reconciliar la versión/hash del maestro privado y el índice vigente; comprobar ausencia de IDs duplicados, conservación de GUI y capítulos, navegación offline, audio permitido y legibilidad en tablet. Referenciar dependencias externas sin incluirlas como offline ni empaquetar páginas, plugins, códigos, WAV, MIDI o JAM privados sin permiso. Estas fichas no inician S05, S06, S08 física, S10 ni el cierre S11.
