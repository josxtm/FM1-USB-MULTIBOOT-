# Auditoría documental YouTube FM1 Radar — 2026-12-04
Estado: APTO como material de investigación; REVIEW_REQUIRED para incorporación a índices y productos. Revisión auditada e0a7e7bff1f9167edcd619afe8438c13582d74b4, PR #125 abierta y mergeable en la consulta. Sin autorización de fusión ni cambios de firmware, hardware, bootloader, nodos o permisos.

## Alcance y fuentes
- [Inventario](YOUTUBE-INVENTORY.md), [lote 001](YOUTUBE-TECHNICAL-EXTRACTION-2026-12-04.md), [lote 002](YOUTUBE-TECHNICAL-EXTRACTION-002-2026-12-04.md), [lote 003](YOUTUBE-TECHNICAL-EXTRACTION-003-2026-12-04.md).
- [Contrato v2](../CONTRACT.md), [README central](../README.md), [lote SHRUB 1.63](../batches/2026-12-04-shrub-midi-host-v1.0.0.json).
- Lectura del listado de 20 notas privadas de Lecture Notes; revisión directa de muestra de cinco documentos (SHRUB 1.40, SLOOP, Flash, Expander y Screen Mirror); demás síntesis y tiempos contrastados con resultados disponibles de las ejecuciones anteriores, no con audio original. Una consulta masiva de lectura alcanzó el límite de llamadas; no se certifica inspección completa de todos los bloques, glosarios y mapas mentales. ProClipper job 1168: 6 transcripciones previamente recuperadas, 1 sin subtítulos. No publicar enlaces privados ni transcripciones íntegras.
- Contraste externo puntual por metadatos de búsqueda: [aviso M-VAVE](https://forum.m-vave.com/topic/89), [M-Flasher](https://github.com/jvitkauskas/m-flasher/blob/main/docs/usage.md), [BEETLE](https://github.com/SikkenWorks/BEETLE), [DanZai BANG BANG](https://danzaimusic.com/firmware/bangbang/), [manual espejo](https://danzaimusic.com/firmware/bangbang/readme/screen-mirror/). El texto completo del aviso y del manual DanZai no fue recuperable; la guía SHRUB no fue accesible en la comprobación web. No declarar lectura íntegra actual de estas fuentes.

## Reconciliación reproducible
| Métrica | Resultado |
|---|---:|
| IDs canónicos únicos | 102 |
| Filas de extracción en 3 lotes, IDs únicos | 29 |
| Filas pertenecientes al inventario | 28 |
| EXTRACTED (investigación, no confirmación física) | 21 |
| PARTIAL | 5 |
| BLOCKED sin subtítulos, dentro del inventario | 2 |
| PENDING_QUOTA | 74 |
| Referencia externa bloqueada WcG9iUkLq30 | 1 |

PASS: intersección exacta inventario/registro, cola de 74 idéntica a diferencia de conjuntos, sin IDs duplicados. 28/102 = 27,45 % con resultado, incluidos bloqueados; 26/102 = 25,49 % con material aprovechable total o parcial. No confundir 20 notas privadas con 26 documentos de Lecture Notes: los otros seis son transcripciones recuperadas por otro proveedor. Total de 29 intentos distintos con resultado final incluyendo referencia externa; rechazos por cuota no son intentos de extracción completados. Los cuatro archivos examinados no contienen caracteres del bloque Unicode árabe U+0600–U+06FF. Los 20 apuntes declaran idioma es, pero la muestra confirma texto inglés en encabezados y resúmenes (SHRUB, SLOOP, Expander); no certificar traducción integral. El origen de tres pistas de subtítulos es ar, no implica que el audio original sea árabe.

## Hallazgos y correcciones normativas
| ID | Prioridad | Hallazgo / corrección | Estado |
|---|---|---|---|
| A01 | P0 | SHRUB 1.40: evitar afirmar que usa el motor original de Serum o que Steve Duda desarrolla SHRUB. La fuente describe semejanzas e interfaz; identidad, licencia y autoría del motor no acreditadas. Mantener SHRUB 1.40 separado de 1.63. | CORRECTED_IN_AUDIT; PRIMARY_PENDING |
| A02 | P0 | Flash: no afirmar que los chips solo difieren en ID. Las referencias identifican Puya P25Q80 0x856014 y UCUN UC25HQ80 0xB36014; ambos de 1 MiB según BEETLE, pero la compatibilidad depende de detección y soporte por versión. No usar marca exterior como diagnóstico. No recomendar escritura o modificación del bootloader. | CORRECTED_IN_AUDIT; PHYSICAL_SKIPPED |
| A03 | P1 | BANG BANG 1.2: los metadatos del autor corroboran documentalmente espejo en navegador Chrome/Edge y coexistencia anunciada con 10 salidas USB de audio; 1.1 anuncia audio multipista. No prueban el protocolo, latencia, Android, enumeración de canales ni integración propia. | PRIMARY_SNIPPET; VALIDATION_PENDING |
| A04 | P1 | Pistas ar: SHRUB VjIVFETFA9U, GR!MM BzO8rfUSpEE y DARK-1 _r1-omdfxDQ. Síntesis española registrada. Los detalles de botones, números, términos y parámetros requieren revisión con subtítulos en inglés/español, manual o código. | TRANSLATION_REVIEW |
| A05 | P1 | SLOOP 77 sonidos, GR!MM 64 pasos, SHRUB ocho pistas/128 compases: atribuir al vídeo y versión, no tratar como especificación validada. En GR!MM la imposibilidad del autor de cambiar patrón no demuestra un defecto universal. | VERSION_PENDING |
| A06 | P1 | Las cinco demostraciones parciales solo acreditan información limitada o título; no generar procedimientos por inferencia. | RETAIN_PARTIAL |
| A07 | P1 | No están cubiertos todos los manuales, revisiones ni duplicados semánticos entre los batches; estos Markdown de Radar no constituyen aportaciones CONTRACT v2 y no alimentan build.py por sí mismos. SHRUB 1.63 tiene lote existente y debe reutilizarse. | KNOWLEDGE_REVIEW |
| A08 | P2 | Falta índice navegable desde Radar README. Conservar históricos y enlazar los tres lotes y esta auditoría. | REMEDIATION |
| A09 | P2 | Los tiempos existentes son puntos de secciones o intervalos, no prueba de visionado ni de transcripción palabra por palabra; usar enlaces profundos en futuras fichas. | IMPROVEMENT |

## Directiva de calidad lingüística y promoción
1. DIRECTIVA OBLIGATORIA DEL USUARIO (aclaración 2026-12-04): el idioma original del vídeo, audio, subtítulos, manual o fuente es completamente indiferente. No filtrar, excluir ni perder fuentes por idioma. Toda documentación elaborada y conservada para consulta del usuario o consumo por los módulos debe estar traducida al castellano: títulos descriptivos, apuntes, transcripciones elaboradas, encabezados, resúmenes, procedimientos, glosarios, fichas, explicaciones e informes. El inglés es únicamente un recurso excepcional y provisional cuando sea materialmente imposible traducir un fragmento, que quedará pendiente de normalización al castellano. Conservar identificadores de código, nombres propios y etiquetas exactas de controles cuando se necesiten para reproducibilidad, con su significado en castellano.
2. Usar cualquier pista de subtítulos disponible, incluida árabe, rusa, china u otras, y traducir la información al castellano. Preferir la pista más fiel a la fuente, no restringir la selección por idioma. Registrar idioma de origen, herramienta, incertidumbres y referencias temporales. Si falta acceso o no se consigue una traducción fiable, registrar el bloqueo en castellano, conservar el enlace y no inventar contenido. No publicar transcripciones íntegras ajenas. Comprobar el texto final, no solo el campo language.
3. Identificar firmware, versión, autor/canal, ID, URL pública, fecha de consulta, rango temporal, afirmación, nivel de evidencia y limitación. No inventar pasos ausentes de los subtítulos. Si falta información, marcar pending/blocked.
4. Radar localiza y extrae; Knowledge contrasta fuentes primarias y lotes existentes. Para incorporación, respetar CONTRACT v2 con targets del registro autorizado, verification_status, evidence e integration_status por destino. No marcar integrated sin PR/commit del consumidor. No confundir documentación primaria con prueba física. Sin transcripciones íntegras de terceros.
5. Conservar los tres lotes como históricos; esta auditoría prevalece sobre interpretaciones ambiguas. No editar las notas originales del proveedor: no existe acción de edición disponible y la cuota de generación está agotada. No comprar créditos ni regenerar notas.
6. Cola de reanudación exacta en lote 003. Priorizar procedimientos técnicos sobre demostraciones y revisar las fuentes sin subtítulos mediante fuentes primarias/visión cuando exista capacidad; mantener registro de costes y resultados.

## CI / pruebas
- PASS: recuento, unicidad, conciliación y ausencia de caracteres árabes en cuatro Markdown revisados; 20 notas persistidas.
- PASS del commit auditado: FM1 Shared Catalogue [run 47248068449](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47248068449) y FM1 Knowledge Synchronizer [run 47248068656](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47248068656), ambos SUCCESS. No certifican exactitud técnica de los Markdown ni el nuevo commit de auditoría.
- FAIL parcial: normalización lingüística de notas privadas.
- SKIPPED: validación física, revisión audiovisual, traducción literal, contraste exhaustivo de fuentes y batches, integración de productos. No se asigna porcentaje de fidelidad técnica sin patrón de referencia.

## Aplicación de la directiva lingüística
- Se han identificado dos títulos en ruso en el inventario; se sustituyen por títulos españoles marcados como traducciones, conservando los IDs y enlaces originales y el historial de Git.
- La revisión de escrituras no latinas abarca el inventario, tres lotes, esta auditoría y README del Radar. Es un control estructural, no un detector exhaustivo de idioma.
- Los documentos privados de Lecture Notes no se pueden editar con la integración disponible; la existencia de una síntesis española en GitHub no equivale a traducir cada bloque de los originales. Las secciones en inglés son una limitación provisional y quedan pendientes de normalización al castellano; no constituyen una entrega lingüísticamente completa. No regenerar a costa de créditos sin disponibilidad ni autorización.

## Aclaración de alcance lingüístico
La traducción se aplica al resultado documental, no a las fuentes. No descartar vídeos por estar en otros idiomas. La documentación ya extraída en GitHub está sintetizada en castellano; faltan traducciones completas de bloques de los apuntes privados y normalizar títulos descriptivos en inglés cuando proceda. No certificar la traducción integral de todos los documentos sin revisar su contenido.
