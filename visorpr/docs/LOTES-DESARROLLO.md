# Ejecución agrupada de VisorPR — 2026-12-01

Directiva: agilizar agrupando fases compatibles, sin confundir código implementado con validación. Complementa el plan aprobado v1.0; no cambia el alcance ni las puertas A01–A14.

| Lote | Trabajo agrupable | Puerta / dependencia |
|---|---|---|
| A (F2/F5) | Arranque en frío, rotación, IME, layout móvil, persistencia de notas/posiciones, pruebas Robolectric, rendimiento de captura | CI base verde; comparación v24 y pruebas físicas siguen separadas |
| B (F3/F4) | Autenticación de lector (contrato Device Flow), almacenamiento seguro, selector y normalización de PR/CI, adaptador de lectura FM1 con fixtures fijados por SHA | Directorio y entrega privada base verdes; GitHub App instalada y token real solo para prueba de cuenta; no esperar al token para desarrollar fixtures |
| C (F3/F5) | Serialización de Feedback, outbox durable, reintentos, recibos verificados, pruebas de privacidad y recuperación | Envío real deshabilitado hasta verificar repo privado, instalación separada y permiso write; no sustituir por repo público |
| D (F2/F5/F6 parcial) | Empaquetado de Alpha, firma persistente, checks, capturas comparables, pruebas de actualización | Hito instalable, CI verde y firma protegida; nunca almacenar clave privada en GitHub. Validación física por usuario |
| E (F4/F5/F6) | Relaciones con fuentes reales, paquetes, frescura, optimización, regresiones | Lectura real y evidencia, no tráfico ficticio; mediciones de rendimiento y pruebas físicas |
| F (F7) | Release final, documentación y artefactos trazables | A01–A14 con evidencias o limitaciones aceptadas; sin cierre prematuro |

Reglas: agrupar por dependencia y riesgo, no por número de fases; elegir al menos una tarea independiente si falta autorización o dato. Un CI rápido por lote de código; correcciones del CI antes de la siguiente integración dependiente. Documentación sin nuevo build. No generar APK por cada commit. Estado de cada ticket: pendiente, implementado, CI verificado, prueba física pendiente/validada, bloqueado con causa. No contabilizar pruebas de fixtures como conexión real. El agente de desarrollo no obtiene permisos nuevos por esta directiva.

Estado al registrar: CI #46573790107 del commit cc27ffe observado in_progress; no se publica código adicional que lo cancele. Repo de feedback propuesto 404 en el ciclo previo. Baseline Agenda v24 recuperado. Priorizar B/C offline y A de forma independiente tras confirmar CI; evitar duplicar trabajo concurrente.
