# AgendaPR — Android

Proyecto nuevo e independiente, iniciado por orden del propietario el 04/12/2026. Visor de Agenda FM1 para Android. **No es una evolución de la GUI de VisorPR.**

## Directiva de origen
El visualizador debe utilizar directamente el código original de Agenda/Sites (HTML, CSS, JS, SVG y recursos). No dibujar una réplica ni sustituir sus paquetes por eventos históricos de otro renderer. No declarar paridad a partir de documentación o capturas.

Origen documental verificado: [Agenda / Dashboard](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/d8cae0805e0c56fc4be5efe79b3f8a5d163f73e2/dashboard/DOCUMENTATION.md). La rama fm1-dashboard-status contiene datos, topología y documentación, no el código de la interfaz. Referencia histórica de Site: adc571e719b9038c0d4f2888d1967aa7dd295206 (no recuperada como commit de este repositorio). La versión desplegada exacta actual aún requiere exportación autorizada.

## Requisitos
- GUI, nodos, comportamiento de arrastre, paquetes y animaciones, cables y colores originales.
- Pantalla completa sin elementos innecesarios. Sin Feedback.
- Conservar preferencias, posiciones, controles y fichas de PR del original.
- Mantener la lectura de GitHub y telemetría diferenciadas; no inventar actividad. La actualización por minuto se verificará y, si falta, se incorporará solo tras obtener paridad de base.
- Sin cambios en Agenda original, VisorPR, productores de datos, permisos ni automatizaciones.
- No publicar el código de un Site privado en un repositorio público sin autorización específica.

## Arquitectura inicial propuesta
Contenedor Android WebView con los recursos originales versionados y verificados, sin nuevo motor gráfico. Propuesta de paquete independiente com.josxtm.agendapr, versión inicial 0.1.0-alpha. No depende del APK de VisorPR. Revisar origen de recursos, CORS, almacenamiento local, navegación y política de autenticación antes de cerrar arquitectura. No copiar cookies, credenciales ni secretos del Site. Si el exportado solo funciona en el entorno de Sites, documentar la dependencia y resolverla antes de empaquetar.

## Estado
Original v24 recibido del propietario y verificado a nivel de integridad. Prueba Chromium con fixtures superada; proyecto privado Android preparado con assets idénticos. Compilación y paridad respecto al Site vigente pendientes. No hay APK ni CI de producto. Ver STATUS.md.

## Recepción de fuente privada
Ver [SOURCE-RECOVERY.md](SOURCE-RECOVERY.md). Inventario local no ejecutable, con comprobación SHA-256 y de miembros del ZIP. Las pruebas sintéticas no certifican el origen ni el aspecto del Site.

## Topología maestra FM1 — reconciliación 2026-12-07

[FM1 UNIVERSE — ARCHITECTURE & PROTOCOLS](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/main/FM1-UNIVERSE.md) · [FM1-UNIVERSE.json](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/main/FM1-UNIVERSE.json). La aplicación debe leer el JSON descriptivo integrado de main (contrato de consumo en [Dashboard](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/fm1-dashboard-status/dashboard/data/universe-source.json)); no empaquetar un segundo inventario estático como fuente vigente. Validar revisión/SHA, IDs únicos, endpoints y alcance; conservar GUI original, posiciones, colores y preferencias por ID. Estado/PR y paquetes observados se consultan aparte; un nodo o arista nuevos no generan eventos. Si falla la red, conservar última revisión verificada con aviso y fecha. No modificar el mapa de órdenes ni activar módulos. Esta directiva es documental: no se acredita implementación, paridad, build ni actualización de APK privada.

## Descarga de AgendaPR — candidato 0.1.2-alpha
- CI validado: [47259232491](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47259232491).
- [Artefacto original del CI](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47259232491/artifacts/15804889333).
- [Prerrelease AgendaPR v0.1.2-alpha](https://github.com/josxtm/FM1-USB-MULTIBOOT-/releases/tag/agendapr-v0.1.2-alpha) (publicación iniciada mediante CI; comprobar su existencia antes de usarla).
- APK sin firmar SHA-256: `d168e1a071ecd9bdd966dabfb25f836947e25375367933570815a5b4659aba43`; código versión 3, paquete com.josxtm.agendapr.
- Para instalar se requiere firma permanente del propietario e importar por separado la fuente privada 0.1.2. No publicar la fuente privada ni la clave. Esta distribución no acredita prueba física.
