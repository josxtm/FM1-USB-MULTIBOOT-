# Arquitectura de CHO v2

`PROJECTS.json` de main aporta la identidad, el nombre, la rama y la entrada de cada proyecto. `project-registry.json` fija el commit de ese inventario y configura las capacidades y los destinos efectivos. `module-registry.json` asigna proyectos a módulos y declara sus relaciones. Un proyecto puede participar en la coordinación con su índice desactivado.

`build.py` valida los lotes, aplica las rutas explícitas y consolida las identidades. Los registros sin destino quedan en el índice global. El enrutador expande shared únicamente a PRACTICE y ANALYZER. El deduplicador conserva los candidatos y distingue identidades exactas, discrepancias de contenido, objetivos coincidentes y fuentes reutilizadas.

`sync_audit.py` reconstruye los índices a partir de los datos para contrastar el resultado publicado. El informe de dependencias muestra relaciones requeridas, opcionales, de investigación y de integración. Las relaciones requeridas y de integración pueden bloquear un módulo. En SCREEN, USB es requerido y Wi-Fi es una línea de investigación.

La coordinación se conserva en Git. El coordinador calcula la vista de solicitudes, respuestas, tareas y eventos. Los proyectos leen y aportan registros por PR. Los eventos documentan alcance y evidencias mediante referencias a fuentes y cambios. La revisión humana comprueba que una referencia de integración incorpora el cambio descrito.
