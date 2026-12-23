# FM1 — Registro de hardware: TrimUI Brick Hammer / OZMA

**Identificador:** HW-TRIMUI-BRICK-HAMMER-001 · **Fecha UTC:** 2026-12-23 · **Revisión:** 1.0.
**Estado:** adquisición comunicada por el propietario; instalación de OZMA prevista, no confirmada. Inventario documental; pruebas físicas propias **NOT_EXECUTED**. Baseline de inventario main `4723660deea399a58a010f844fc499abb5aceaad`, FM1 UNIVERSE 1.8.0. Aplica [FM1 DOCUMENTATION STANDARD v1.0](FM1-DOCUMENTATION-STANDARD.md).

## Identidad y función

Consola portátil TrimUI Brick Hammer, variante de la familia Brick; no confundir con Brick Pro ni Smart Pro. Comprobar la referencia de la unidad y su sistema antes de cualquier intervención. Su uso propuesto en MWAVE-FM1 es instrumento adicional, caja de ritmos, sampler, secuenciador y estación de composición portátil con OZMA. No es un FM-1 ni un módulo/agente nuevo.

| Característica | Especificación publicada por TrimUI; no medida |
|---|---|
| Procesador y memoria | Allwinner A133P, 1,8 GHz; PowerVR GE8300; 1 GB LPDDR3 |
| Almacenamiento | eMMC 8 GB; microSD/TF hasta 1 TB según ficha (capacidad real de la tarjeta no confirmada) |
| Pantalla | IPS 3,2 pulgadas, 1024 × 768 |
| Audio | Salida de auriculares estéreo de 3,5 mm; altavoces y micrófono integrado |
| USB | USB-C superior Host; inferior alimentación/OTG. No asumir funciones musicales sin el software correspondiente. |
| Radio y batería | Wi-Fi 802.11 b/g/n, Bluetooth declarado hasta 4.2, batería nominal de 3000 mAh |
| Sistema | Linux / interfaz TrimUI de fábrica según fabricante; OS de la unidad pendiente de lectura. |

Fuente: [TrimUI, ficha oficial Brick Hammer](https://trimui.net/products/trimui-hammer), consultada 2026-12-23. [Registro oficial de firmwares Brick](https://github.com/trimui/firmware_brick/releases), solo para identificar el modelo y preservar opciones de recuperación; no autorización de actualización o flasheo. La ficha comercial contiene datos inconsistentes sobre construcción/peso; no se fijan esos valores.

## OZMA — versión y capacidades

OZMA (ORUMET/Manticores) es una aplicación groovebox para sistemas Linux compatibles: **no es necesario sustituir el firmware de la consola para probarla**. La versión publicada consultada es [0.9.8, 20/12/2026, tag v0.9.8](https://github.com/Manticorees/OZMA/releases/tag/v0.9.8), revisión corta del release `5975b5e`. Open beta, no release certificado por FM1.

- Ocho pistas de secuenciación; clips STEP/LOOP, organización de canción y ejecución en vivo; condiciones de disparo, probabilidad, microtiming y automatización.
- Síntesis integrada y edición de muestras WAV: cortes, remuestreo creativo, bucles y transformación de sonidos; impresión de fragmentos a audio para seguir componiendo.
- Mezcla con efectos, escenas y herramientas de actuación. Lecciones incluidas por el autor.
- Porta MIDI/USB: el autor describe uso del puerto superior para controladores compatibles y del inferior para audio/MIDI ante un ordenador o tablet. Versión, OS, alimentación, dispositivo concreto, simultaneidad y estabilidad siguen sin probarse en Brick Hammer del laboratorio. El benchmark del autor en Brick/Knulli no acredita automáticamente Hammer.
- No se acredita exportación de MIDI, stems individuales, conexión BLE-MIDI, Sample Rate físico, latencia ni equivalencia con STEPPA. WAV propios transferidos son candidatos a una prueba de interoperabilidad.

Fuentes primarias: [repositorio y documentación OZMA](https://github.com/Manticorees/OZMA), [distribución oficial ORUMET](https://orumet.itch.io/ozma), [manual del autor](https://orumet.com/). Fecha de consulta 2026-12-23. Capacidades declaradas, no verificadas en la unidad.

## Preparación propuesta (no ejecutada)

Conservar el sistema original y una copia de la microSD y de proyectos. Identificar qué OS tiene instalado el equipo antes de elegir paquete; el autor recomienda la distribución estándar para spruce y también ofrece una variante experimental compatible con stock, CrossMix, NextUI/MinUI, y paquetes separados para Knulli, muOS y sistemas Ports. Primera opción prudente: probar la versión estándar en la microSD existente respaldada o en una tarjeta de prueba compatible, sin alterar eMMC ni firmware. Si el OS de fábrica funciona, no se necesita cambiarlo solo por OZMA.

El autor publica para `OZMA-0.9.8.zip` la huella SHA-256 `8a7fa597c3d0a4ff51a5d1bfec3e272d0d22a70ca992f7f2b4e6ea74000da811`. **Hash publicado, no hash recalculado:** no se descargó, instaló ni ejecutó el binario. Para otras plataformas usar su paquete y huella propios; no mezclar versiones. En 0.9.8 el autor corrigió problemas de arranque y actualización, recomienda una instalación desde SD en esta revisión; seguir su documentación y mantener respaldo. No activar autoinicio, Wi-Fi update o cambios de OS sin decisión específica.

Licencias: aplicación OZMA cerrada y gratuita para uso según el autor; no se permite redistribuir, modificar ni realizar ingeniería inversa. Los drivers USB tienen GPL-2.0 y fuente separada; no extiende esa licencia a toda la aplicación. Los sonidos del KIT pueden utilizarse en composiciones propias según sus términos, pero no redistribuirse en una biblioteca de samples. Consultar los términos del paquete antes de reutilizar material. No incorporar binarios ni assets de terceros al repositorio.

## Integración propuesta en el laboratorio

| Ruta | Uso | Estado |
|---|---|---|
| Brick Hammer 3,5 mm → L/R de un par analógico libre de Zoom L6 (p. ej. CH5/CH6) mediante cable estéreo a dos mono apropiado | Caja de ritmos, loops, texturas; grabación y mezcla | Propuesta; niveles bajos al conectar, retorno USB del canal desactivado; no probar conexiones USB directas simultáneas. |
| MiniLab 3 → un host USB compatible, incluido el puerto superior Brick si la enumeración se verifica | Teclas, notas y control de OZMA | Pendiente; no asumir todos los CC, alimentación ni hubs. |
| Brick inferior → MSI o tablet compatible como dispositivo USB audio/MIDI, según OS/OZMA | Captura / secuenciación | Pendiente; verificar roles Host/Device de ambos extremos; L6 no es host USB genérico. |
| OZMA MIDI OUT/Clock hacia FM-1 y TD-3-MO mediante ruta ya autorizada SEQTIK/LINK o conexión que se valide | Reloj, patrones externos | Pendiente; un solo reloj maestro, canales separados, sin bucles, STOP y liberación de notas. |
| Samples WAV propios ⇄ soporte privado → MUSIC ANALIZER / PRACTICE / ARTIST LAB | Corpus autorizado, comparación de ataques, guías | Pendiente; no publicar originales protegidos, no asumir formato nativo de canción compatible con otros módulos. |
| CONNECTION LAB / SYNOPTIK | Incorporar conexiones y referencia visual del panel/pantalla cuando se obtengan fuentes autorizadas | Investigación descriptiva; no se crea emulador ni se autoriza integración. |

Equipos ya registrados: [Zoom L6](FM1-HARDWARE-ZOOM-L6.md), dos M-VAVE FM-1, TD-3-MO, MiniLab 3, dos tablets USB-C y MSI. El nuevo equipo se añade, no sustituye ninguno.

## Hitos de aceptación y pendientes

1. Confirmar recepción, identificador y OS; copia de SD y recuperación.
2. Verificar paquete exacto y huella; abrir aplicación en una tarjeta respaldada, sin flashear.
3. Crear patrón propio de 16 pasos; reproducir, guardar, cerrar, reabrir; comprobar WAV exportado o grabado según las funciones disponibles.
4. Escucha analógica de bajo nivel en Zoom L6 y grabación de una pista independiente.
5. MIDI RX/TX y cierre de notas con un solo dispositivo, reloj 24 PPQN si procede, desconexión y reconexión; después ensayos con otros instrumentos separados.
6. USB audio/MIDI con MSI y tablet por separado; después concurrencia y estabilidad, latencia y reinicio; no certificar por documentación.
7. Actualizar estado e incorporar guía visual STD-GESTOS-001 solo con funcionamiento observado y evidencia autorizada. No asumir emulador existente para OZMA.

Todas las pruebas propias permanecen NOT_EXECUTED. No modificaciones en el hardware, firmware, permisos, programación, ramas de producto, maestro PRACTICE ni destinos CHO. Alta exclusivamente documental.
