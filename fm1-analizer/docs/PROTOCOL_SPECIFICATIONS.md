# Especificaciones de protocolos

| ID | Familia | Datos recibidos | Transmisión en ANALIZER |
| --- | --- | --- | --- |
| P01 | Big Screen V1 | Tramos de una fila ante cambios. Coordenadas de 14 bits, RLE y RGB565 de tres grupos MIDI de 7 bits. Cobertura acumulada de 57.600 píxeles. | Atlatl USB 1.2.5 exclusivamente, con consentimiento. |
| P02 | Big Screen V2 | INFO de geometría, rectángulos con RLE/caché de 64 colores, marcador SYNC al final del conjunto de cambios. | Escucha pasiva. |
| P03 | fm1-base | 0x50 anuncio, 0x51 rectángulo comprimido, 0x52 relleno con secuencia, 0x53 telemetría y 0x54 respuesta a operaciones de panel. Se comprueba tamaño, checksum y coordenadas. | Escucha pasiva. Las operaciones de panel quedan fuera de la lista de envío. |
| P04 | RemoteFM1 | Diseño de panel remoto con controles de dispositivo a host y píxeles del host a la unidad. MIDI USB/BLE documentados. Bulk de fabricante figura en el plan y su alcance requiere confirmación por release. | Escucha MIDI genérica. |
| P05 | Felucca Editor | INFO de identidad declarada. Esta rama de mensajes no aporta una trama del LCD. | INFO limitado a candidato Atlatl 1209:0001 con descriptor Felucca y autorización. |

## Atlatl V1.2.5

La etiqueta oficial usa `V` mayúscula y resuelve a `2d4e390bc024640d7c8ca0621fc475363be7dd6e`. La descripción de README sobre una release anterior no sustituye el commit de la etiqueta. El usuario verificó físicamente la pantalla de esa versión con FM1 SCREEN 027. La suite de ANALIZER emplea datos sintéticos. [Etiqueta](https://github.com/LIkst4/skiff-atlatl/releases/tag/V1.2.5) · [Emisor V1](https://github.com/LIkst4/skiff-atlatl/blob/2d4e390bc024640d7c8ca0621fc475363be7dd6e/firmware/src/screen_mirror/screen_mirror.c#L12-L82)

- `F0 7D 46 53 00 F7` mantiene la sesión gráfica. `F0 7D 46 53 01 F7` la activa y pide repintado completo. La constante del emisor es **3.000 ms**. No hay evidencia de un timeout gráfico de seis segundos en esa fuente. [Integración del emisor](https://github.com/LIkst4/skiff-atlatl/blob/2d4e390bc024640d7c8ca0621fc475363be7dd6e/firmware/src/mirror.c#L2-L64)
- `F0 7D 46 53 02 F7` consulta el nombre del sonido. La plena sincronización de knobs, teclas, pulsadores y LEDs sigue pendiente. [Servicio de nombre](https://github.com/LIkst4/skiff-atlatl/blob/2d4e390bc024640d7c8ca0621fc475363be7dd6e/firmware/src/mirror.c#L67-L116)
- `F0 7D 46 4C 01 F7` activa INFO. La cadena se forma con el prefijo `FELUCCA ` y la versión compilada. El UID USB y el texto de INFO se conservan como evidencias distintas. [Editor](https://github.com/LIkst4/skiff-atlatl/blob/2d4e390bc024640d7c8ca0621fc475363be7dd6e/firmware/src/editor.c#L619-L654)

La aplicación deja al menos 900 ms entre envíos y termina la ventana a los 90 s. Si falta cobertura inicial durante cuatro segundos o el diario detecta una discontinuidad, el ensayo puede pedir un repintado único. El siguiente plazo de cuatro segundos distingue recuperación de cobertura pendiente. Cuando ya se completó un framebuffer, la ausencia de bloques por sí sola es compatible con una pantalla estática. El botón Cancelar corta futuras renovaciones y el emisor expira por sí mismo.

Una congelación cerca de cinco segundos puede corresponder a renovación tardía, una cola USB ocupada o espera de un cuadro incompleto. El firmware documenta una cola de 4 KiB, un camino de envío que espera disponibilidad y una cola USB compartida. Android conserva Clock intercalado por separado y registra pérdidas propias. El ensayo virtual verifica esos casos acotados. El motivo del incidente histórico sigue abierto hasta correlacionar las marcas TX, RX y pantalla física. Smooth actúa sobre la presentación y se debe probar de forma separada con el mismo tráfico. [Colas y repintado](https://github.com/LIkst4/skiff-atlatl/blob/2d4e390bc024640d7c8ca0621fc475363be7dd6e/firmware/src/mirror.c#L25-L64)

## Perfiles y formatos offline

El perfil de FM1 SCREEN usa su esquema 1 y declara el decodificador observado. Sale con etiquetas nulas y lista vacía de descriptores. El JSON `fm1-discovery-evidence` registra origen, familia, cobertura y un identificador de política local cuando corresponde. El registro `screen-profiles.json` describe tiempos, compresión y nombres simbólicos de consultas. `allowsTx` se exporta como falso. La decisión de transmitir reside en código nativo, no en el perfil.

Importación offline admite ZIP versionado con SHA-256, diario FMA1, flujo MIDI binario o `.syx`, y JSON `{"schema":1,"events":[{"direction":"RX","nanos":0,"hex":"F8"}]}`. Los flujos sin reloj tienen tiempos de origen desconocidos. El TXT de FM1 SCREEN 027 conserva resúmenes y muestras textuales, que suelen truncar los bytes. Se importa como observación. El inspector estático extrae hash, cabecera, texto, entropía e identidad FWSC cuando se reconoce su campo. La identidad del paquete no autentica su contenido. [FM1 SCREEN 027](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/697cdfd30dcecfbd80a747aaa1ca46409ef80d16/fm1-screen/core/src/main/kotlin/com/josxtm/fm1screen/transport/MirrorSession.kt#L379-L455) · [Campo de identidad FWSC](https://github.com/sbegueria/fm1-dev-wiki/blob/fc9c4e65cb2b52213c1b9bcca82227a4cc20ba39/docs/Firmware-Package-Format.md#the-identity)
