# Directorio permanente de fuentes — FM1 Knowledge Radar
Fecha de alta documental: 2026-12-09. Responsable: FM1 Radar (localización) y FM1 Knowledge (contraste). Este directorio es el punto de entrada para revisar fuentes recurrentes; no sustituye al [inventario de vídeos](YOUTUBE-INVENTORY.md), los lotes CONTRACT v2, ni al catálogo auxiliar. No constituye un nuevo módulo, workflow o automatización.

## Política de seguimiento
- P1: consultar novedades y cambios relevantes en cada ciclo ordinario autorizado, sujeto a cuota, disponibilidad y restricciones específicas. P2: rotación de fuentes secundarias, procurando cubrirlas al menos una vez por día UTC cuando la capacidad lo permita. P0 se reserva para incidencias o novedades críticas verificables y se trata según las prioridades vigentes; no implica cambiar horarios. La cadencia P2 es un objetivo operativo, no garantía de ejecución. La periodicidad del catálogo compartido sigue limitada a una consulta por día UTC.
- Recuperar este directorio y el inventario más reciente (incluidas PR documentales pertinentes) antes de buscar. Revisar vídeos, Shorts, releases, notas de cambio, manuales o publicaciones recientes según el tipo de fuente; usar último checkpoint real con solapamiento si procede. No repetir extracciones completas ni consultas agotadas.
- Registrar en los informes/inventarios existentes la fecha UTC de consulta real, ID/URL, intervalo, resultado (novedad, sin cambios, parcial o bloqueado), último checkpoint válido, errores y siguiente pendiente. Nunca actualizar un checkpoint por una consulta no efectuada. No se inventan timestamps de revisión.
- Alta de nuevas fuentes proporcionadas por Jose: resolver URL/identidad canónica, deduplicar por canal ID o URL normalizada/repositorio, asignar ID estable, prioridad, alcance y evidencia de procedencia, añadir mediante PR documental y verificar lectura. Fuentes sin identidad resuelta se mantienen como candidatas, no se confunden con fuentes verificadas. No se requieren autorizaciones individuales adicionales para registrar hallazgos públicos pertinentes.
- Incorporar nuevos vídeos al inventario existente en la misma operación conforme a su directiva; el directorio solo conserva fuentes, no duplica las fichas de vídeo. Las referencias nuevas de YT-006 a YT-010 se deben reconciliar antes de ampliar el inventario. Knowledge contrasta según CONTRACT v2, en castellano independientemente del idioma original. No confundir título, marketing o demostración con compatibilidad probada.
- Prioridades orientativas por utilidad del ecosistema, no órdenes de desarrollo. Usar ciclos y permisos existentes; no activar nodos pausados, modificar hardware/bootloader, instalar firmware, comprar créditos ni contactar autores. Si no hay novedades, no-op justificado. No se promete monitorización en tiempo real.

## Canales y autores audiovisuales (10)
Las cinco primeras filas agrupan los 120 IDs del inventario integrado, no la totalidad de publicaciones de cada canal. Las filas siguientes son candidatos de interés documentados; el alta de un canal como fuente no acredita su contenido. Última revisión de identidad/procedencia: 2026-12-09; no equivale a última consulta completa.

| ID de fuente | Autor/canal | Prioridad | Referencias integradas | Alcance | Procedencia / estado |
|---|---|---|---|---|---|
| YT-001 | [DanZai](https://www.youtube.com/@DanZaiOfficial) | P1 | 49 IDs | Firmwares, novedades, STEPPA, BANG BANG, INTREPID | Inventario integrado |
| YT-002 | [DECIMA1](https://www.youtube.com/@DECIMA1) | P1 | 40 IDs | Firmware, herramientas, audio, MIDI, hardware | Inventario integrado |
| YT-003 | [Bronsky_Basevi](https://www.youtube.com/channel/UC9n3yeBB9VoczIqDctYXiSg) | P1 | 18 IDs | MIDI, MiniLab 3, SLOOP, editores y audio USB | Inventario integrado, PR #199 e issue #198 |
| YT-004 | [NatLife Sounds](https://www.youtube.com/@NatLifeSounds) | P1 | 12 IDs | Diseño sonoro y demostraciones de firmwares | Inventario integrado |
| YT-005 | [Tom Buck](https://www.youtube.com/@tombuck) | P2 | 1 ID | Producción musical y SLOOP | Inventario integrado |
| YT-006 | [Oficina de Sonido](https://www.youtube.com/channel/UC_rpLyaBG52zZWd12YUwt0A) | P1 | Sin recuento | Expander, control externo, MIDI y almacenamiento | Canal localizado; vídeo eQU5jiRFW8U; revisar inventario |
| YT-007 | [The Cranky Man's Show](https://www.youtube.com/channel/UC3ljczbW3Z2B5UPnXrIzmlg) | P1 | Sin recuento | NACHTFAHRT y NACHTBAR, tutoriales | Canal localizado; vídeo 0LK8W3VaQSk; revisar inventario |
| YT-008 | [substatica drones](https://www.youtube.com/channel/UCaghfZUTp3kJZFGzblQ8WJA) | P1 | Sin recuento | NACHTFAHRT, secuencias generativas | Canal localizado; vídeo kRXWCmbNxOs; revisar inventario |
| YT-009 | [M-VAVE (oficial)](https://www.youtube.com/channel/UCMxtrs-evLwdA6KCH62vrTA) | P1 | Sin recuento | Firmware oficial, Workbench, avisos y MIDI | Canal localizado; PR #128 abierta; no contar como fusionada |
| YT-010 | [Noisebud](https://www.youtube.com/watch?v=sbYixzIoxnE) | P2 | Sin recuento | Wild y funciones musicales | Vídeo ancla en PR #128; resolver ID del canal antes de seguimiento por canal |

## Webs, repositorios y comunidades (7)
Fuentes ya citadas por la documentación del ecosistema, recuperadas para unificar su seguimiento. No se ha comprobado nuevamente su disponibilidad externa en esta alta. Las restricciones del catálogo prevalecen sobre la prioridad del directorio.

| ID de fuente | Fuente | Prioridad | Alcance / restricción | Procedencia |
|---|---|---|---|---|
| WEB-001 | [The Firmware Hub](https://thefirmwarehub.com/) | P1 | Catálogo auxiliar; reutilizar instantánea, una consulta diaria UTC como máximo | catalogue/README.md |
| WEB-002 | [DanZai Music](https://danzaimusic.com/) | P1 | Noticias, firmwares, manuales y releases; mismo autor que YT-001, evidencias complementarias | YOUTUBE-INVENTORY.md |
| WEB-003 | [Foro oficial M-VAVE](https://forum.m-vave.com/) | P1 | Avisos de hardware, firmware y compatibilidad; contrastar acceso y fecha | YOUTUBE-DOCUMENTATION-AUDIT-2026-12-04.md |
| GIT-001 | [2bbb — colección de firmware](https://github.com/2bbb/fm1-firmware-collection) | P1 | Fuente complementaria del catálogo; reutilizar captura, no descargar firmware | catalogue/README.md |
| GIT-002 | [M-Flasher](https://github.com/jvitkauskas/m-flasher) | P1 | Releases, documentación y compatibilidad; solo documentación, sin escritura física | YOUTUBE-DOCUMENTATION-AUDIT-2026-12-04.md |
| GIT-003 | [BEETLE](https://github.com/SikkenWorks/BEETLE) | P1 | Compatibilidad de chips y firmware, documentación y código | YOUTUBE-DOCUMENTATION-AUDIT-2026-12-04.md |
| COM-001 | [Reddit r/MVaveFM1](https://www.reddit.com/r/MVaveFM1/) | P2 | Novedades comunitarias, experiencias y pistas; verificar fuentes primarias | YOUTUBE-INVENTORY.md |

## Continuidad
- 17 entradas iniciales (10 audiovisuales y 7 webs/repositorios/comunidad); nueve identidades de canal mediante URL conocida o ID, una pendiente de resolver. El directorio admite nuevas webs, repositorios, foros, comunidades y canales sin crear otro catálogo.
- Para evitar solapamientos, agrupar consultas por propietario cuando sea útil (DanZai web/YouTube, M-VAVE foro/YouTube), y mantener distintas evidencias y revisiones.
- [Inventario audiovisual](YOUTUBE-INVENTORY.md) · [Operación](OPERATION.md) · [Auditoría documental](YOUTUBE-DOCUMENTATION-AUDIT-2026-12-04.md) · [Catálogo auxiliar](../catalogue/README.md).
- No se acredita un ciclo posterior al alta, un ACK del receptor ni disponibilidad externa actual de todas las fuentes. CI/revisión por PR antes de integración oficial.
