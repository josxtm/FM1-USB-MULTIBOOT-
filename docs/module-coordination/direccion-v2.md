# DIRECCIÓN V2.0 — protocolo de decisiones y aceptaciones
Fecha: 2026-12-16. Mandato: Jose, implantación de Dirección V2.0. Baseline: FM1 UNIVERSE 1.6.0, main 1d9084e5faa34d4d0a4d25d2ca6ae6a0c69ffca2. Registro operativo [DIR-SYNC #264](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/264); las decisiones concretas viven en sus canales originales y se indexan allí. No es un nuevo agente, destino CHO, servicio, workflow o permiso.

## Alcance y responsabilidades
Dirección coordina y resuelve puertas de aceptación técnica dentro del alcance ya autorizado. Jose/Javi conservan las decisiones de propietario que les correspondan; una decisión técnica no crea autorización de ejecución, fusión, publicación, despliegue, hardware ni permisos. Cada responsable local conserva su código y sus pruebas. CHOA audita por su mecanismo existente; CHOCOR coordina por CHO vigente; OPTIMIZATION LAB atiende impedimentos transversales sin duplicar ejecutores. No inferir disponibilidad de CODEXJOS, CODEXJAV, DOTJOS, DOTJAV ni modificar sus tareas, frecuencias o estados de pausa. No incorporar AUTO-RESOLVED a nodos no autorizados. No activar ni revisar periódicamente FM1 Manager To USB. La arquitectura [FM1-UNIVERSE.md](../../FM1-UNIVERSE.md) sigue siendo descriptiva.

## Manual operativo
En cada invocación autorizada de Dirección:
1. Leer [AGENTS.md](../../AGENTS.md), mapa vigente, DIR-SYNC, canales originales y decisiones posteriores; fijar SHA. Si no hay acceso, identificar fuente no consultada, no asumir estado.
2. Identificar solicitud por repo/módulo/puerta/revisión. Buscar resolución previa y ACK. Reutilizar informes y pruebas exactas: no repetir por rutina ni duplicar tareas.
3. Separar dictamen, estado de ejecución, custodia, despliegue y recepción. Cotejar alcance, artefactos, identidad, pruebas positivas/negativas, auditoría independiente cuando corresponda y restricciones. Identificar autor de evidencia y NOT_RUN. No trasladar PASS de otra revisión sin equivalencia acreditada.
4. Si hay evidencia suficiente dentro del mandato, resolver sin esperar autorización administrativa adicional; si hay condición de propietario o de seguridad, respetarla. Si falta evidencia, designar responsable y condición verificable. Una resolución negativa elimina la espera de dictamen, no el impedimento.
5. Publicar en el canal original y enlazar en DIR-SYNC, comprobar relectura y dejar ACK_PENDING hasta acuse real. Si falla publicación, marcar DELIVERY_PENDING, no adjudicar recepción.
6. Revisar cambios desde la última invocación, no reabrir puertas aceptadas sin delta material, conservar historial de correcciones y decidir sobre el nuevo SHA. Continuar trabajo independiente solo si ya autorizado.

Módulos: consultar DIR-SYNC y su canal propio en ciclos ya autorizados; confirmar ACK con ID y revisión. Si falta decisión, registrar solicitud única en canal original, enlazar en DIR-SYNC. No generar órdenes duplicadas ni interpretar una mera publicación como permiso. No se crean cron, triggers, rutas CHO ni notificaciones automáticas.

## Contrato de registro
ID único / fecha UTC de publicación / repo+módulo+puerta / solicitud original / SHA o identidad comprobable / alcance / evidencia y productor / resolución / responsable siguiente / condición de revisión / límites / enlace de respuesta / ACK. Una nueva revisión enlaza la anterior, no borra el historial.

| Resolución | Interpretación |
|---|---|
| ACCEPTED | Alcance concreto satisfecho; no aceptación integral implícita |
| GO | Siguiente paso permitido dentro del mandato vigente |
| CONDITIONAL_GO | Avance solo después de comprobar condiciones explícitas |
| REVIEW_REQUIRED | Falta evidencia específica; no es PASS |
| NO_GO | No se autoriza el avance indicado |
| BLOCKED | Impedimento concreto, responsable y puerta de desbloqueo |

Custodia separada: [FM1-CENTRAL-ARCHIVE.md](../../FM1-CENTRAL-ARCHIVE.md), VALIDATED_DUAL / VALIDATED_SINGLE / pendiente según evidencia; ninguna copia verificada impide validar entrega privada. No publicar originales, credenciales, capturas privadas ni localizadores sensibles. Este protocolo no reemplaza CONTRACT v2, CHOA/CHOCOR ni la autorización explícita de propietario.

## Historial, pruebas y límites
- DIR-BASE-001: registro inicial 10 puertas en #264, no censo exhaustivo.
- DIR-TS02/TS03/TSMA: [decisión publicada](https://github.com/josxtm/SEQTIK-ANDROID/issues/5#issuecomment-7787894812); V0.2 aceptada como prototipo sintético exacto, V0.3 revisión de delta, importación real NO_GO. Se consultaron PR y dictámenes publicados; no nuevas pruebas de navegador por Dirección.
- DIR-EMU/FAB/UAL/AL/OPT: [decisión publicada](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/238#issuecomment-7787895551); auditoría histórica de piloto delegado aceptada técnicamente, acceso universal y solicitudes privadas bloqueados. No ejecución de firmware en este ciclo.
- SYNOPTIK físico y TD3 RC1: conservar puertas y actas existentes.
- Pruebas de operación: relectura de issue y respuestas, verificación de diff exclusivamente documental, cotejo de enlaces y alcance; no prueba de entrega automática ni ACK. Registrar resultados reales en DIR-SYNC.
- Limitación conocida: un hilo no escucha otros hilos automáticamente; requiere invocación autorizada y acceso a GitHub. No afirmar seguimiento permanente ni estado actualizado sin consulta.

## Roadmap de implantación
Registro y decisiones iniciales publicados; pendiente reconciliar todo el inventario de módulos, adopción individual, revisión de la PR documental e integración autorizada. Mantener [estándar documental](../../FM1-DOCUMENTATION-STANDARD.md) en ciclos existentes. Sin fechas o porcentajes inventados.
