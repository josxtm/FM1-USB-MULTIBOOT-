# USB-STORAGE-DJOS-CLOSE-057 · Dictamen de integridad y custodia

2026-12-20 · **GO documental y de custodia. VALIDATED_DUAL para los tres originales.** No autoriza activación ni ensayos fuera del alcance ya aprobado.

| Entrega | Revisión publicada | Huellas Git | Huellas ZIP | Pruebas originales contrastadas | Biblioteca / Dropbox |
|---|---|---:|---:|---|---|
| F05 | `6ba3a771ec1cccafced837a8f4b4b0d182cd650a` | 42/42 | 41/41 | 34/34 | SHA-256, CRC y comparación binaria PASS |
| F06 | `2e614524ef87e8b5d5b3b04028709887453c0777` | 6/6 | 6/6 | 19/19 normal y 19/19 -O | SHA-256, CRC y comparación binaria PASS |
| F07 | `1d51fd5a5bf1b2c48a0b04b1d0fe931baacfa533` | 29/29 | 29/29 | 10/10 normal y 10/10 -O | SHA-256, CRC y comparación binaria PASS |

**Pruebas propias de esta auditoría:** descarga de las tres revisiones fijadas; recalculado de todos los archivos cubiertos por SHA256SUMS; comprobación de cada ZIP por tamaño, SHA-256 global, CRC y manifiesto interno; dos copias por ZIP comparadas por bytes. El recuento de pruebas funcionales no es el recuento de hashes. No se repitió ninguna batería.

- **F05:** se cotejaron 34 casos distintos, 34/34 hashes de log, medio original invariante en todos y destino invariante en las 25 denegaciones. Se registran tres controles de aislamiento/límites y seis operaciones admitidas. El ZIP r1 es la edición técnica `1ee960137b35cd6f547a1fa77c8a08b57535a201`; su manifiesto coincide byte a byte con dicha revisión. El commit definitivo añade `CUSTODY.md` y actualiza `SHA256SUMS`; los otros 41 archivos coinciden byte a byte. No se sustituyó el ZIP.
- **F06 y F07:** los ZIP completos coinciden con sus directorios de Git, incluidos manifiestos. Los logs normales y optimizados registran los mismos recuentos por fase.

## Custodia CENTRAL ARCHIVE v1.4
- **F05** · `FM1-USB-STORAGE-CJAV-F05-001-r1.zip` · 41208 bytes · SHA-256 `b812fe050b355efd2d499ffb9ed4f824715ff0216040f6308d7c76d9cecac0a4`.
- **F06** · `FM1-USB-STORAGE-DJAV-F06-001-r1.zip` · 13165 bytes · SHA-256 `8ee63dc23a2cb460ceba0c058a2a8dc8eb1dca5e7ed4b3604d27b6b91ea199de`.
- **F07** · `FM1-USB-STORAGE-F07-DJOS-001-v1.0.zip` · 22790 bytes · SHA-256 `3e4c38d856cda725b045907b1bfe0ca1fd03e20289016cddb5ad6e8d09a3d8a7`.

Se reaprovecharon las copias Dropbox de F05/F06 y la de Biblioteca de F07. Se depositaron los originales F05/F06 en Biblioteca y F07 en Dropbox, sin sobrescribir. La anterior incidencia HTTP 403 de F05 no se reprodujo al recuperar el original por el conector. Se releyeron las tres copias de Biblioteca y la nueva copia Dropbox; las dos de Dropbox ya existentes se verificaron al recuperar los originales en esta auditoría. Registro incremental conjunto en Biblioteca y entrada incremental F07 en Dropbox releídos por bytes; las entradas históricas Dropbox de F05/F06 se conservaron. No se publican rutas, identificadores de almacenes ni archivos privados.

## Límites
Esta auditoría verifica lo publicado y lo depositado; no vuelve a validar el hardware, la durabilidad física ni la ejecución de firmware original. No reabre F04, no cambia F07 ni reevalúa la reconciliación técnica, no modifica código funcional ni main y no fusiona. Aceptación documental de partida: [issue #263](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/263#issuecomment-7890975914). Sin bloqueos de integridad o custodia pendientes en este alcance.
