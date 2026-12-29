# FM1 MUSIC LAB · Melodic Techno · R2 técnica

Mandato de Dirección #290 [8201888449](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/290#issuecomment-8201888449), GO_PDF_REBUILD_CANDIDATE_ONLY, alcance documental C04 y objetivo C05 admitidos. Base PREPRESS-002 SHA-256 920406ab11399b2e5dcc6e761d6dd98207403e0b25961afae7a7489d0a844591 (CRC 208/208, SHA interno 207/207). Cuatro pines R1 originales iguales. Guardias sustituidas únicamente en copia R2 por verificación de autorización, fuente y revisión R1. Ninguna generación nueva de audio; 68 recursos existentes correspondientes (37+31), matriz previa intacta en datos gráficos/IDs y vínculos; 89 segmentos delta. No nuevos géneros.

## Resultado de archivos definitivos
| Edición | Páginas | Formato lógico | Bytes | SHA-256 |
|---|---:|---|---:|---|
| Tablet | 215 | 800×500 (16:10) | 1017563 | dfef7b943a0bcc96fee00fa015abe90a9eff63346977cf79293d1050e5a49ce5 |
| Phone | 197 | 390×844 vertical | 1011502 | 9f3e0bd8ebba5697b0c7221f6c7b10b29b8d9bcd641040ca05179e924e57a21f |

## QA por puerta (productor)
- QA01 PASS_SCOPE: pines, proyecto 48 compases 801 eventos 960 PPQN, correspondencia C01–C03 y C04/C05 aceptadas en alcance explícito. Le Brave Idea 02:19 fuente primaria documental, sin escucha; otras referencias son contexto/localización set/tutorial, no eventos internos acreditados. No reconstrucción ni atribución falsa.
- QA02 PASS_TECHNICAL: 86 lecciones (10 comunes+76 específicas), texto, gráficos, ejercicio y diagnóstico, referencias, extractos; lectura seleccionable, diagramas vectoriales, una base semántica. Revisión C02 por utilidad, 18 fuentes, 72 glosario, 17 capítulos.
- QA03 PASS_SCOPE: progresión desde cero, 8 etapas, 6 talleres; cuatro rutas y 17 destinos de capítulos coinciden, índice temático, resumen, paridad de 86 IDs y listas de audio en ambos perfiles.
- QA04 PASS_OBJECTIVE: datos/ejes y vínculos por ID; reemplazos gráficos PREPRESS preservados, mediciones originales distinguidas de modelos. G07-04 lead exacto A/B y casos C01/C05 corroborados por expedientes; sin volver a generar audio. 78 exactas en alcance, 7 documentales, 1 no sonora.
- QA05 PASS_OBJECTIVE_SCOPE / PERCEPTUAL_NOT_EXECUTED: pines de los 68 recursos (37+31) y relecturas previamente acreditadas. 190 tarjetas/QR por cada PDF incluidos 68 únicos en biblioteca; no afirmar escucha ni salida de FM1; Q/glide/importación/hardware ajenos no probados. C04 aceptado documentalmente, C05 objetivo por Dirección; checklist 68 recursos disponible.
- QA06 PASS_TECHNICAL: 412/412 páginas de PDF final renderizadas a escala 1,25, 28 contactos revisados y muestras técnicas a tamaño lógico, 0 glifos NUL/reemplazo, 0 cajas de texto fuera, 0 colisiones detectadas, 0 contenido informativo bajo 11 pt tablet/12 pt phone, 0 cadenas del dibujo ausentes del PDF. Encabezados y folios ornamentales se distinguen. Conservada tipografía/paleta R2, reflujo de columnas y apéndices sin reducción de texto ni relleno. Espacio natural en páginas de contraste/fin de unidad, no página vacía.
- QA07 PASS_CONTENT_AND_NAVIGATION: 491 tablet (281 internos +210 externos), 479 phone (269+210); 190/190 QR reales por edición decodificados desde recorte renderizado PDF, URL/etiqueta/MP3 hash coincidentes con manifiesto; 68/68 recursos por biblioteca, 22 marcadores por edición de los que 17 son capítulos. Comprobación exacta de destino de cada enlace interno /Dest y referencia de objeto página, títulos del índice y rutas, URIs de fuentes y audios. Custodia externa verificada por recibo posterior separado.
- QA08 PENDING: revisión independiente de PDF R2 y valoración editorial/escucha por el propietario; no aceptación anticipada.

## Correcciones diferenciales encontradas en el propio rebuild
1. Primera materialización de 226/206 páginas reveló caracteres NUL en la extracción real (106 tablet, 115 phone: flechas, alteraciones y símbolos matemáticos de fuente Noto no cubierta). Fallback DejaVu Sans/Bold incrustado por run, anchura exacta, sin sustitución de texto: 0 errores posteriores. No confiar en apariencia de SVG.
2. Revisión de navegación: el parser PyMuPDF clasifica referencias /Fit como LINK_NAMED (page string); se inspeccionó /Dest de pypdf y números reales de páginas, sin confundir representación con enlace roto. Todos destinos esperados comprobados; se añadieron QR y enlace por cada recurso también en biblioteca.
3. Mejora de composición: balance de particiones por medida del contenido, evitar líneas solas, reducir sólo separación de gráfica de arreglo, sin cambiar datos ni fuente. Tabla/phone reflujo 221/206; apéndice agrupado por altura, primer intento tablet no cabía (GLOSARIO-1) rechazado y corregido con 14 entradas máximas distribuidas; resultado 215/197. Ningún audio repetido ni texto técnico oculto. Los parciales de build no son entregables. 
4. Texto C04: fuente documental, no estado técnico visible ni afirmación de escucha. C05: estado perceptivo explícito; en cierre «puedes construir», no asumir que el lector lo ha ejecutado. Portada y metadatos R2 candidata revisada.

MASTER PROTOCOL §12.2 + QA-GATES/EDITORIAL-SPEC consolidan procedimiento de producción y prevención de defectos. 
**GO_TECHNICAL_CANDIDATE / NO_GO_FINAL_RELEASE / NO_GO_COLLECTION** hasta QA08 y aceptación propietario. Coste adicional 0€, sin CODEX, Dropbox, cargos, permisos, hardware, merge o cambios de audio.
