# MWAVE-FM1 — implementación transversal, informe 006
Fecha: 2026-11-30.

## PRACTICE
PR #79 fusionada en eb6b0f990d3bf4069b257a9067503c664e5d8cc2; CI 46529643076 y 46529642964 correctos. Pendiente adopción en producción privada.

## ANALIZER
- Importador documental: verifica opcionalmente los hashes de bytes y JSON canónico del manifiesto index-fingerprints.json previamente autenticado por el consumidor; mantiene validación completa de esquema, destino y conflictos.
- Si la proyección exacta coincide con el archivo local, no lo reescribe. Si cambia, escribe en un temporal del mismo directorio y sustituye atómicamente. Un error anterior a la sustitución conserva la versión previa.
- Cinco nuevas pruebas: repetición sin escritura, entrada inválida, recuperación de salida alterada, manifiesto, fallo de sustitución.
- CI repite el importador con el índice real y exige estado unchanged.
- RX ONLY y prohibición de acreditar prueba física o habilitar TX desde conocimiento documental intactos.

Uso: python3 tools/import_practice_knowledge.py /ruta/analyzer-index.json /ruta/documentary.json --manifest /ruta/index-fingerprints.json (ambos archivos de una revisión validada y fijada; el hash no autentica por sí mismo la procedencia).

## Pendientes
CI, integración en rama del producto, persistencia Android real, contrato ANALIZER→SCREEN y prueba en emulador/APK. Se evita la escritura redundante, no se elimina la proyección ni se mide todavía ahorro de CPU. No garantiza exclusión entre escritores concurrentes de índices diferentes; usar un único productor por ruta. Sin modificaciones de SCREEN, WIFI, Agenda, firmware, bootloader o hardware.
