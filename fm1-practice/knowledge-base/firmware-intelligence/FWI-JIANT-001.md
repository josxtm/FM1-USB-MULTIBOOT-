# FWI-JIANT-001 — Admisión de fuentes y verificación binaria JIANT FM
Fecha: 2026-12-15. Revisión de fuentes públicas y artefactos originales del autor. No es una prueba de emulación ni autorización de instalación física.

## Identidad de publicación
Repositorio https://github.com/juanjiant-bit/JIANT (GPL-3.0-only según README; respetar avisos de componentes). El mecanismo oficial web/STABLE (blob fdc3d9e45b3d649f53dc759e15d8ba85ca47d005) y web/CLASSIC (blob db43acfcc5d460ea1a9fd987a861893455373d0f) selecciona commits de fuente, no tags de release convencionales. Verificado el #define FELUCCA_VERSION en firmware/src/felucca.c de cada commit. Manifest web/PUBLIC_RELEASE.json blob 06399c60b88b01fffbe653b1e8a6ca4e18424939 vincula V10.9.25 a su fuente, candidate_run_id y SHA de paquete.
| Versión | Commit autor | Run autor | Artifact original | Bytes FWSC | SHA-256 local FWSC del candidato de compilación |
|---|---|---|---|---:|---|
| V10.9.25 | 95390fc8375247c7be80c47cbb9ca76420f6a9b4 | 49331550268 | 16781960994 | 718080 | d3ace195d1a5333666f9bcf5603db638c84eaeacb5f0a676c9dc1010cac7442b |
| V10.9.20 | b03fa18011f4c11decd382a4f08c9661566ca93b | 49196819666 | 16711457327 | 718080 | b48249c0ce9fe881abf127bd7a0470fe73c337ad2c79ce48ef4b3d0145e5d396 |
| V10.9.07 | c1fb1571a3e45f51f63936446ad8ed27ab84171c | 48391843892 | 16331061060 | 718088 | e35838e3ff9cb1ca646c59191b208789b2e16239e1c2a8cfcd7cf66c3059e568 |
Los dos runs históricos corresponden al commit exacto y tienen conclusión success. Recuperados los ZIP completos del autor por el conector GitHub; tamaño, SHA-256 local y CRC ZIP verificados:
- 16781960994: 1418098 B, 94db94ad2bfedbd9c99ab667a67743ffe8c08a9b1b07d0ec6ae5881cbae19b69.
- 16711457327: 1419123 B, 239e724447f4061502b1a5cf07357feabf5f8391b0e13f27d1465524ef6eb1e3.
- 16331061060: 1422366 B, 5e63ef3e48739caa1cc50f652bd39ce4604ec08951b5b5ad090abda9821ccecf.
Todos coinciden con digest del proveedor. Miembro exacto build/felucca.fwsc. V10.9.25 coincide adicionalmente con el SHA-256 declarado en web/PUBLIC_RELEASE.json. La comparación posterior de los históricos con los bytes publicados se documenta abajo. No equiparar artefactos de compilación y publicación.

## Inspección interna sin ejecutar
Reimplementación de solo lectura de la estructura UFW descrita en web/fm1pkg.js del commit 95390fc (blob 82d35ce63e16c3a80769dadd32f234f02b33fa04). Retirar 20 bytes marcadores de cabecera (20 bloques de 48, 47 útiles), decodificar cabecera de 64 y entradas de 80 con LFSR inicial 0xffff, CRC16-CCITT inicial 0. Aplicar skew de 20 a dataOff, validar límites y CRC16 de cada segmento. Identidad FM-1_909 en los tres. 3/3 CRC cabecera, 3/3 CRC lista, 12/12 CRC segmentos. Comparación de bytes de segmentos tipo 200 y 201 con build/bt.bin y build/c2.bin del mismo ZIP: 6/6 coincidencias.
| Segmento | V10.9.25 | V10.9.20 | V10.9.07 |
|---|---:|---:|---:|
| flash.bin tipo 0 | 602112 | 602112 | 602112 |
| ota.bin tipo 100 | 8209 | 8209 | 8209 |
| bt.bin tipo 200 | 73696 | 73696 | 73572 |
| c2.bin tipo 201 | 32748 | 32748 | 32756 |
Alcance: CRC de contenedor y segmentos; no parser completo JLFS ni certificación de arranque, hardware, memoria, audio, BLE o CPU2.

## Reconciliación con los originales publicados — PASS 3/3 por identidad
El run público del autor [49326315419](https://github.com/juanjiant-bit/JIANT/actions/runs/49326315419) registra build 151783000069 y deploy 151783738392 con success. Se descargó íntegramente su artefacto github-pages 16775030836 (239736952 B), SHA-256 local 5042b98ba70540764036e21ef94595ef583eba0ff5ba6d43255e1822e926a69d, igual al digest del proveedor. Contiene artifact.tar; se leyeron los miembros exactos firmware/versions.json, firmware/SHA256SUMS, firmware/SOURCE_COMMIT y ambos originales históricos. El SOURCE_COMMIT publicado es b03fa18011f4c11decd382a4f08c9661566ca93b. Los hashes de ambos FWSC coinciden con el SHA256SUMS del artefacto y el log del job 151783000069. La descarga directa Pages sigue bloqueada en el entorno, pero esta recuperación del artefacto de sitio autoritativo sí funcionó.

| Versión | Original seleccionado | Bytes | SHA-256 de admisión |
|---|---|---:|---|
| V10.9.25 | build/felucca.fwsc (artifact 16781960994; coincide con PUBLIC_RELEASE.json) | 718080 | d3ace195d1a5333666f9bcf5603db638c84eaeacb5f0a676c9dc1010cac7442b |
| V10.9.20 | firmware/felucca-V10.9.20.fwsc (artifact 16775030836) | 718080 | b48249c0ce9fe881abf127bd7a0470fe73c337ad2c79ce48ef4b3d0145e5d396 |
| V10.9.07 | firmware/felucca-V10.9.07-c1fb157.fwsc (artifact 16775030836) | 718088 | 1f7cad84b240452de99f74b298ac104974e96aaa777cddbba6f8764e5b66cb6f |

V10.9.20 publicado es idéntico al candidato. V10.9.07 publicado y candidato tienen igual longitud pero 16 bytes distintos: CRC de cabecera/lista y los cuatro segmentos PASS en ambos; segmentos ota.bin, bt.bin y c2.bin idénticos entre ellos; flash.bin difiere. El candidato e35838e3ff9cb1ca646c59191b208789b2e16239e1c2a8cfcd7cf66c3059e568 NO debe admitirse como original público V10.9.07. No afirmar la causa de la diferencia. Los tres seleccionados conservan FM-1_909 y los cuatro segmentos, con 3/3 CRC cabecera, 3/3 CRC lista y 12/12 CRC segmentos. V10.9.25 se valida frente al manifiesto de publicación, no mediante descarga directa del sitio actual. V10.9.20/V10.9.07: PUBLIC_SITE_ARTIFACT_HASH_VERIFIED. Separar del estado Drive y pruebas de emulación.

## Puertas de adquisición y emulación
- Tres originales seleccionados y recuperados localmente. No modificar cola rev5 ni forzar un origen raw/release no compatible con el publicador Pages/artefactos. No sustituir por candidatos de igual versión sin hash coincidente.
- STORAGE-NOTICE-002: almacenamiento Drive de los tres FWSC extraídos aún NOT_EXECUTED; la acción de subida expone referencia de archivo de tipo string, no se ha acreditado entrada de archivo local materializado en este turno; conservar identificación y no fabricar referencias. No publicar los paquetes ni declarar WRITE_VERIFIED/VALIDATED_DUAL. Sin Rclone ni worker.
- Solicitud futura a EMULATOR LAB: perfil exacto FWSC, o adaptación HOST_WASM/HOST_NATIVE identificada por hash independiente, no extrapolar desde Felucca. Revisar carga de bt.bin/c2.bin, limitaciones del modo, y ejecutar fixture común solo tras admisión.

## Reconciliación STORAGE
Recibo de 15/12 recuperado autenticadamente junto con checkpoint y snapshot del Hub; SHA-256 local de los tres coincide con metadatos proveedor. Recibo rev5: QUEUE_VERIFIED, HUB_SNAPSHOT_VERIFIED, HUB_CACHE_VERIFIED, 6 VERIFIED_NEW y 6 VERIFIED_EXISTING, accepted 41, deferred 29, ok false por incidencia de cobertura v0.4. Checkpoint 41 intentos, todos VERIFIED_NEW (24) o VERIFIED_EXISTING (17); no nueva auditoría de todos los archivos. El ciclo terminó a las 06:53 Madrid según creación del recibo; no se acredita origen de disparo solo por horario. No se repitió consulta Hub.

## Continuidad — lote de incorporación y preadmisión WASM (15/12/2026)
Relectura local de tres originales seleccionados: 3/3 tamaño/SHA-256, 3/3 identidad FM-1_909, cabecera/lista 6/6 CRC y 12/12 segmentos CRC. Lote local de transferencia 2055713 B, SHA-256 70f3e73383a2adbc121ad51a74542bfe83bfcdc2c1254a6716a1572e36c1fef6; ZIP CRC y relectura de 3/3 originales correctos. No se publica el lote ni su ubicación privada. Cuenta designada y destino 01-ORIGINALS acreditados mediante perfil/metadatos; no existe familia JIANT en la lectura actual. Herramienta upload_file solo anuncia referencia string, sin entrada local materializada acreditada: BLOCKED_ACCESS para escritura; no se construye URI ni se crean carpetas vacías. Sin WRITE_VERIFIED, sin incremento de 41 a 44 en el almacén, sin alta del recibo en índice privado. Lectura directa de manifests Pages por web sigue inaccesible. Sin cambios Apps Script, cola, permisos ni automatización.

### Motores de referencia del autor, NO admitidos
Se recuperaron del ZIP de sitio público artifact 16775030836 (run 49326315419) los siguientes miembros. Los tres hashes/tamaños locales coinciden con site-manifest.json del artefacto (SHA 1dd81b20e97a69a8408d9a06d1760a66c32dc8c2018425f82dc3a9516b8b3ea4).
| Motor | Bytes | SHA-256 | Identidad fuente |
|---|---:|---|---|
| emu-v/b03fa18/felucca.wasm | 1277886 | e17c0563f9321cd457ed6404ce78e64c29c0395239e421395b94a6d68ed3eea0 | V10.9.20, ruta por commit |
| emu-v/c1fb157/felucca.wasm | 1282880 | 1ff2100fd135d6a7355c1164d4f5e722a776cc913954ee22076b6e01b3f9bbf2 | V10.9.07, ruta por commit |
| emu/felucca.wasm | 1281420 | 3f12ab5d367f06386e47cba533c15e662b721bd471ec25ccc18ab9ef9cab1aa6 | SOURCE_COMMIT b03fa18011f4c11decd382a4f08c9661566ca93b; motor distinto al versionado |
No sustituir unos por otros aunque la fuente nominal coincida. El motor actual V10.9.25 esperado según PUBLIC_RELEASE.json es cbb6f0af4a834a7b813cb2feee8a414ec857bbe887c342c3353dbbd72f111dfd: no se recuperó ese hash. Artefacto candidato actual no contiene WASM.
3/3 WebAssembly.Module compilados con Node, sin instanciar ni invocar exports, 0 imports en cada uno. Exportan web_boot, web_screen, web_render, web_out_l/r, web_buttons, web_keys, web_enc, web_midi, web_midi_tap/take, web_nor, web_nor_size, web_seed, web_version, web_sample_rate y funciones SysEx/editor; nombres no certifican semántica, formato, tamaño ni capacidades. El worker central fijado ec7ea14f3c18e4c8ec4b75cd1da2f06454b3bbee (wasm_worker.mjs) solo admite workbench-v14, sloop-wasm y felucca-wasm en HOST_WASM; no se admite JIANT bajo un nombre prestado. #258 confirma ejecución de perfiles originales, no nueva admisión. Solicitar a Emulator/QA análisis de ABI y perfil APP_WASM separado por hash, primero versionado V10.9.20; validar inicialización, límites, LCD, audio, panel, MIDI, restauración y verificador independiente. Confirmar motor V10.9.25 antes de usarlo. No nueva ejecución ni prueba de hardware, USB, BLE o segundo núcleo. FWI conserva alcance de adquisición, no modifica adaptador central.

### Continuidad — motor V10.9.25 recuperado
El run original de compilación 49331550268 incluye un segundo artefacto específico `drum-kits-emulator-candidate` 16779935135. Recuperación completa: 589585 B, SHA-256 local c935560d0140e151b9da8c50338e83dd395450c6d1790435ba7df173e2e0381c coincide con digest del proveedor, ZIP CRC PASS. El miembro `felucca.wasm` tiene 1277921 B, SHA-256 cbb6f0af4a834a7b813cb2feee8a414ec857bbe887c342c3353dbbd72f111dfd, coincide exactamente con `web/PUBLIC_RELEASE.json` de V10.9.25. WebAssembly.Module compilado localmente, 0 imports; exporta memoria, web_boot, web_screen, web_render, web_out_l/r, web_midi, web_nor, web_seed, web_version, web_sample_rate y funciones editor/SysEx. No instanciado ni ejecutado. Se resuelve la recuperación del motor actual, no su admisión. Los tres motores versionados están identificados, sin reemplazar perfiles. La escritura de los tres FWSC en Drive sigue BLOCKED_ACCESS: destino privado comprobado, familia JIANT ausente, no existe acción documentada de subida local materializada en esta sesión. No fabricar referencia, no crear carpetas vacías, no cambios de Apps Script ni de cola. Mantener solicitud de admisión con prioridad actual V10.9.25 si Emulator/QA lo acepta; no confundir APP_WASM y FWSC.
