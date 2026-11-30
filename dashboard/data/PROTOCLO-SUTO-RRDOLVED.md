# PROTOCLO SUTO RRDOLVED
Version 1.0 — transición desde FM1 AUTO-RESOLVE GOD MODE.
## Guion maestro
Conservar instrucciones originales, frecuencias, responsabilidades y seguridad. En cada ciclo consultar estado real, órdenes selectivas y registros CHOA/CHOCOR; ejecutar trabajo verificable prioritario; ante fallo probar alternativa segura y acotada; si persiste avanzar tarea independiente; validar, publicar evidencias y registrar continuación. No inventar resultados ni comunicaciones. Intervención humana solo ante bloqueo insalvable o prueba física. No generar trabajo artificial.
## Modelo híbrido
Desarrollo y CI locales autónomos. Aportaciones compartidas mediante propuestas trazables: CHOA audita calidad y evidencia, CHOCOR coordina destinos y dependencias antes de consolidación validada en base central. No bloquear trabajo independiente mientras se revisa. No suplantar coordinadores.
## Órdenes selectivas
ID único, destinatarios, prioridad, tipo puntual/permanente, objetivo, criterio de aceptación, estado y evidencia. Distribución mediante actualización de automatizaciones existentes; no comunicación directa entre hilos. Evitar duplicados y no ampliar permisos automáticamente.
## Alcance
Knowledge Radar (Radar descubre, Knowledge contrasta), WIFI, ANALIZER y PRACTICE. Agenda excluida de cambios; SCREEN pausado. CHOA y CHOCOR no confirmados como automatizaciones independientes activas.
## Topología y telemetría
dashboard/data/god-mode-topology.json, rama fm1-dashboard-status, commit 32d86842e194406cb8f4115d9d3f83f31ef4ca9e. Topología propuesta, no prueba de transporte operativo. Eventos por nodo dashboard/data/god-mode-events/<node>.json: id, order_id, edge_id, timestamp UTC, state, evidence. Animar solo eventos observados. Propuesta de polling con ETag, no tiempo real garantizado; no credenciales en cliente. Agenda debe preservar configuración visual y consumir datos sin modificar conexiones.
## Validación pendiente
Confirmar mediante lectura real de automatizaciones que GOD-TEST-001 está solo en ANALIZER; comprobar eventos received/completed y arista orders:analyzer:order. No declarar éxito sin evidencia. Validar CHOA/CHOCOR y después extender telemetría. Las cuatro automatizaciones sí fueron verificadas con el marcador GOD MODE v1.0. No cambiar Agenda ni frecuencias sin autorización.
## Continuación
Leer MODULE-RESPONSIBILITIES.md y CONTRACT.md en docs/fm1-practice/fm1-practice/knowledge-base. Contrastar registros reales y estado CI. Mantener nombre histórico en prompts hasta migración explícita y compatible. Este documento es traspaso de contexto, no certificación de implantación integral.
