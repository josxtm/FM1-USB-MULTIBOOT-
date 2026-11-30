# MWAVE-FM1 — implementación transversal, informe 007
Fecha: 2026-11-30.

## ANALIZER
PR #80 abierta, fusionable según GitHub, pero no se obtuvo ninguna ejecución PR asociada al SHA e4f3956b954a689e202c68835c2ed7722fcc31c8 en la consulta realizada. No se fusiona hasta comprobar CI. Continuar con Knowledge Radar en rama independiente.

## Knowledge Radar — primer incremento
- cho/source_inventory.py genera un inventario de referencias HTTP(S) de registros históricos validados, incluidos candidatos alternativos de conflictos, con nombre, versión, destino, fecha de lote, origen y huellas SHA-256.
- sync_audit.py publica radar-source-inventory.json si la auditoría documental no presenta errores.
- radar_lookup.py permite buscar offline por URL exacta o nombre normalizado de firmware.
- Seis pruebas nuevas para coincidencia exacta, versiones, referencias no públicas, determinismo, cambios y ausencia de consulta.

Uso desde raíz, tras obtener un artefacto validado de una revisión fijada:
```sh
python3 fm1-practice/knowledge-base/radar_lookup.py dist/radar-source-inventory.json --name SQ-80
```

La fecha es la del lote documental, no una confirmación reciente de la web. Las huellas identifican registros, no páginas remotas. Un candidato no prueba equivalencia de afirmación, versión o fiabilidad. Reutilizar únicamente tras contrastar el objetivo y la evidencia; si hace falta nueva comprobación, registrar la novedad en lote inmutable. El script no descarga páginas o firmware, no altera catálogo y no certifica clasificación musical.

Pendientes: CI, adopción por Radar y Knowledge, caché de comprobaciones externas con caducidad y evidencias, clasificación musical por capacidades, prueba SQ-80 y métricas de reutilización. Mantener el único refresco diario del catálogo y las pausas de WIFI y SCREEN. Agenda intacta.
