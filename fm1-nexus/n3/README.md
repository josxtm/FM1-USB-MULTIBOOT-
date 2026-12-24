# FM1 NEXUS — N3-R0 | QA estática de guías visuales
2026-12-24 UTC · DOTJAV · candidata 0.3.0-dev
Base N2-R0 5bece4b553407ee3757475b5f09bc620c8e14c09, PR #280.
N1 y N2 quedan intactas. Sin aprobación nueva en DIR-SYNC; N2-R1 (estado vivo)
queda pendiente de E05. Se avanza una tarea documental autónoma, sin modificar
maestros, motores, guías ni activar módulos.

## Contrato y fuentes
- [STD-GESTOS-001](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/f767820df03d2ca996048007babc3d4228d151e5/docs/module-coordination/fm1-leyenda-gestos.md), sección 9, perfil aprobado por Javier.
- [Plantilla HTML conceptual fijada](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/f767820df03d2ca996048007babc3d4228d151e5/docs/module-coordination/assets/fm1-leyenda-gestos-plantilla-v1.html), Git blob f9820b6f10bc7c28c7b3bf6aa8a468ccc32abd3a, SHA-256 2db170a3fd000a0cf825025773772dbcc94c63985b31a10d2960b91bca701ba7. No entregar plantilla como receta real.
- FM1 NEXUS N1 reutiliza lector local anclado, rutas relativas y errores sanitizados.
- AGENTS.md, DOCUMENTATION STANDARD, UNIVERSE 1.8.0, CENTRAL ARCHIVE 1.4;
  NEXUS continúa como candidato, no nuevo destino CHO.

## Función implementada
Dos comandos offline HTML y ZIP, sin extracción a disco. Un ZIP contiene
1–16 HTML autónomos de raíz, uno por guía; no se admiten miembros extra,
duplicados incluso por plegado de mayúsculas/NFC, rutas, enlaces, carpetas,
cifrado ni métodos ajenos a stored/deflate. CRC de cada HTML, máximo 64 MiB
de ZIP, 32 MiB/HTML y 128 MiB totales; 500.000 etiquetas y profundidad acotada.
El informe cuenta marcadores de Leyenda gestos, paneles con versión 1.0,
grupos, fichas e IDs, tarjetas sin icono/control/detalle, IDs duplicados,
fragmentos ausentes, referencias no embebidas, CSS url/@import (heurística),
srcset, scripts, manejadores, contextos interactivos y enlaces de navegación.
Los enlaces de cita externos se distinguen de recursos de carga automática.
Los recursos embebidos se cuentan, no se decodifican ni reproducen.
Las salidas locales identifican el ZIP y HTML por SHA-256; no exponen textos,
nombres de archivo o URLs de las guías. No se publican hashes privados.

Estado STATIC_INSPECTED (0) significa inspección terminada, no guía aprobada;
REJECTED (2), BLOCKED (3). MARKERS_PRESENT no implica acción visible, iconos
correctos, texto no vacío, orden real ni mapa de controles. NO_DETECTED_INDICATORS
no acredita funcionamiento offline. No es validador HTML completo, parser CSS
semántico, sanitizador ni protección multiusuario. No ejecutar archivos JS,
cargar medios o abrir enlaces. Se exige revisión visual y funcional posterior.

## Reproducción
Obtener la plantilla exacta de la revisión citada en un directorio autorizado,
renombrarla localmente template.html; no reformatear. Usar Python 3.12.16 Linux.
~~~sh
python -B fm1-nexus/n3/guide_qa.py --workspace /ruta/autorizada html template.html
python -B fm1-nexus/n3/guide_qa.py --workspace /ruta/autorizada zip guias.zip
NEXUS_GUIDE_TEMPLATE=/ruta/autorizada/template.html python -B -m unittest discover -s fm1-nexus/n3 -p 'test_guide_qa.py' -v
NEXUS_GUIDE_TEMPLATE=/ruta/autorizada/template.html python -B -O -m unittest discover -s fm1-nexus/n3 -p 'test_guide_qa.py' -v
~~~

## Resultados propios
- 20/20 pruebas normal y 20/20 -O (misma batería). Plantilla exacta:
  2 grupos, 6 fichas, 0 anclas rotas, 0 referencias de carga no embebidas.
- Ensayo adicional sobre dos guías ya entregadas a Javier (TD-3-MO y Zoom L6):
  ZIP 2/2 HTML únicos, CRC correcto, bytes comparados con las dos entregas
  individuales 2/2 iguales. 268 grupos/pasos marcados, 463 fichas, 45
  referencias de audio embebido (solo recuento), 0 fichas sin los tres
  marcadores, 0 IDs duplicados y 0 fragmentos ausentes. Seis enlaces de cita
  externa conservados, sin seguirlos. No se modifica ningún original.
- Los resultados agregados no incluyen audio, imágenes, archivos ni hashes
  de las guías privadas. Plantilla pública únicamente en template.json.
- Se intentó renderizar solo la plantilla pública con Chromium instalado,
  sin relajar sandbox. Exit 127:
  `/usr/bin/chromium: 153: exec: /usr/lib/chromium/chromium: not found`.
  No se produjo captura; navegador, offline real, visibilidad, ajuste móvil y
  reproducción de medios siguen NOT_EXECUTED. No sustituir esta evidencia por
  heurísticas CSS. Entorno posterior autorizado: comprobar 1280×800 y móvil,
  navegación interna, ausencia de peticiones externas, legibilidad de fichas,
  pérdida de elementos y controles; abrir exclusivamente material autorizado.

## Dictamen
GO N3-R0 para inspección local estática; NO-GO certificación visual, ejecución
de firmware, autenticidad de LCD/audio, despliegue, integración productiva,
registro de destino o merge. Próximo trabajo independiente posible:
N4-R0 contratos de exportación MUSIC ANALIZER / TRACK STUDIO con entradas
sintéticas, sin sustituir sus validadores. N2-R1 sigue condicionado al
responsable E05 y a Dirección. No se han fusionado ramas.
