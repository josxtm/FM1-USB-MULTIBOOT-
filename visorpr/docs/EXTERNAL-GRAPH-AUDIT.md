# Auditoría externa de renderizado · F5.3/F5.4 · 2026-12-03

Alcance: analizar alternativas, no sustituir el visor, ni importar código/licencias/dependencias automáticamente. Referencia propia: fe6acfcac77a85cd3c27153b7b161a064f4b5575. El CI ABBA 47001826998 continúa activo al comienzo de esta revisión. No cancelar su ejecución.

## Fuentes inspeccionadas (GitHub API, árboles completos no truncados)

| Proyecto | Licencia declarada por GitHub | Árbol inspeccionado |
|---|---|---|
| [KotlinFlow](https://github.com/joaonart/KotlinFlow) | MIT | 524c8e336e2b66d2ffa801d4cdebdb0905719c00 |
| [KmpGraphine](https://github.com/KarpiLabs/kmp-graphine) | Apache-2.0 | 491e389472bb80e5f70b1becd6c52923419ff5e2 |

### KotlinFlow

- `kotlinflow/src/main/kotlin/io/github/kotlinflow/components/KotlinFlow.kt`, blob dd33d860ce16aaee7a1f95ad453b23de0a5eae40: líneas 571–625 (numeración humana aproximada): callbacks actualizados mediante rememberUpdatedState, posición de arrastre local, desplazamiento por offset, clamp y emisión de NodeChange.Position en cada movimiento. Inicio/fin/cancelación separados. Capa de Canvas de aristas: mapa de nodos memorizado, bucle de aristas y geometría en draw; transición infinita únicamente si hay aristas animadas.
- `KotlinFlowState.kt`, blob a684aff68ecdc227b21b055bda6945cc5d756afe; `KotlinFlowStore.kt`, blob c929064517f0b6630e03f6159cff0402ceb6f000: localización de estado de viewport y cambios de nodos. No se ha compilado ni medido este repositorio.
- `NodeIntersectionUtils.kt`, blob 04ce75f43c2015db2cc32c48a0a1a010cdd695e6: localizado como referencia geométrica; no se acredita comparación exhaustiva de algoritmos.

### KmpGraphine

- `library/src/commonMain/kotlin/io/karpilabs/graphine/ui/GraphSurface.kt`, blob dacb2aff96aac3b2ec9b6fe6413453db17f764df: Canvas de aristas, nodos composables o modo DOT de un único Canvas, transformación de viewport, gestión de gestos separada.
- `library/src/commonMain/kotlin/io/karpilabs/graphine/GraphState.kt`, blob 680332da737d47c8e00dcd8bd0f1f3dacc1124d3: onNodeDragged rechaza delta y resultado no finitos, mantiene estado de nodos por ID. Existen pruebas de visibilidad, estado y routing en el árbol, no ejecutadas aquí.
- DOT, zoom, panning, simulación física y sustitución del layout son incompatibles con la GUI Alpha aprobada; no adoptar. La existencia de Canvas único no demuestra mayor rendimiento con nodos de texto accesibles.

## Contraste con VisorPR

| Técnica | Situación propia | Decisión |
|---|---|---|
| Estado local por nodo | NodeDragPositions: celda observable por ID, conjunto activo separado | conservar |
| Callbacks vigentes | Fm1GraphCanvas: rememberUpdatedState para onMove y rect | conservar |
| Persistencia | onDragEnd, cancelación descarta posición provisional | conservar; no persistir cada movimiento |
| Geometría aristas | OrderedEdgeDrawPlan: segmentos base, índices incidentes dinámicos, orden intacto | conservar; recalcular solo lo necesario |
| Dibujo aristas | se emiten todas aunque cambien pocas | medir coste de emisión antes de cachear capas |
| Animación | Canvas de marcador separado del Canvas base | conservar; no introducir transiciones infinitas |
| Entrada no finita | clampPosition exige finitud y puede lanzar si llega un delta inválido | añadir defensa en límite de gesto, sin debilitar invariantes |
| Representación | nodos de texto, selección y accesibilidad | conservar; no sustituir por puntos |

## Próximo lote (condicionado a CI)

1. Verificar ABBA, conservar trazas y layouts de los cuatro ensayos; no flexibilizar tolerancia.
2. Prueba independiente de cálculo de desplazamiento: NaN/±Inf, overflow, cero, límites, precisión subpíxel, gestos consecutivos; si inválido, descartar sin persistir ni alterar otro nodo. Aplicar a entrada de arrastre sin cambiar GUI; no afirmar que sea causa observada de un fallo.
3. Evaluar coste de emitir aristas vs recalcular geometría con medidas reproducibles. Cualquier alternativa de capa cacheada debe preservar orden (incluidas intersecciones), color/grosor de selección, animación y captura sin Feedback. No importar renderizador completo.
4. Escala 16 histórica y fixtures de 10/25/50/100 nodos claramente sintéticas; mismos tamaños/trayectorias; pruebas de accesibilidad y restauración. Evitar instrumentación costosa en la ventana medida. No equiparar tiempos del emulador a FPS físicos.
5. Auditoría de licencias completas, toolchain y dependencias antes de incorporar cualquier fuente de terceros. En este lote solo se estudian conceptos, no se copia código.

Estado: auditoría dirigida, no benchmark comparativo entre librerías. Ninguna dependencia nueva, cambio productivo, APK, permiso o modificación de Agenda.
