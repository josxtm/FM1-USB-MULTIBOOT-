# Instrucciones de coordinación del ecosistema FM1

## Descubrimiento obligatorio
1. Leer README.md, PROJECTS.json y STATUS.md de main. La ausencia de código en main no significa ausencia de proyectos.
2. Elegir la rama y entrada del proyecto en PROJECTS.json. Leer sus instrucciones locales, PR y documentación antes de cambiar código. No fusionar ramas de producto por conveniencia.
3. Si falta una rama o ruta, verificar las ramas y PR reales; informar incertidumbre. No inventar versiones, resultados, builds, instalaciones ni pruebas físicas.

## Conocimiento compartido y CHO
Antes de investigar o modificar conocimiento del FM1, consultar la rama docs/fm1-practice y el directorio fm1-practice/knowledge-base/: README.md, CONTRACT.md, batches/, índices generados mediante build.py (all, practice y analyzer), e informes sync-audit disponibles en Actions. Evitar duplicados y distinguir fuentes documentales, código inspeccionado, hipótesis y pruebas físicas. Aportar novedades mediante lotes compatibles con CONTRACT v2, con module, targets, fuentes y evidencias, por PR trazable a docs/fm1-practice. CHO (PR #39) audita y enruta; no escribe automáticamente en proyectos ni certifica hardware. No publicar ZIP maestros privados, credenciales ni originales protegidos.

## Límites
No modificar firmware, bootloader o hardware sin autorización específica y validación apropiada. No mezclar ramas, sobrescribir archivos ajenos, publicar secretos o afirmar ejecución de pruebas sin evidencias. Mantener el inventario de main por PR documental; no usarlo como rama de integración de productos. Las investigaciones abiertas permanecen etiquetadas como tales.
