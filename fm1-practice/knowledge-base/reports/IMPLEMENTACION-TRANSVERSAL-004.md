# MWAVE-FM1 — implementación transversal, informe 004
Fecha: 2026-11-30.

## CHOCOR
PR #77 fusionada en 7c70100c13db2f256f4085a966ec733d86d11091. CI 46528932720 y 46528932770 satisfactorios. La cola es consultiva y no concede autorización. Pendientes: coordinación operativa, concurrencia, reintentos y cierre con evidencia.

## Base central — primer incremento
- Nuevo cho/index_fingerprints.py: huella SHA-256 de bytes y JSON canónico completo, metadatos y secciones de cada índice.
- El sincronizador emite index-fingerprints.json únicamente después de sus comprobaciones completas sin errores. Se conserva el formato y el contenido de índices, contrato y ZIP.
- compare_indexes permite distinguir índices añadidos, eliminados, modificados y sin cambios, y localizar secciones afectadas. Una variación de conflictos o metadatos también exige revisión.
- Cinco nuevas pruebas: formato, contenido, conflictos/metadatos, preservación de archivos y estados de comparación.

## Criterio de aceptación y límites
CI verde, informe presente en artefacto y comparación de dos índices reales verificados por commit. Los consumidores deben verificar los bytes y procedencia, y conservar la última huella importada antes de omitir trabajo. Una comparación favorable no certifica que PRACTICE o ANALIZER ya consuman el manifiesto. No se altera el empaquetado privado ni se omite una auditoría. Pendiente integrar consumo incremental, línea base confiable, conflictos y medir ahorro real. Mantener Agenda, WIFI y SCREEN fuera de cambios durante esta fase.
