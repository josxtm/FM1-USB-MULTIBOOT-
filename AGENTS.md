# Instrucciones de coordinación del ecosistema FM1

## Fuente única de arquitectura (obligatoria)
Antes de trabajar en cualquier módulo o visualizar relaciones, consultar [FM1-UNIVERSE.md](FM1-UNIVERSE.md) y [FM1-UNIVERSE.json](FM1-UNIVERSE.json) de main integrado, fijar revisión/SHA y no usar mapas locales como autoridad. Proponer cambios por PR documental a main, preservar IDs existentes y evidencias. No confundir mapa descriptivo con permisos, destinos CHO, estados o acuses. No activar pausados ni cambiar programación. Si la fuente no es accesible, marcar la copia verificada como obsoleta y no inferir nuevas rutas.

Para nuevos proyectos, registrar alcance, evidencia y rama/entrada realmente localizadas (null si no hay); no confundir iniciativas transversales ni líneas de investigación con agentes o destinos. Consultar [registro de alcance](FM1-UNIVERSE-INTAKE.md). Revisar avisos de consumidores y ramas del CI de inventario existente; no crear nuevas automatizaciones.

## Descubrimiento obligatorio
1. Leer README.md, PROJECTS.json y STATUS.md de main. La ausencia de código en main no significa ausencia de proyectos.
2. Elegir la rama y entrada del proyecto en PROJECTS.json. Leer sus instrucciones locales, PR y documentación antes de cambiar código. No fusionar ramas de producto por conveniencia.
3. Si falta una rama o ruta, verificar las ramas y PR reales; informar incertidumbre. No inventar versiones, resultados, builds, instalaciones ni pruebas físicas.

## Conocimiento compartido y CHO
Antes de investigar o modificar conocimiento del FM1, consultar la rama docs/fm1-practice y el directorio fm1-practice/knowledge-base/: README.md, CONTRACT.md, batches/, índices generados mediante build.py (all, practice y analyzer), e informes sync-audit disponibles en Actions. Evitar duplicados y distinguir fuentes documentales, código inspeccionado, hipótesis y pruebas físicas. Aportar novedades mediante lotes compatibles con CONTRACT v2, con module, targets, fuentes y evidencias, por PR trazable a docs/fm1-practice. No publicar ZIP maestros privados, credenciales ni originales protegidos.

## CHOA y CHOCOR

- **CHOA (CHO Auditor)** revisa el enrutamiento, los conflictos y los registros sin destino. Publica los hallazgos del commit auditado en `choa-chocor-handoff.json` y `choa-chocor-handoff.md`. [FM1 Knowledge Synchronizer](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/workflows/fm1-practice-knowledge.yml)
- **CHOCOR (CHO Coordinación, CHO v2)** cruza los hallazgos con las solicitudes activas. Propone una tarea cuando hay una sola solicitud activa para el módulo. Una tarea aceptada por PR conserva el identificador `finding_id` para que las auditorías posteriores puedan seguir el hallazgo. [Guía de uso](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/docs/fm1-practice/fm1-practice/knowledge-base/CHO-V2-USER-GUIDE.md)
- **Colaboración entre proyectos.** Cualquier hilo con acceso al repositorio puede consultar solicitudes, respuestas y tareas, y publicar aportaciones mediante PR hacia `docs/fm1-practice`. Antes de abrir una solicitud, revisa si el módulo ya tiene una solicitud o un lote. Los hilos consultan los registros cuando se les invoca. [Registros de coordinación](https://github.com/josxtm/FM1-USB-MULTIBOOT-/tree/docs/fm1-practice/fm1-practice/knowledge-base/coordination)

En un hilo nuevo puedes pedir «Usa CHOA para revisar los hallazgos de este módulo» o «Usa CHOCOR para consultar las solicitudes entre SCREEN y ANALYZER sobre `connectivity.wifi`».

## Límites
No modificar firmware, bootloader o hardware sin autorización específica y validación apropiada. No mezclar ramas, sobrescribir archivos ajenos, publicar secretos o afirmar ejecución de pruebas sin evidencias. Mantener el inventario de main por PR documental; no usarlo como rama de integración de productos. Las investigaciones abiertas permanecen etiquetadas como tales.

## FM1 DOCUMENTATION STANDARD v1.0 — directiva obligatoria
Leer y aplicar [FM1 DOCUMENTATION STANDARD v1.0](FM1-DOCUMENTATION-STANDARD.md) a todos los módulos incluidos en el alcance, también los pausados, salvo FM1 Manager To USB (exclusión expresa del propietario), dentro de sus responsabilidades y sin alterar su programación. Documentar funciones, características, instrucciones, cambios, compilaciones/ejecuciones, errores y evidencias. Reutilizar documentos y mantener historial. Normalización documental y resolución de errores de producto son trabajos independientes: registrar el fallo, no arreglar PR ajenas para documentar; validar Markdown/enlaces/diff, respetar protecciones y continuar otro módulo si la integración queda pendiente. No crear automatizaciones, ampliar permisos ni reactivar proyectos. AUTO-RESOLVED solo donde ya esté autorizado.

### Mantenimiento permanente
Aplicar el ciclo de la sección 7 del estándar en cada ejecución autorizada: recuperar, detectar, mantener, compartir conocimiento reutilizable por CONTRACT v2, comprobar y registrar. La finalización de la implantación o de una fase no termina la obligación documental. No crear versiones/commits si no cambia nada; justificar no-op en el informe ordinario. La mejora transversal conserva esta revisión permanente, sin activar pausados ni sustituir el desarrollo de los módulos.

Excepción vigente: no normalizar ni revisar periódicamente la documentación de FM1 Manager To USB; conservar sus fuentes e historial, sin reactivar su desarrollo.


## Almacén central privado — regla transversal
Aplicar [FM1-CENTRAL-ARCHIVE.md](FM1-CENTRAL-ARCHIVE.md) a todo archivo entregable generado por cualquier productor FM1, consultar el depósito privado antes de solicitar otra subida y aplicar la puerta de cierre v1.4: almacén central y Dropbox verificados si ambos son accesibles y autorizados; al menos una copia verificada si el otro destino está bloqueado, con incidencia registrada; ninguna copia verificada impide validar la entrega. CHOA audita y CHOCOR coordina bloqueos; no publicar datos privados, ampliar permisos, reactivar nodos ni modificar frecuencias. La publicación no acredita adopción individual.

## DIRECCIÓN V2.0 — registro de aceptaciones
Consultar [DIR-SYNC #264](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/264) y [protocolo DIRECCIÓN V2.0](docs/module-coordination/direccion-v2.md) en los ciclos ya autorizados cuando corresponda una decisión o aceptación. Resolver por alcance y revisión fija, con evidencia suficiente y sin duplicar pruebas; publicar en canal original y enlazar en DIR-SYNC, distinguir ACK de publicación. No sustituir CHOA/CHOCOR, ampliar permisos, crear automatizaciones, activar pausados ni modificar programación. El registro no es autoridad para hardware, fusión, despliegue o nuevas ejecuciones.
