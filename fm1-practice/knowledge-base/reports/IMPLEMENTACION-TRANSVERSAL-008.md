# MWAVE-FM1 — implementación transversal, informe 008
Fecha: 2026-11-30.

## Knowledge Radar
PR #81 fusionada en 7cfbc3345d730b495f54ea8dc08efdd1fb959b12. CI 46530924167 y 46530922946 satisfactorios. Pendiente adopción efectiva, caché remota con caducidad y clasificación musical.

## Emulator / QA
- emulator_qa.py verifica huellas de bytes del catálogo, índice y motor de pruebas, además de timeout, antes de reanudar.
- Conserva únicamente observaciones históricas del mismo plan; exige identidad, versión, URL, fecha y ausencia de certificación física o musical. Rechaza duplicados o informes sin huellas.
- Evita abrir navegador si la selección no necesita nuevas observaciones; reintenta errores y arranques no confirmados en el lote seleccionado. --retest permite regresión explícita.
- Informa número de sondeos nuevos, reutilizados en selección y observaciones históricas; conserva la fecha de cada resultado.
- Seis pruebas nuevas sobre reanudación, cambios de entrada, fallos e identidades. Sin ampliar permisos ni tocar hardware.

## Pendientes
CI, ensayo de repetición con artefacto real, validación de procedencia del informe por el consumidor y medición de tiempo ahorrado. Las huellas locales no fijan las páginas remotas o la versión del navegador. La reutilización acredita una observación histórica, no vigencia actual ni reproducción musical. Los informes antiguos requieren nuevo lote. No se altera la selección diaria del catálogo ni se ejecutan ensayos físicos.
ANALIZER #80 sigue abierta sin CI PR devuelto por la consulta. Agenda permanece intacta hasta validación operativa de AUTO-RESOLVED; WIFI y SCREEN pausados.
