# FM1 NEXUS — N5-R0 · catálogo y entrada única
2026-12-24 UTC · DOTJAV · candidata 0.5.0-dev
Base N4-R0 3555d534cde32c93616de9b1cd90ac035199f053, PR #280.
N1–N4 intactas. El catálogo no es el inventario canónico ni un registro de agentes.

## Fuentes
- Main exacto 4723660deea399a58a010f844fc499abb5aceaad:
  [FM1-UNIVERSE.json](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/4723660deea399a58a010f844fc499abb5aceaad/FM1-UNIVERSE.json),
  Git blob d72c3a46886098a4e37eabdfd6abc38ab0f491a0,
  SHA256 fe89563816ed30583b1e8023b5d0a5d3df01ebf66e5af8c2941ba0965800ec72;
  [PROJECTS.json](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/4723660deea399a58a010f844fc499abb5aceaad/PROJECTS.json),
  Git blob 05f987cd9db21faf59e1b28f3a8cde727f0c1789,
  SHA256 6e7c1dd0a6c6545519671146e1b2d2c2b859dd635a152dec128a09b8fac4cb71.
- Universo v1.8.0, autoridad descriptive_only, revisión 17/12/2026.
  No se infiere horario/estado actual de una rama, fuente o arista.
- AGENTS.md, DOCUMENTATION STANDARD, CONTRACT v2, CHO v2, AUTO-RESOLVED
  y CENTRAL ARCHIVE preservan atribuciones. Mapa no concede nuevas operaciones.

## Función implementada
Un solo punto de entrada local, nexusctl.py, con cinco grupos de comandos
fijos: core, history, guide, timing, catalog. Cada grupo deriva al script
anterior exacto, sin shell, plugins dinámicos ni ejecución arbitraria.
El catálogo solo consulta dos JSON fijados: summary, nodes, node ID,
connections ID, capabilities. Lee los archivos mediante N1, confirma
huellas, correspondencia de IDs, relación nodo/proyecto y extremos de aristas.
No agrega nodos ni aristas al universo. NEXUS describe sus cinco grupos
como candidatas aparte. TRACK STUDIO es referencia externa #61, nunca
destino CHO añadido. Se conservan los estados originales de Manager y
Multiboot sin reactivarlos; los valores de AUTO-RESOLVED son referencias
históricas, no permisos. No hay comando instalar, enviar, iniciar, flash,
hardware, cambiar etapa, programar, fusionar ni gestionar credenciales.

SNAPSHOT_MATCHED no certifica el estado operativo. Estado vivo UNKNOWN,
permiso NOT_GRANTED y registro CHO NOT_CHANGED. Pines viejos no se
actualizan retrospectivamente; una revisión diferente queda BLOCKED hasta
auditarla. REJECTED para consulta no válida. Las relaciones son exclusivamente
las del mapa, incluyendo transport_verified=false. 37 nodos, 26 proyectos,
87 relaciones, 0 transportes verificados en ese mapa. No significa que
ninguno de los módulos disponga de transportes observados en otros ensayos.

## Uso
Desde el checkout de #280 con los archivos locales fijados, Python 3.12.16,
Node 24.24.0 para N4. El paquete consolidado incluye copias públicas exactas
de los archivos necesarios para la reproducción del banco local, no motores,
firmware, audios, credenciales ni aplicaciones instaladas.

~~~sh
python -B fm1-nexus/nexusctl.py info
python -B fm1-nexus/nexusctl.py catalog --workspace fixtures/catalog summary
python -B fm1-nexus/nexusctl.py catalog --workspace fixtures/catalog nodes
python -B fm1-nexus/nexusctl.py catalog --workspace fixtures/catalog node music-analyzer
python -B fm1-nexus/nexusctl.py catalog --workspace fixtures/catalog connections emulator-qa
python -B fm1-nexus/nexusctl.py catalog --workspace fixtures/catalog capabilities
~~~

El directorio fixtures/catalog contiene los dos JSON de main fijados;
en checkout normal obtenerlos por su revisión explícita y no editar main.
Consultar los manuales de N1–N4 para los demás grupos. La entrada única
no certifica seguridad en un entorno multiusuario: checkout, intérpretes
y entorno local de confianza. No utilizar scripts ajenos al allowlist.

## Pruebas
16 nuevas pruebas por modo, incluye comparación 37/37 nodos, 26/26
referencias de proyecto y todas las 87 aristas consultadas por nodo, estados
pausados, datos ausentes/alterados, symlink, NEXUS no añadido al mapa y smoke
de los cinco grupos. Reejecución integrada de las cinco baterías documentada
en evidence/consolidated-*.log. No sumar normal/-O como pruebas distintas.
La retrospectiva íntegra consta en INFORME-FINAL.md.

## Dictamen
GO catálogo y piloto local consolidado. NO-GO producción, cambios de
inventario/CHO, estado vivo, motores, despliegue o merge. El siguiente paso
no es una nueva implementación: revisión independiente N1–N5 y decisión de
Dirección; E05, RP05 y pruebas de navegador conservan puertas separadas.
