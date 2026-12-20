# Reproducción sin ejecutar producto

1. Recuperar cada commit fijado en result.json y extraer solo su directorio. Ejecutar `sha256sum -c SHA256SUMS` en la raíz correspondiente y cotejar su manifiesto contra el hash registrado.
2. Recuperar independientemente los ZIP de Biblioteca y Dropbox. Comprobar `wc -c`, `sha256sum`, `unzip -tq` en ambos ejemplares y `cmp` entre ellos.
3. Desde el interior de cada ZIP, verificar el manifiesto sin ejecutar ningún componente. En F05 comparar el manifiesto del ZIP con el commit técnico anterior; CUSTODY.md solo pertenece a la revisión definitiva.
4. Leer los resultados fijados por el manifiesto: F05 `evidence/results.json` y `evidence/execution.log` (cada `log_sha256` corresponde a `evidence/<case>.log`); F06 `test-normal.log` y `test-optimized.log`; F07 `normal.log` y `optimized.log`. No ejecutar baterías para reproducir esta auditoría.
5. Validar los registros incrementales con una nueva lectura de los bytes. Localizadores e identificadores quedan en el registro privado.

Resultados y recuentos en result.json. Ninguna evidencia pública contiene URLs de descarga de los almacenes.
