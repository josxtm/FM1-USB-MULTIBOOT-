# FM1 NEXUS — clasificación arquitectónica oficial

**ID documental:** NEXUS-CLASS-001  
**Fecha de decisión:** 2026-12-24 UTC  
**Decisión:** Javier ha aprobado expresamente la denominación y clasificación como **FM1 NEXUS — Capa de interoperabilidad y validación del universo MWAVE-FM1**.  
**Estado:** clasificación aprobada por Javier e integrada en main mediante [PR #281](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/281), merge `17da98a781b9f57246976edb2a40577aa56ce31e`. Piloto local 0.5.0-dev terminado, no admitido en producción.

## Naturaleza

NEXUS es una **capa transversal de software**, con una implementación técnica en su propia rama y directorio. No se clasifica como producto independiente, nuevo agente, servicio operativo central, destino CHO, planificador ni controlador de hardware. Su función es proporcionar una interfaz común de consulta, validación y diagnóstico a los módulos existentes. Un grupo o comando de NEXUS no concede permiso, orden ni nueva responsabilidad a su consumidor.

Se sitúa entre el agente/consumidor autorizado y el contrato o fuente original del producto. No reemplaza motores, herramientas, validadores científicos, interfaces de usuario, fuentes de datos ni mecanismos de coordinación:

~~~text
Agentes y módulos existentes (cada encargo autorizado)
                  ↓ consulta local
        FM1 NEXUS · interfaz común JSON
                  ↓ adaptadores fijados y acotados
   Contratos, catálogos y evidencias originales existentes
                  ↑ resultado + procedencia + límites
~~~

El esquema representa una relación conceptual, no una arista operativa del universo ni una autorización para ejecutar.

## Alcance actual y uso potencial por consumidor

| Capacidad | Consumidor pertinente | Estado comprobado |
|---|---|---|
| N1: perfiles, planes, relectura de recibos WASM existentes, metadatos HTML/WAV | EMULATOR LAB, QA | GO local; no lanzamiento ni certificación de motores |
| N2-R0: resúmenes históricos de E05/E06 | EMULATOR LAB, Dirección | Historial fijado; estado vivo pendiente |
| N3-R0: QA estática HTML único/ZIP, Leyenda gestos y recursos | STUDIO LAB, PRACTICE, FIRMWARE LAB y productores de guías | QA estática local; navegador pendiente, no modifica maestros |
| N4-R0: comparación escalar de tiempo, frames y residuos | MUSIC ANALIZER, TRACK STUDIO (repositorio independiente SEQTIK) | Pruebas sintéticas; RP05 bloqueada, no importación ni inferencia |
| N5-R0: catálogo descriptivo y entrada local de cinco grupos | Dirección, CHOA, CHOCOR, agentes autorizados | Inventario v1.8.0 fijado; no estado vivo, no control ni órdenes |

Estas son pertinencias y referencias, no integraciones acreditadas de los productos. Los demás módulos podrán evaluar adaptadores únicamente en sus propios ciclos y alcances autorizados.

## Responsabilidades y límites

- DOTJAV: mantenimiento técnico y documental de la candidata, calidad de adaptadores y evidencias NEXUS. No se crea un agente adicional.
- Propietarios de los módulos: conservan código, datos, contratos, ejecución, validación y autoridad técnica de su ámbito.
- DIRECCIÓN: acepta o rechaza admisión y despliegue por alcance y revisión. CHOA: auditoría de referencias y evidencias. CHOCOR: dependencias y coordinación mediante registros existentes. Agenda/Dashboard: observación, no ejecución.
- Mantener CONTRACT v2, CHO v2, FM1 DOCUMENTATION STANDARD v1.0, CENTRAL ARCHIVE v1.4 y permisos existentes. No extender AUTO-RESOLVED, crear automatizaciones, activar pausados ni emitir órdenes. Manager permanece excluido y Multiboot pausado.
- No usar ningún catálogo para conceder permisos ni ejecutar código remoto. No instalar CLI-Hub, crear ruta de envío paralela, modificar firmware, tocar hardware, procesar música real, seleccionar reconocedor, publicar datos privados ni fusionar ramas por esta clasificación.

## Evidencias y puertas

- Candidata: [PR #280](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/280), rama `feat/fm1-nexus-pilot-djav`, entrada `fm1-nexus/nexusctl.py`, revisión [aa64dab45684cce551faae6b3b7c0994bccbfd7e](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/aa64dab45684cce551faae6b3b7c0994bccbfd7e/fm1-nexus/INFORME-FINAL.md), base #233. 47/47 archivos cotejados, 95/95 pruebas en normal y 95/95 en -O (misma batería). 37 nodos/26 proyectos/87 relaciones del mapa fijado, no nuevas aristas.
- [Informe final](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/aa64dab45684cce551faae6b3b7c0994bccbfd7e/fm1-nexus/INFORME-FINAL.md); [entrega DIR-SYNC](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/264#issuecomment-8016878262); [custodia contrastada](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/264#issuecomment-8016930554), ZIP/PDF verificados en Dropbox, ruta canónica pendiente.
- **GO_PILOTO_LOCAL / NO-GO_PRODUCCIÓN.** Revisión independiente y admisión de Dirección pendientes. N2-R1 requiere interfaz de consulta oficial E05; N3-R1 navegador cualificado; N4-R1 esquema, recibo, procedencia y alineación admitidos. No se ratifica RP01/RP05 ni se cambia `confidence:null` o `BLOCKED_FOR_SELECTION`.

## Registro de arquitectura

Se inscribe en el registro de iniciativas/capas transversales [FM1-UNIVERSE-INTAKE.md](../../FM1-UNIVERSE-INTAKE.md) y en [FM1-UNIVERSE.md](../../FM1-UNIVERSE.md). El mapa estructurado `FM1-UNIVERSE.json` y `PROJECTS.json` conservan revisión 1.8.0 y sus IDs, nodos y relaciones: no se da de alta un nuevo producto ni ejecutor. La referencia descriptiva permite descubrir su código sin alterar los pines del catálogo ni la topología. No afirmar integración a main antes de verificarla.

## Historial

- 2026-12-24: clasificación aprobada por Javier; piloto local N1–N5-R0 documentado, custodia Dropbox verificada. Registro documental propuesto para revisión.
- 2026-12-24: clasificación integrada documentalmente en main; [guion maestro NEXUS v1.0](fm1-nexus-master-v1.0.md) propuesto para revisión y aprobación de Dirección. [Matriz de alcance](fm1-nexus-master-matrix-v1.0.json). No autoriza implantación.
