# FM1 PRACTICE !!
 
Directorio independiente de la Biblia. Rama de trabajo: `docs/fm1-practice`. No modificar firmware, bootloader, módulos FM1 SCREEN/ANALIZER, ni fusionar automáticamente a main.

## Estado vigente — v1.3.0-RC37 (2026-11-30)

- Última entrega privada registrada: RC37, ZIP con un único HTML autónomo offline. Objetivo: v2.0.0 FINAL.
- RC35: normalización gráfica y contraste; RC36: tipografía, glosario junto a configuración, tarjetas, diagramas y compactación; RC37: documentación y vídeos en dos columnas adaptativas y barra compacta de progreso.
- 40 resúmenes prioritarios y 16 estilos musicales registrados en entregas anteriores. Las afinidades musicales no son estadísticas de popularidad.
- Validación comunicada de RC37: sintaxis JavaScript e integridad ZIP; revisión visual y funcional Android/iPad pendiente. No constituye certificación física ni auditoría independiente del archivo privado.
- Pendientes: comprobar contraste y navegación, laboratorios sonoros, ampliar los 15 manuales prioritarios y prácticas, integrar clasificación contrastada del catálogo y cerrar regresiones antes de FINAL.
- Producción programada cada hora (minuto 00, según planificación registrada); no implica que cada ejecución genere una versión.

## Coordinación y mantenimiento

Consultar [responsabilidades](knowledge-base/MODULE-RESPONSIBILITIES.md), [contrato](knowledge-base/CONTRACT.md) y [base central](knowledge-base/README.md) antes de integrar novedades. FM1 Radar descubre fuentes; FM1 Knowledge contrasta, analiza y clasifica. PRACTICE consume el índice pedagógico; ANALIZER analiza compatibilidad y SCREEN consume sus resultados. CHOA audita y CHOCOR coordina solicitudes y dependencias mediante registros persistentes. No duplicar investigaciones ni simular comunicaciones entre hilos.

Cada entrega nueva debe actualizar este README con versión, fecha, cambios, evidencias disponibles, limitaciones y pendientes. Separar inventario histórico, resultados documentales, pruebas automatizadas y pruebas físicas. Registrar SHA-256 del paquete cuando esté disponible y no publicar el ZIP privado. No actualizar cifras sin evidencia.

## Inventario histórico de referencia — v0.9.1 (2026-11-28)
- 40 perfiles / 800 apartados; 15 firmwares prioritarios; 49 prácticas, 183 pasos; 15 rutas de 6 etapas.
- 5 cursos por géneros, 8 recetas de síntesis, compositor y mezclador.
- 33 referencias visuales offline (28 con hash Git).
- 18 pendientes revisados: 15 siguen pendientes de investigación; 257 verificados documentalmente.
- Conservar v0.9.0 y v0.9.1 completos, y mantener historial. Las pruebas Android/FM1 físicas no están certificadas.
- La edición UNICO usa módulos comprimidos gzip y un iframe para navegar sin enlaces entre archivos Android. Mantener también la edición modular.

## Política de archivos
Este repositorio es público. No subir originales gráficos de terceros, grabaciones, fuentes de licencia no comprobada, claves, tokens ni ZIP íntegros que los contengan. Conservar los ZIP personales fuera de GitHub; subir código propio, scripts de reconstrucción, manifiestos y documentación original. No se ha cargado todavía el conjunto completo de fuentes de la aplicación.

## Flujo
1. Partir del ZIP de la última versión, verificar su SHA-256 e integridad.
2. Aplicar cambios con scripts versionados; conservar archivos anteriores.
3. Verificar coherencia matriz HTML/CSV, rutas, controles, sonidos y navegación offline.
4. Entregar ZIP y HTML con versión explícita. No generar APK sin autorización literal G E N E R A A P K (sin espacios internos).
5. Registrar limitaciones y cambios, y conservar evidencia de pruebas.

La recuperación de imágenes se ensayó en la rama `docs/fm1-practice-visual-v083` (PR #26); no es necesario fusionarla a main para trabajar en la Biblia.

No confundir este registro con una copia completa del código ni con una certificación de manuales.