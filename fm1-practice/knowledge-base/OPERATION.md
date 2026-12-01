# Operación y validación de la base central

## Consumir conocimiento existente

1. Recuperar revisión exacta de `docs/fm1-practice`, [README](README.md), [CONTRACT](CONTRACT.md), lotes pertinentes e informes de auditoría.
2. Obtener artefacto de [Knowledge Synchronizer](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/workflows/fm1-practice-knowledge.yml) correspondiente a revisión comprobada. Verificar identidad, digest y procedencia antes de usarlo; no considerar el digest de Actions como hash del HTML o ZIP interno.
3. Elegir índice por destino (PRACTICE o ANALIZER), comprobar huella canónica completa, conflictos y estado de integración. Si no cambia, evitar importación redundante. No usar hashes parciales para autorizar omisiones.
4. Si el artefacto falta o caducó, regenerar desde una revisión fijada con referencias disponibles. Registrar limitación si no se puede recuperar. No usar datos de otra revisión sin indicarlo.

## Aportar cambios

Consultar identidades y fuentes existentes. Preparar un lote nuevo no duplicado conforme al contrato, con módulo, destinos, evidencia, verificación y límites. No reescribir originales. Los cambios exclusivamente documentales permanecen en Markdown; no generan lotes o telemetría artificial. Abrir PR trazable a la rama propia y respetar protecciones.

## Comprobación reproducible

En copia local autorizada, desde raíz, con Python 3 (CI usa 3.12), Git y las referencias fijadas disponibles:

~~~sh
python3 fm1-practice/knowledge-base/sync_audit.py --out /tmp/fm1-kb-check --validate-only
python3 -m unittest discover -s fm1-practice/knowledge-base -v
python3 fm1-practice/knowledge-base/build.py --out /tmp/fm1-kb-check --version doc-check
git ls-remote --heads origin > /tmp/fm1-branches.txt
python3 fm1-practice/knowledge-base/sync_audit.py --out /tmp/fm1-kb-check --version doc-check --branches /tmp/fm1-branches.txt
~~~

Antes de ejecutar, recuperar los commits requeridos por el registro y las referencias de investigación, como hace el workflow. Las pruebas que requieren Playwright usan la dependencia fijada en CI. El comando de auditoría puede requerir referencias de integración accesibles. Utilizar directorio de salida nuevo; esta guía no ordena generar un artefacto nuevo para documentar.

El workflow real valida registros, ejecuta tests, construye índices y paquete, genera cobertura, recupera baseline opcional CHOA, audita y verifica órdenes/paquetes observados. `--previous-handoff` acepta una línea base comprobada; si no existe, el informe completo sigue siendo válido como auditoría actual, no como delta acreditado.

## Interpretar resultados

- PASS de CI no implica ausencia de avisos; REVIEW_REQUIRED con cero errores permite revisión posterior.
- Los errores de contrato, índice o paquete producen fallo; consultar el mensaje real y conservar historial.
- Las discrepancias de contenido, registros sin destino y dependencias se revisan con CHOA/CHOCOR, sin modificar código por documentación.
- Pruebas unitarias, fixtures, navegador y física son niveles distintos. No atribuir pruebas omitidas o resultados de otros productos.
- El sincronizador no publica código ni instala firmwares. No recuperar ni subir maestros privados, secretos o material protegido.

[Historial y artefactos](HISTORY.md) · [Incidencias](KNOWN_ISSUES.md) · [Mantenimiento permanente](DOCUMENTATION-MAINTENANCE.md).
