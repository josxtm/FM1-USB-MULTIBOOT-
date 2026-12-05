# Mantenimiento permanente de la base central

Aplicación local de [FM1 DOCUMENTATION STANDARD v1.0](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/main/FM1-DOCUMENTATION-STANDARD.md), sección 7. El conocimiento se mantiene durante todo el ciclo de vida de MWAVE-FM1, mediante tareas y workflows existentes. No es un módulo nuevo.

## Procedimiento operativo

| Paso | Actuación | Evidencia |
|---|---|---|
| Recuperar | Leer README, [CONTRACT v2](CONTRACT.md), lotes y auditoría/índices del SHA pertinente; consultar registro y PR del módulo. | Revisión y referencias efectivamente consultadas. |
| Detectar | Comparar cambios con funciones, versiones, incidencias, referencias, pruebas y destinos ya registrados. | Hallazgo nuevo, discrepancia, laguna o no-op razonado. |
| Mantener | Responsable actualiza su fuente canónica; Radar/Knowledge contrastan fuentes; CHOA revisa hallazgos; CHOCOR deriva dependencias reales. | PR, diff, fuente y evidencia. |
| Compartir | Aportar solo conocimiento reutilizable no duplicado en un lote válido, o referencia canónica en documento/informe cuando no corresponde al índice. | Lote y blob/revisión, destino, verificación; o no aplica. |
| Validar | Revisar enlaces, consistencia y alcance; si cambia un lote, utilizar sincronizador/auditoría existentes. | CI correspondiente, validación documental y limitaciones, no una prueba física inferida. |
| Registrar | Guardar resultado en el informe habitual del propietario, con referencia y próximo criterio. | Cambio real, no-op, pendiente o bloqueo. |

## Separación de información

- Lotes: conocimiento reutilizable conforme a CONTRACT v2; no reescribir originales, no introducir destinos no autorizados.
- Índices: salida generada y separada de cada consumidor; no editar manualmente ni equiparar recepción con integración.
- Documentos de producto: fuente canónica en rama propia; enlazar desde base sin copiar íntegramente manual, historial o logs.
- Evidencias: distinguir documento, código, fixture, emulador y físico. Conservar intentos fallidos y enlazar corrección. No publicar secretos, ZIP maestro o material protegido.
- Coordinación: usar registros existentes solo si existe dependencia real; no producir telemetría para simular una revisión documental.

## Revisión transversal incremental

La tarea de mejora transversal comprueba la vigencia del estándar en cada ciclo ordinario; revisa al menos un nodo o carencia prioritaria que pueda inspeccionar, tomando como punto de partida la última revisión comprobada. No rehacer auditorías sin cambio de evidencia; continuar con otro nodo cuando el primero esté bloqueado. Registrar faltas de acceso, referencias rotas, divergencias, duplicidad y documentación sin evidencia en su informe habitual. El responsable técnico conserva las correcciones de producto. No reactivar tareas pausadas ni detener la revisión documental al terminar una fase técnica.

## Bloque de evidencia para el informe existente

~~~markdown
Nodo / fecha UTC:
Revisión y referencias comprobadas:
Resultado: actualizado | sin cambios justificado | pendiente | bloqueado
Cambios documentales y evidencia:
Conocimiento reutilizable: lote/ref o no aplica (motivo)
Limitaciones y siguiente prioridad:
~~~

No crear un historial paralelo, ni generar commits por cada no-op; conservar los informes ordinarios y persistir hallazgos relevantes en la fuente que corresponda. Si no se puede recuperar un resultado, marcar NO ACREDITADO. Una declaración de implantación no prueba el siguiente ciclo programado.

[Responsabilidades](MODULE-RESPONSIBILITIES.md) · [Instrucciones locales](AGENTS.md) · [Base central](README.md).

## Directiva lingüística transversal (orden del propietario, 2026-12-04)

Fuentes originales en cualquier idioma; documentación elaborada y consultable en castellano. Inglés solo como excepción provisional justificada. Traducir sin alterar identificadores técnicos, evidencia ni claves del contrato. Knowledge comprueba la traducción antes de distribuir conocimiento; CHOA registra excepciones y CHOCOR comunica a responsables por los canales existentes. Todos los módulos consumidores y colaboradores deben leer esta directiva durante sus ejecuciones autorizadas. No reactivar pausados ni modificar permisos o frecuencias; no simular recepciones. Véanse [PR transversal #126](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/126) y [auditoría Radar](radar/YOUTUBE-DOCUMENTATION-AUDIT-2026-12-04.md).
