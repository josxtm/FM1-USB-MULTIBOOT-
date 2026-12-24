# FWI-STRATEGIC-005 — Candidatos estratégicos y admisión de adquisición
Fecha 2026-12-15. Continuidad del intake FWI-CATALOG-25-INTAKE.json (prioridades 21–25). No se sustituye el TOP20 por un ranking no certificado, ni se afirma prueba física o musical.

## Cola revisada
Revisión 6, commit aaefcf61005562177f236b7d14183fcb54d51e39: 38 entradas anteriores intactas + 12 exactas de GR!MM, Melodee, Ghoulbox y DUB-1; 50 entradas + 3 fijas = 53. Nuevos bytes 7,441,281. Reglas sin cambios, 12 por ciclo. Revisión de fuentes original run 49626846052 job 152836887635. CI de r6 run 49627813070 job 152840370597 SUCCESS: 33/33 sintéticos, 50/50 bytes origen, QUEUE_RUNTIME_REVISION 6 y QUEUE_RUNTIME_MATCH, QUEUE_TRANSPORT PASS. No nueva escritura Drive acreditada. Los 12 paquetes ChoralRoot, LOOM, h1 y Niagara conservan etiqueta de laboratorio por el indicador beta del catálogo, sin alta automática en r6 (el normalizador instalado no conserva un campo estructurado labOnly). Manifiesto candidato FWI-TOP20-NEXT24.json conservado. No cambio de Apps Script ni de activadores, permisos, reglas, canales de órdenes o workflows. No nuevo acceso Hub.

## Cinco referencias del intake original
- M-VAVE V15: FWSC 015, 699956 B, db1642b2b6fa5c2cccb11ffd13878068bb28601678d3644049f99dc40e7edb8a, archivado previamente, perfiles native-v15/pocket-v15/native-pcm24-v15 por identidad exacta; versiones adicionales oficiales pendientes de identificar y revisar, no inferir por nombre.
- FM1 Open V14: SDK/motor de referencia, no contar como FWSC archivado. Perfil workbench-v14 HOST_WASM APP_WASM a62ea3c162750815e8b18b5760ba24c4b5e12fdcd690ce69c038c3c76f3c9b80 según registro fijado ec7ea14f3c18e4c8ec4b75cd1da2f06454b3bbee; no equivale a un paquete V14 físico ni nueva ejecución en este ciclo.
- Tether: original 1.2 archivado previamente, 612223 B, 3fbd019be5619e9498a149a38137df98323ea4e66143acdff24cde44e4d274f7, native-tether-12. Release de autor tether-v1.0 recuperada en CI, 612223 B, 98e6deff2277889d4880cf655c407d72addcd589b4164bf59fef3dbbdd1a6d35, tether-1.0.fwsc (2026-12-06). Hash distinto, no sustituir 1.2. README pocket/README.md del tag distingue licencia del emulador MIT de Tether GPL-3.0; corregir atribución del catálogo MIT para adquisición del FWSC. La lista revisada no ofrece otra release de firmware además de 1.0; android-v1.0 no es firmware. Orden exacto respecto al snapshot 1.2 y tercera versión todavía HISTORY_UNAVAILABLE. 1.0 no almacenada.
- HYP-1: tres artefactos originales de compilación recuperados y verificados abajo. No tag de release en snapshot; no adivinar URL. Interés documental: drones, pads, generador 303, granos, percusión, actuaciones Hypnotic/Acid. README exacto del autor declara GPL-3.0-only, componentes con sus términos.
- KARMA: 3 originales de publicaciones por tag verificados abajo. Interés documental: ACID/JUNO, ELEMENTS, PLAITS, HEX, 64 pasos, generadores, MIDI y USB seis canales STEMS, dos núcleos. Estas son capacidades declaradas por el autor, no mediciones. GPL-3.0-only según README de los tres tags. No depósito ni prueba de emulación.

## HYP-1 original de autor
Fuente: https://github.com/RustyPawz/fm1-HYP1 . Snapshot The Firmware Hub del 15/12, 488 filas, SHA-256 local 2f81c98c1a24ccd474640fe30128b29d8c3ce0b7ab69efb199507443cc703d82, coincide con metadatos de la cuenta designada. Catálogo indica 1.5.83, 614938 B, sin tag/release; README describe base 1.5.0 con incrementos de compilación. No reemplazar por la versión base. Fuente de popularidad The Firmware Hub – https://thefirmwarehub.com CC BY 4.0, snapshot sin nueva consulta.
| Versión | Commit autor | Run / artefacto | ZIP bytes y SHA-256 |
|---|---|---|---|
| 1.5.83 | 825bf72f1748a8f3db25edc12b9147e12799e5a6 | 47612363213 / 15972575196 | 305104 / 21b9cef5665f31a9cb9c1aa8c824c5e52e439fff5fbae9fce92bb950a4d54c22 |
| 1.5.82 | 825bf72f1748a8f3db25edc12b9147e12799e5a6 | 47612360376 / 15972111578 | 305111 / dee97ed5465452216a69b459e592f98a650443d555b0665484f9c9047f040cff |
| 1.5.81 | bdbd0ea301d3ec7a6b89431248b772c5cba87618 | 47611673583 / 15971952035 | 305108 / eafc19e6a50294adf7b0db70d0689dba10ef946659dfc2e6ab998e927aa6e381 |

| Archivo exacto | Bytes | SHA-256 local | Product |
|---|---:|---|---|
| hyp-1.5.83.fwsc | 614938 | 554af37a017c55a01f0acf94b0b18b8c5a804075ac03a96100b8f21f3dc6dc1e | FM-1_7010583 |
| hyp-1.5.82.fwsc | 614938 | ef163b48598c9a9fb0d79ae82b0e35a816def1243a4dca7b3de49ebe3ba2289b | FM-1_7010582 |
| hyp-1.5.81.fwsc | 614938 | 3c3390cdf4f9b600216d22e94797afacd0de5a37579d6456581c1b89208ab8ad | FM-1_7010581 |

Tres ZIP recuperados por conector de artefactos de GitHub, SHA-256 coincide con digest del proveedor, testzip sin errores. Cada ZIP contiene exclusivamente el FWSC nombrado. 1.5.83 coincide con hash del catálogo; históricas son compilaciones de autor verificadas, no se afirma identidad con antiguos sitios públicos no recuperados. Inspección local UFW de solo lectura (CRC16-CCITT inicial 0, cabecera/lista y límites/CRC de segmentos): 6/6 cabecera/lista y 6/6 segmentos correctos. Cada uno contiene flash.bin 602112 B y ota.bin 11782 B. No parser JLFS completo, no arranque, ni confirmación física. Los tres están recuperados localmente pero almacenamiento NOT_EXECUTED; transporte de artefactos no soportado por esquema raw/release de Apps Script. No fabricar referencia local de subida. Aplicar STORAGE-NOTICE-002 sin Rclone ni worker.

## KARMA y Tether: verificación independiente de fuente pública
CI existente run 49628444290 job 152842588676 SUCCESS. Los cuatro paquetes fueron descargados completos y tamaño/SHA contrastados con digest de release del autor. No nueva cola automática para estos cuatro en este checkpoint.
| Repositorio y tag | Archivo | Bytes | SHA-256 |
|---|---|---:|---|
| eatyourgreensstudio-dotcom/karma-fm1 v3.1.6 | karma-3.1.6.fwsc | 610092 | e9620b28b2d29f816036dbf40f824b9339da6b68ab0a0cead8c65135152c41e1 |
| eatyourgreensstudio-dotcom/karma-fm1 v3.1.5 | karma-3.1.5.fwsc | 610092 | cd0f643c9728375d31592a63f79ef440501b9e8da9e8ff034699179cb50b3c9b |
| eatyourgreensstudio-dotcom/karma-fm1 v3.1.4 | karma-3.1.4.fwsc | 610092 | 4fba61e57b3d3072287046b9d9e3e68193012a6494755d2a6bdcd7c9e6940124 |
| utopick/fm1-pocket tether-v1.0 | tether-1.0.fwsc | 612223 | 98e6deff2277889d4880cf655c407d72addcd589b4164bf59fef3dbbdd1a6d35 |
No promoción física. Revisión de licencias de README de los tags, no auditoría jurídica exhaustiva de dependencias.

## Balance de identidades FWSC
41 archivadas según último recibo/checkpoint verificado previo, 12 adicionales en r6 pendientes de adquisición efectiva, 12 lab-only de TOP20 aún fuera de cola, 3 JIANT, 3 HYP-1, 3 KARMA y 1 Tether 1.0 pendientes. Total 75 identidades de firmware revisadas, 34 aún no acreditadas en Drive. V14 APP_WASM no se cuenta como FWSC. No nueva auditoría de las 41, ni prueba nueva de emulación, réplica Dropbox o custodia dual. Coordinar con STORAGE, EMULATOR LAB y CHOA mediante registros existentes. No publicar originales ni IDs privados.
