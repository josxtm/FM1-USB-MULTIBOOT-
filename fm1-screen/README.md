# FM1 SCREEN !!

**Visor, control autorizado y diagnóstico Android para M-VAVE FM-1.**

Android 10+ (API 29) · Kotlin/JVM + Jetpack Compose · GNU GPL v3 · Funcionamiento local sin Internet para el visor.

El sintetizador ejecuta el firmware y genera el audio. SCREEN recibe y representa el LCD de 240 × 240 de las ediciones compatibles; no emula ni programa el FM-1.

[Instalación](docs/INSTALLATION.md) · [Manual de usuario](docs/USER_GUIDE.md) · [Compatibilidad](FIRMWARE-COMPATIBILITY.md) · [Cambios](CHANGELOG.md) · [Errores conocidos](KNOWN_ISSUES.md) · [Compilaciones](docs/builds/README.md)

## Estado y descargas

| Revisión | Estado acreditado | Evidencia |
|---|---|---|
| v1.0 / 031 corregida, 01-12-2026 | APK, JVM/lint y ambos emuladores correctos, español inicial revalidado; física pendiente | [Ficha 031](docs/builds/031.md) · [Artefacto corregido](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46551044662/artifacts/15440153944) |
| v1.0 / 031 de referencia, 29-11-2026 | APK, JVM/lint, móvil y tablet correctos; validación física no acreditada para esta compilación | [Ficha 031](docs/builds/031.md) · [Artefacto de referencia](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46205609544/artifacts/15287651931) |
| v1.0 / 031, revisión de internacionalización posterior | APK generada, CI visual fallido en móvil y tablet; antecedente corregido por #92. No recomendar esta APK | [Ficha 031](docs/builds/031.md) · [Incidencia #90](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/90) |
| 032 Multilingual Edition | En desarrollo; versión configurada sigue siendo 31. No hay APK 032 acreditada | [Objetivo](docs/MULTILINGUAL-032.md) · [Plan](ROADMAP.md) |

Instantánea de auditoría documental: 1 de diciembre de 2026; corrección posterior integrada en [30a0ba0](https://github.com/josxtm/FM1-USB-MULTIBOOT-/commit/30a0ba013d6d83a457184feffed64a9c0d86b8f9), código inicial de referencia [129aa2a](https://github.com/josxtm/FM1-USB-MULTIBOOT-/commit/129aa2a2ee7f60176cedf57517edf5f2949baebd). La descarga de Actions puede caducar; no equivale a una release oficial. Verificar firma y SHA-256 antes de instalar.

## Funcionalidades principales

| Función | Alcance |
|---|---|
| LCD y mirroring | RGB565 240 × 240, Big Screen V1/V2 y fm1-base; depende de emisor y versión. |
| Comunicaciones | USB MIDI y BLE MIDI, selección de puerto y diagnóstico; BLE LCD no universal. |
| Interfaz | FULL CONTROL, SCREEN + CONTROL y BIG SCREEN, modo inmersivo y zoom. |
| FM1 LIVE | Modo estático y telemetría dinámica si el protocolo publica estados. |
| Control remoto | Solo con sesión autorizada y protocolo compatible; SAVE bloqueado. |
| Rendimiento | Perfiles de latencia, cola y diagnóstico de sesión. |
| Multimedia | Capturas PNG y grabación MP4 de vídeo; audio sigue en el instrumento. |
| Personalización | Temas, perfiles JSON, 15 roles de color en la documentación 027+. |
| Compatibilidad | Historial y datos de ANALIZER; cola local de observaciones explícitas y sincronización opcional. |

## Inicio rápido

1. Instala la APK de referencia siguiendo [instalación y firma](docs/INSTALLATION.md).
2. Arranca el FM-1 normalmente y conecta USB-C de datos con Android como host.
3. En **Conexión**, selecciona el puerto. Empieza en **Solo visualización**.
4. Si el firmware y la identidad lo permiten, habilita **Solicitar duplicación** y usa Auto.
5. Cambia de vista mediante los gestos o puntos de navegación. Si no aparece imagen, consulta [diagnóstico](docs/TROUBLESHOOTING.md).

## Documentación

| Usuarios | Desarrollo |
|---|---|
| [Manual](docs/USER_GUIDE.md) | [Arquitectura](ARCHITECTURE.md) |
| [Instalación](docs/INSTALLATION.md) | [Compilación y firma](docs/COMPILACION-APK.md) |
| [Protocolos](PROTOCOLS.md) | [Pruebas](docs/TESTING.md) |
| [Compatibilidad](FIRMWARE-COMPATIBILITY.md) | [Historial de compilaciones](docs/builds/README.md) |
| [Diagnóstico](docs/TROUBLESHOOTING.md) | [Hoja de ruta](ROADMAP.md) |
| [Temas](docs/TEMAS-PERSONALIZADOS.md) y [perfiles](docs/PERFILES-JSON.md) | [AUTO-RESOLVED](docs/AUTO-RESOLVED.md) y [mantenimiento documental](docs/DOCUMENTATION.md) |
| [Seguridad](SECURITY.md) | [Estado de desarrollo](docs/ESTADO-DESARROLLO.md) |

## Responsabilidad y límites

ANALIZER evalúa compatibilidad por firmware/protocolo; SCREEN consume resultados y verifica su propia visualización. Los perfiles no autorizan transmisiones. No hay flasheo, instalación de firmwares, modificación del bootloader ni hardware. La evidencia de emulador no sustituye pruebas físicas. Consultar [seguridad](SECURITY.md) y [plan físico](PHYSICAL-TEST-PLAN.md).

Rama de producto: `feat/fm1-screen-android` · [PR #25](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/25) · [Issues](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues) · [Actions](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/workflows/fm1-screen-android.yml).

## Licencia y créditos

[GNU GPL v3](LICENSE) · [Atribuciones y licencias de componentes](docs/LICENCIAS-Y-ATRIBUCIONES.md). Interfaz basada en RemoteFM1Android; protocolos y fuentes documentados en [PROTOCOLS.md](PROTOCOLS.md).

## Banco de pruebas interno — EMULATOR LAB

Para pruebas de desarrollo, usar el emulador central `emulator-qa`. SCREEN dispone de envío propio de peticiones y devolución LCD pública de laboratorio acreditados desde `josxtm`. Consultar [procedimiento obligatorio y límites](docs/EMULATOR-LAB-ACCESS.md). No es una dependencia de la APK, ni acredita sincronización con el dispositivo físico.

## Arquitectura común FM1 UNIVERSE

Consultar [mapa maestro](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/main/FM1-UNIVERSE.json) y [documentación](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/main/FM1-UNIVERSE.md) de `main` integrado antes de trabajar o representar relaciones. Fijar SHA, preservar IDs y etiquetar como obsoleta cualquier copia que no pueda actualizarse. No sustituir contratos técnicos, permisos, estados, telemetría ni aristas operativas de AUTO-RESOLVED. No reactivar módulos ni ampliar alcance por esta referencia.
