# Responsabilidades e interconexiones de los módulos FM1

**Fecha:** 29 de noviembre de 2026  
**Propósito:** declarar el alcance de los módulos y sus interfaces de coordinación. La asignación de una responsabilidad no certifica que una implementación o prueba física ya exista.

## Arquitectura principal

FM1 Knowledge Radar es un módulo principal compuesto por dos compañeros que trabajan en tándem:

- **FM1 Radar — descubrimiento:** busca información sobre M-VAVE FM-1 en la web, GitHub, YouTube, X, foros y redes/comunidades. Conserva URL, fecha, firmware/versión, autor, tipo de fuente y qué afirma la evidencia.
- **FM1 Knowledge — análisis:** normaliza firmwares y variantes; contrasta la evidencia; documenta origen, capacidades y limitaciones; clasifica el uso musical con una justificación técnica y un nivel de verificación. Si falta una fuente, solicita a FM1 Radar una búsqueda concreta.

No son productos independientes: son las dos funciones compañeras de **FM1 Knowledge Radar**. No se vuelve a investigar lo que ya está documentado sin comprobar primero la biblioteca.

## Mapa de relaciones

[FM1 UNIVERSE — ARCHITECTURE & PROTOCOLS](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/main/FM1-UNIVERSE.md) · [FM1-UNIVERSE.json](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/main/FM1-UNIVERSE.json) es la referencia única y ampliada del ecosistema (PR #137). El diagrama inicial de 29/11 se conserva en el historial Git, no como mapa vigente duplicado. Consultar el JSON de main integrado, fijar SHA y distinguir aristas descriptivas, conceptuales y operativas. Las responsabilidades de esta tabla son el alcance original de CHO/Knowledge; los nuevos proyectos constan en el inventario maestro. Los destinos técnicos siguen en project-registry.json y module-registry.json; ninguna relación descriptiva habilita un canal.

## Responsabilidades del ecosistema

| Módulo/proyecto | Función | Relación principal |
|---|---|---|
| **FM1 Knowledge Radar** | Fuente principal de información de firmwares. | Sus compañeros Radar y Knowledge comparten búsqueda, análisis y retroalimentación. |
| **FM1 Radar** | Localiza y registra evidencia multi-plataforma. | Entrega hallazgos a FM1 Knowledge y atiende sus búsquedas complementarias. |
| **FM1 Knowledge** | Clasifica técnicamente y musicalmente cada firmware, con razones y evidencia. | Publica fichas trazables en la base central. |
| **Base de conocimiento centralizada** | Conserva lotes versionados, evidencias, destinos, índices e informes. | Entrega índices separados para PRACTICE y ANALIZER; no implica integración automática en las APK. |
| **CHOA** | Audita datos, destino, duplicados, conflictos, dependencias y evidencia. | Emite findings trazables para la revisión. |
| **CHOCOR** | Relaciona findings con solicitudes y coordina al proyecto responsable. | Publica tareas/propuestas mediante los registros y PRs. |
| **FM1 PRACTICE !!** | Biblioteca y aprendizaje offline: manuales, tutoriales y ejercicios. | Consumidor prioritario de las fichas de FM1 Knowledge. |
| **FM1 ANALIZER !!** | Protocolos, conectividad, diagnóstico y **responsabilidad de compatibilidad por firmware/protocolo**. | SCREEN consulta el resultado de compatibilidad; las pruebas físicas se registran aparte. |
| **FM1 SCREEN !!** | Visualización de la pantalla del FM-1. | USB sigue siendo requisito; Wi-Fi es investigación opcional. Consume la compatibilidad definida por ANALIZER cuando esté integrada. |
| **FM1 WIFI !!** | Investigación de conectividad Wi-Fi nativa. | Su lote documentado se dirige a ANALIZER; no confirma activación física propia. |
| **FM1 MANAGER TO USB** | Gestión Android de firmwares y transporte USB experimental. | No reemplaza el análisis de compatibilidad de ANALIZER. |
| **FM1 MULTIBOOT OS** | Investigación/prototipos de arranque y multiboot. | Su estado de seguridad física se valida por separado. |
| **FM1 ZERO W** | Variante de control/transporte mediante Raspberry Pi Zero. | Arranque, conectividad e integración física requieren validación propia. |
| **FM1 Emulator / QA** | Verificación de software y flujos emulados. | No sustituye pruebas en Android ni en el FM-1 físico. |

## Proyectos incorporados al inventario descriptivo

LINK, MUSIC ANALIZER, Agenda/Dashboard, AgendaPR y VisorPR tienen identidad y fuentes en el documento maestro. No son nuevos destinos técnicos ni receptores de órdenes por este cambio. Radar y Knowledge siguen como funciones de Knowledge Radar; CHOA y CHOCOR, roles de CHO; Agenda sigue observador.

## Reglas de intercambio

1. Las aportaciones nuevas se publican en lotes compatibles con CONTRACT v2: `module`, `targets`, fuentes, evidencias, verificación y estado de integración.
2. FM1 Radar recoge referencias y hallazgos; FM1 Knowledge conserva la interpretación y clasificación. No se usan instalaciones/votos como medida de adecuación musical.
3. ANALIZER es el dueño de la evaluación de compatibilidad; SCREEN es consumidor. No se mantiene un proyecto/servicio independiente de Compatibilidad SCREEN/ANALIZER.
4. CHOA audita cada lote; CHOCOR coordina las solicitudes y dependencias con los módulos pertinentes.
5. Estado actual de roles declarados: documentados por esta propuesta. La ejecución de CI comprueba estructura/rutas; no certifica por sí sola uso en APK ni pruebas físicas.

## Mantenimiento documental permanente
[FM1 DOCUMENTATION STANDARD v1.0](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/main/FM1-DOCUMENTATION-STANDARD.md) es una directiva transversal, no un nuevo nodo. La base central conserva conocimiento y referencias canónicas; cada módulo conserva su documentación técnica. Radar y Knowledge aportan fuentes y contraste, CHOA audita y CHOCOR coordina hallazgos con dependencias reales. La mejora transversal existente verifica el mantenimiento de forma incremental y no termina por cerrar la implantación inicial. No cambia la topología, autoridad, horarios o pausas. [Procedimiento](DOCUMENTATION-MAINTENANCE.md).


## Almacén privado de entregables (2026-12-08)
La [directiva transversal](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/main/FM1-CENTRAL-ARCHIVE.md), aplicable tras su integración en main, exige a cada productor conservar y verificar ZIP/HTML/APK en el depósito privado. La base central enlaza solo información sanitizada; CHOA audita disponibilidad e integridad con evidencia accesible; CHOCOR coordina bloqueos con el responsable real. No amplía permisos, destinos CHO ni estado operativo; Agenda sigue observador.
