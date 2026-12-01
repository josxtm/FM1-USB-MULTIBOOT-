# Clasificación funcional y musical

La clasificación aporta utilidad para buscar y aprender firmwares; no constituye una medida de popularidad, una certificación de compatibilidad ni un ranking universal.

## Método

| Dimensión | Criterio |
|---|---|
| Identidad | Firmware exacto y variante; fuente y versión fijadas. |
| Familia funcional | Sintetizador, groovebox, secuenciador, sampler, percusión, generativo, acordes, herramienta o juego, según funciones documentadas. Permitir varias etiquetas cuando proceda. |
| Capacidades | Motores sonoros, pistas, secuenciación, modulación, efectos, muestras y controles únicamente cuando exista evidencia. |
| Afinidad musical | Relacionar funciones concretas con necesidades del género; indicar justificación y limitaciones. |
| Verificación | Distinguir género declarado por autor, propuesta razonada y uso comprobado. No elevar hipótesis a prueba. |

Ejemplos de criterios pedagógicos (no nuevas clasificaciones acreditadas de firmwares):
- Acid: resonancia, control del filtro, acentos/deslizamientos si constan; distinguir imitación tímbrica de emulación 303 exacta.
- Minimal / Techno: secuencias repetibles, edición de pasos, modulación y variación rítmica.
- Melodic Techno / Progressive: control armónico, envolventes, modulación y progresión de frases.
- Ambient / generativo: evolución de texturas, continuidad armónica y variación controlada.
- Breakbeat: edición temporal, subdivisiones, microtiming o manipulación de muestras según funciones reales.

No asignar un género por el nombre del repositorio, instalaciones, estrellas o votos. Una etiqueta puede ser razonable con funciones verificadas documentalmente, sin implicar demostración física de una producción.

## Etiquetado auxiliar existente

[`catalog_tags.py`](../../tools/catalog_tags.py) deriva sugerencias de la descripción de metadatos GitHub, no del nombre del repositorio. Usa patrones para familias y géneros declarados, y conserva indicadores de archivo, fork, padre y posible otro dispositivo. Su salida incluye SHA-256 del artefacto de entrada. Es una ayuda de revisión, no una clasificación final ni prueba de funciones. No ampliar ni ejecutar el script por normalizar documentación.

## Ficha de análisis (plantilla conceptual)

~~~markdown
Firmware / variante / versión / autor:
Fuentes y revisión:
Familia funcional / características comprobadas:
Afinidades musicales: etiqueta, razón, nivel de evidencia, límite.
Manual/tutorial: fuente, alcance y versión.
Práctica: objetivo, pasos, resultado esperado/observado, advertencia.
Estado de verificación / destino / integración / pendientes:
~~~

Esta plantilla no cambia el esquema JSON. Las aportaciones reales deben ajustarse a [CONTRACT v2](../CONTRACT.md). No crear una tabla paralela de compatibilidad; esa responsabilidad pertenece a ANALIZER.
