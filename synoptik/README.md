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
