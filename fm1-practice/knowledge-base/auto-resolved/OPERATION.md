# Arquitectura y operación de AUTO-RESOLVED

~~~mermaid
flowchart LR
  L[Plan local autorizado] --> N[Nodo existente]
  O[Orden integrada admisible] --> N
  N --> E[Evidencia de resultado]
  E --> S[Estado propio / lote / PR]
  S --> V[Observador de lectura]
  A[CHOA] --> C[CHOCOR]
  C -. dependencia real .-> N
~~~

Relaciones lógicas, no telemetría ni despacho automático.

| Elemento | Función |
|---|---|
| [Guion maestro](../AUTO-RESOLVED.md) | Autoridad, ciclo local, incorporación y criterios. |
| orders/ | Órdenes inmutables por ID y destinatario. |
| accepted/ y handoffs/ | Asignación aceptada y evidencia fijada del intercambio CHOA. |
| [auto_resolved.py](../auto_resolved.py) | Lectura, validación de rutas, órdenes, acuses, entregas y recuperación. |
| Rama fm1-dashboard-status | Topología y estado por nodo; observaciones con referencias. |
| Artefacto del sincronizador | auto-resolved.json, handoff, auditoría y demás evidencias. |

## Procedimiento
Recuperar revisión exacta y estado propio; verificar admisibilidad y dependencias. Continuar el trabajo local aunque no haya órdenes. Ante fallo, aplicar como máximo la alternativa o reintento seguro acotado por el guion. No repetir escritura o efecto incierto; buscar evidencia previa. Registrar solo hechos observados y conservar campos ajenos e historial.

Una orden disponible no acredita recepción ni finalización. Los estados de trabajo derivados de v1.2 (process, await_review, hold, recover_receipt, closed) se interpretan según guion y evidencia; recuperar un acuse no significa ejecutar otra vez. Una recepción de datos no implica integración privada. Una tarea CHOCOR conserva su estado independiente.

## Comprobación reproducible
Desde copia Git autorizada con referencias fijadas disponibles:
~~~sh
git fetch --no-tags origin refs/heads/fm1-dashboard-status
python3 fm1-practice/knowledge-base/auto_resolved.py --ref FETCH_HEAD
python3 -m unittest discover -s fm1-practice/knowledge-base -p test_auto_resolved.py -v
~~~
El lector es de solo lectura respecto al repositorio de estado. El CLI admite filtro --node y --work para el receptor; consultar guion y código antes de usarlo. No crear órdenes, modificar permisos o ejecutar pruebas físicas para documentar.

## Incorporación y certificación
Mantener registro por nodo en su informe habitual: autorización, versión/revisión, mecanismo local, pruebas, caso sin orden, alternativa segura, idempotencia, modalidad y resultado. Distinguir preparado/pausado, implantado pendiente, validado en ensayo controlado y certificado en funcionamiento ordinario. La validación común no certifica automáticamente todos los nodos.

[Historial](HISTORY.md) · [Incidencias](KNOWN_ISSUES.md).
