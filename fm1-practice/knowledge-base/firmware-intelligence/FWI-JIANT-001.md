# FWI-JIANT-001 — Admisión de fuentes y verificación binaria JIANT FM
Fecha: 2026-12-15. Revisión de fuentes públicas y artefactos originales del autor. No es una prueba de emulación ni autorización de instalación física.

## Identidad de publicación
Repositorio https://github.com/juanjiant-bit/JIANT (GPL-3.0-only según README; respetar avisos de componentes). El mecanismo oficial web/STABLE (blob fdc3d9e45b3d649f53dc759e15d8ba85ca47d005) y web/CLASSIC (blob db43acfcc5d460ea1a9fd987a861893455373d0f) selecciona commits de fuente, no tags de release convencionales. Verificado el #define FELUCCA_VERSION en firmware/src/felucca.c de cada commit. Manifest web/PUBLIC_RELEASE.json blob 06399c60b88b01fffbe653b1e8a6ca4e18424939 vincula V10.9.25 a su fuente, candidate_run_id y SHA de paquete.
| Versión | Commit autor | Run autor | Artifact original | Bytes FWSC | SHA-256 local FWSC |
|---|---|---|---|---:|---|
| V10.9.25 | 95390fc8375247c7be80c47cbb9ca76420f6a9b4 | 49331550268 | 16781960994 | 718080 | d3ace195d1a5333666f9bcf5603db638c84eaeacb5f0a676c9dc1010cac7442b |
| V10.9.20 | b03fa18011f4c11decd382a4f08c9661566ca93b | 49196819666 | 16711457327 | 718080 | b48249c0ce9fe881abf127bd7a0470fe73c337ad2c79ce48ef4b3d0145e5d396 |
| V10.9.07 | c1fb1571a3e45f51f63936446ad8ed27ab84171c | 48391843892 | 16331061060 | 718088 | e35838e3ff9cb1ca646c59191b208789b2e16239e1c2a8cfcd7cf66c3059e568 |
Los dos runs históricos corresponden al commit exacto y tienen conclusión success. Recuperados los ZIP completos del autor por el conector GitHub; tamaño, SHA-256 local y CRC ZIP verificados:
- 16781960994: 1418098 B, 94db94ad2bfedbd9c99ab667a67743ffe8c08a9b1b07d0ec6ae5881cbae19b69.
- 16711457327: 1419123 B, 239e724447f4061502b1a5cf07357feabf5f8391b0e13f27d1465524ef6eb1e3.
- 16331061060: 1422366 B, 5e63ef3e48739caa1cc50f652bd39ce4604ec08951b5b5ad090abda9821ccecf.
Todos coinciden con digest del proveedor. Miembro exacto build/felucca.fwsc. V10.9.25 coincide adicionalmente con el SHA-256 declarado en web/PUBLIC_RELEASE.json. Los históricos tienen fuente pública aprobada y artefactos de compilación verificados, pero falta comparar contra los bytes publicados en el instalador público; no equiparar ambos niveles de evidencia.

## Inspección interna sin ejecutar
Reimplementación de solo lectura de la estructura UFW descrita en web/fm1pkg.js del commit 95390fc (blob 82d35ce63e16c3a80769dadd32f234f02b33fa04). Retirar 20 bytes marcadores de cabecera (20 bloques de 48, 47 útiles), decodificar cabecera de 64 y entradas de 80 con LFSR inicial 0xffff, CRC16-CCITT inicial 0. Aplicar skew de 20 a dataOff, validar límites y CRC16 de cada segmento. Identidad FM-1_909 en los tres. 3/3 CRC cabecera, 3/3 CRC lista, 12/12 CRC segmentos. Comparación de bytes de segmentos tipo 200 y 201 con build/bt.bin y build/c2.bin del mismo ZIP: 6/6 coincidencias.
| Segmento | V10.9.25 | V10.9.20 | V10.9.07 |
|---|---:|---:|---:|
| flash.bin tipo 0 | 602112 | 602112 | 602112 |
| ota.bin tipo 100 | 8209 | 8209 | 8209 |
| bt.bin tipo 200 | 73696 | 73696 | 73572 |
| c2.bin tipo 201 | 32748 | 32748 | 32756 |
Alcance: CRC de contenedor y segmentos; no parser completo JLFS ni certificación de arranque, hardware, memoria, audio, BLE o CPU2.

## Puertas de adquisición y emulación
- V10.9.25: AUTHOR_ARTIFACT_HASH_VERIFIED + PUBLISHED_MANIFEST_MATCH. V10.9.20/V10.9.07: AUTHOR_ARTIFACT_HASH_VERIFIED, PUBLIC_SITE_BYTES_UNVERIFIED.
- Recuperación directa de firmware/versions.json, SHA256SUMS y SOURCE_COMMIT en el sitio público no accesible por herramienta web; DNS del entorno local bloqueado. Los manifiestos históricos no están en las ramas fuente examinadas (404). No inventar nombres de descarga. No modificar cola rev5 ni forzar un origen raw/release no compatible con el publicador Pages/artefactos.
- STORAGE-NOTICE-002: almacenamiento Drive de los tres FWSC extraídos aún NOT_EXECUTED; la acción de subida expone referencia de archivo de tipo string, no se ha acreditado entrada de archivo local materializado en este turno; conservar identificación y no fabricar referencias. No publicar los paquetes ni declarar WRITE_VERIFIED/VALIDATED_DUAL. Sin Rclone ni worker.
- Solicitud futura a EMULATOR LAB: perfil exacto FWSC, o adaptación HOST_WASM/HOST_NATIVE identificada por hash independiente, no extrapolar desde Felucca. Revisar carga de bt.bin/c2.bin, limitaciones del modo, y ejecutar fixture común solo tras admisión.

## Reconciliación STORAGE
Recibo de 15/12 recuperado autenticadamente junto con checkpoint y snapshot del Hub; SHA-256 local de los tres coincide con metadatos proveedor. Recibo rev5: QUEUE_VERIFIED, HUB_SNAPSHOT_VERIFIED, HUB_CACHE_VERIFIED, 6 VERIFIED_NEW y 6 VERIFIED_EXISTING, accepted 41, deferred 29, ok false por incidencia de cobertura v0.4. Checkpoint 41 intentos, todos VERIFIED_NEW (24) o VERIFIED_EXISTING (17); no nueva auditoría de todos los archivos. El ciclo terminó a las 06:53 Madrid según creación del recibo; no se acredita origen de disparo solo por horario. No se repitió consulta Hub.
