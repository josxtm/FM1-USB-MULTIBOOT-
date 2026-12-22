# SYNOPTIK !!
![SYNOPTIK](assets/icon.svg)

**Universal Optical Display — Una cámara. Tus instrumentos. Todas tus pantallas.**

Proyecto Android del ecosistema MWAVE-FM1, independiente de FM1 SCREEN !!. Captura óptica física de pantallas de instrumentos, detección y rectificación, selección y escritorio libre multipantalla. Prioridad: FM-1. Extensible a Arturia MiniLab 3 y perfiles genéricos.

Estado en desarrollo: app Android manual-first con fuente local y demo, diagnóstico y captura UVC manual experimental, CI y APK de depuración. Compatibilidad física pendiente. Pruebas previas comunicadas: 13/13 fotogramas muestreados de un vídeo FM-1 localizados con plantilla de otra grabación; no son una prueba continua ni evidencia publicada en este repositorio. Reproducir con material autorizado antes de certificar.

Hardware objetivo: Android tablet 13,4", UGREEN FineCam Lite 4K/30 anunciada, USB host, brazo K&F MS-57, luces USB. Una unidad FM-1 disponible inicialmente; segunda pendiente de entrega (15–29 diciembre). Montaje posterior elevado mirando a las superficies inclinadas; encuadrar las pantallas, no necesariamente instrumentos completos. MiniLab 3 para pruebas multiformato. No depender de móvil ni Internet. Raspberry Pi como alternativa, no requisito del MVP.

Fecha límite de puesta en servicio: 30/12/2026; uso previsto 31/12/2026. APK candidata objetivo 24/12. Fechas objetivo, no garantías.

- [Guion](ROADMAP.md)
- [Arquitectura e interfaces](docs/ARCHITECTURE.md)
- [Android · compilación, uso y evaluación UVC](docs/ANDROID-DEVELOPMENT.md)
- [Coordinación](AGENTS.md)
- [Pruebas y aceptación](docs/ACCEPTANCE.md)
- [Perfiles](profiles/devices.json)

No modifica firmware, bootloader ni hardware de los instrumentos, no transmite MIDI, no genera audio. No altera GUI/traducciones ni ramas de FM1 SCREEN 032/FELUCCA LIVE. Mantener captura física diferenciada de reconstrucción digital/virtual. No publicar vídeos privados, datos personales, APK ni material de terceros sin autorización. Entregables privados según FM1-CENTRAL-ARCHIVE.md. Nombre de trabajo elegido para el proyecto, no marca registrada verificada.

## Coordinación
[SYNOPTIK SYNC #207](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/207): ACK, dependencias, evidencias y bloqueos.

## RC-CLOSE-01 · integración de desarrollo

La variante debug conecta el motor de #214 a USB mediante OpenCV 4.12.0. Manual y release conservan el banco sin esa dependencia. El escritorio y el ajuste fino son comunes.

1. Abre USB, elige la cámara y encuadra una carcasa con textura fija visible alrededor del LCD. Evita incluir otras pantallas al calibrar.
2. Ajusta las cuatro esquinas del LCD y la proporción. Usa Fino para desplazar un píxel por pulsación y los giros hasta que la previsualización se lea derecha. Desactiva los espejos antes de calibrar. Guardar recortes conserva los ajustes manuales por separado.
3. Pulsa Calibrar en el panel elegido. Se guarda una referencia de carcasa por modelo de cámara en el almacenamiento privado, sin guardar fotos ni asignaciones. Escanear referencia recupera la última. La homografía del motor conserva las esquinas físicas al girar la cámara.
4. Confirma A, B o la pareja según los centros porcentuales en la imagen. Se rechazan coincidencias múltiples, desplazadas o caducadas. Ante duda, vuelve a escanear. Volver a manual recupera los recortes fijos. El bloqueo impide editar hasta confirmar la salida.
5. En Escritorio libre arrastra el cuerpo para mover y la esquina ↘ para redimensionar. Las posiciones y el orden se guardan por fuente al soltar.

La detección conjunta cubre dos unidades de la misma referencia. No identifica números de serie. Una cámara del mismo VID/PID puede requerir recalibración. El modo manual no certifica identidad ni detecta duplicados del transporte.

Pruebas de desarrollo sobre #269 en Linux con Kotlin 2.0.20 y OpenCV de escritorio 4.9.0. Pasaron 13 pruebas JUnit y engine/test.sh con el contrato local. En 5.000 fotogramas sintéticos de dos paneles hubo 201 escaneos y un error máximo de 0,148 px. Se verificaron esquinas físicas a 0°, 37°, 90°, 135°, 180°, 227°, 270° y 315°. La comprobación ELF de los siete binarios ARM64 de ambos AAR dio alineación de 16 KiB. La instrumentación de CI comprueba también el ZIP instalado. El emulador x86_64 no acredita aceptación física con UVC, dos instrumentos ni ejecución ARM64 con páginas de 16 KiB. Evidencia por revisión en [SYNC #207](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/207).

## RC-CLOSE-02 · candidata de software

Esta revisión sustituye la restricción anterior de óptica exclusiva de debug. Release y QA comparten con debug el mismo adaptador, motor y OpenCV. Manual sigue aislada. Para verificar sin generar RC1 se usa `-PsynoptikQa :app:connectedQaAndroidTest`. El paquete QA tiene sufijo propio y firma de prueba.

Studio bloqueado oculta las barras y desactiva los gestos del escritorio. Salir o Atrás requieren confirmación. REPLAY conserva su etiqueta. Cada imagen USB caduca a los 450 ms de su recepción. La pérdida de carcasa exige reconfirmar la pantalla afectada. Si se solapan los recuadros de ambas pantallas, se retiran ambas hasta escanear y asignar de nuevo. Los instrumentos visualmente idénticos intercambiados fuera de observación no se pueden identificar por número de serie.

Consultar [preparación de firma y custodia](docs/RC-CLOSE-02.md).
