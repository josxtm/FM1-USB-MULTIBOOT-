# Migración a CHO v2

Los lotes de entrada conservan schema 1. Los índices conservan schema 1 y contract_version 2. Los nombres de los cuatro índices y el alias PRACTICE se mantienen. La proyección de los cinco lotes históricos conserva los registros, los estados y la procedencia. Cambian el orden o los detalles de los conflictos y su política de enrutamiento.

Los productores mantienen `limitations` como texto, `tutorials` como objeto y `catalogue` y `extra_leads` como listas. Los módulos y destinos nuevos se activan en los registros. Los nuevos autores deben declarar el origen de las pruebas físicas. El lote de Wi-Fi de la PR #40 usa el vocabulario histórico y se admite por SHA-256 exacto tras su incorporación a la rama de conocimiento.

La auditoría necesita los objetos Git de main y las investigaciones externas fijadas en el registro técnico. Una descarga superficial puede obtenerlos con `git fetch --no-tags --depth=1 origin <sha>` para cada referencia. Las ramas observadas se obtienen por separado. Cuando se fusione una actualización de inventario en main, actualiza el SHA mediante revisión.

Los consumidores que extraen el ZIP siguen encontrando índices, HTML y conflictos. En Actions descarga el artefacto con el nombre base del ZIP. Los informes ampliados de auditoría se distribuyen junto al ZIP.
