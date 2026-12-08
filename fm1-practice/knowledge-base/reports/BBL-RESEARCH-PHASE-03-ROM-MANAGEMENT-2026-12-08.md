# Investigación BBL — fase 3/7: gestión de firmwares

Fecha local 2026-12-08. [PR #148](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/148), revisión anterior 258b7267fb5720a052a8a5a9622e08dcd19fbf9b. [Inventario](BBL-MOD-SWAPPER-VIDEO-FUNCTIONAL-INVENTORY-2026-12-08.md). [Fase 2](BBL-RESEARCH-PHASE-02-COMMUNICATIONS-2026-12-08.md). Alcance BBL-02, BBL-03, BBL-19. Investigación y modelos offline; no implementación, escritura física, TX ni autorización de cambios de firmware/bootloader.

## Fuentes recuperadas y huellas

Repositorio [BBL-MOD-SWAPPER gh-pages](https://github.com/UnkleBlairy/BBL-MOD-SWAPPER/tree/gh-pages). Los SHA son blobs, no commits.

| Archivo | Blob |
|---|---|
| [roms.rs](https://github.com/UnkleBlairy/BBL-MOD-SWAPPER/blob/gh-pages/source/src/roms.rs) | e5a30066dd9a1c926f74580910879b48467b7ca5 |
| [build.sh](https://github.com/UnkleBlairy/BBL-MOD-SWAPPER/blob/gh-pages/source/build.sh) | ea4e0e699b64cb10624eadfdc62c99fdeff6197c |
| [main.rs](https://github.com/UnkleBlairy/BBL-MOD-SWAPPER/blob/gh-pages/source/src/main.rs) | 84dafbb23fee3e2f31cdbf3cf1dedc844cb3c9b0 |
| [flashw.rs](https://github.com/UnkleBlairy/BBL-MOD-SWAPPER/blob/gh-pages/source/src/flashw.rs) | c81a30edb8e2a70510a94844e4829c48f8343043 |
| [nor.rs](https://github.com/UnkleBlairy/BBL-MOD-SWAPPER/blob/gh-pages/source/src/nor.rs) | 448949eef9939500a1d01462b6449560e84c04a5 |

## BBL-02: biblioteca y selector

SD FAT con ROMS/<STEM>.R1; DATA/<STEM>.NOR para persistencia, SAMPLES para muestras. Slot0 menú [0x60000000,0x60200000); slot1 mod [0x60200000,0x607C0000); últimos 256 KiB reservados. Un único mod reside en flash, no 122. Slot1 abarca 92 bloques de 64 KiB, etiqueta de 4096 bytes al final (0x607BF000), capacidad imagen 6025216 bytes menos NOR. No confundir con flash Puya del FM-1. Referencias antiguas a slot3 y 0x60400000 en comentarios no corresponden a constantes actuales. Formato antiguo FM1ROM01 y archivos .R2/.R3 no aparecen en catálogo actual.

Catalog::build: examina hasta 512 candidatos .R1 no directorio, verifica cabecera, slot y longitud exacta archivo = 512 + len. Agrupa por stem de la cabecera; hasta 160 entradas incluyendo mod en flash y posible SAMPLE LAB. JAMBOX primero y resto por nombre. No valida CRC del contenido durante indexación. Entry::ready indica slot presente y sin CRC diferente del archivo en tarjeta; no representa integridad recalculada ni comparación semántica de versiones. Si nombre de archivo no coincide con stem interno, puede catalogarse pero Load::start busca por stem y no encontrarlo. Si dos archivos declaran igual stem, pueden colisionar en el catálogo. Validaciones propuestas a futuro: identidad, tamaño exacto, CRC completo, versión y hash de procedencia; no se implementan aquí.

## BBL-03: cambio rápido

main.rs pick (650-681): READY => stamp y reset; si no, Load::start y copia incremental. Erase (0-30%): borra bloques no vacíos de 64 KiB en orden ascendente; Copy (30-98%): bloques de hasta 4096 bytes; Check (98%): CRC incremental de entrada y CRC de lectura flash; Restore (98-100%): datos NOR de SD; Tag al final => Done y reset. Progreso no es estimación temporal. No se conserva simultáneamente el firmware anterior al sustituir slot1. El menú está fuera de rango writable (flashw.rs). reboot_to conserva una bandera de arranque de un solo uso, reset interno del Teensy, start_picked comprueba magic de selección, slot, ventana flash >=8192 KB e IVT, luego salta al reset vector. No comprueba tag ni CRC en esa función. No afirmar garantía de recuperación universal. No se han ejecutado comandos de copia/reset ni medido tiempo real. La etiqueta registra hasta 896 stamps u32 antes de borrar/recrear su sector; código de stamp no comprueba resultados de erase/write. La prueba flashw::self_test tiene dirección 0x60600000 dentro del slot actual: no usar en dispositivo con datos; ninguna ejecución autorizada.

## BBL-19: formato ROM y recuperación

| Offset | Tamaño | Campo |
|---:|---:|---|
| 0 | 8 | FM1ROM02 |
| 8 | 4 | slot (1) |
| 12 | 4 | longitud imagen |
| 16 | 4 | CRC32 imagen |
| 20 | 4 | base |
| 24 | 32 | nombre |
| 56 | 16 | versión |
| 72 | 8 | stem |
| 80 | 4 | reserva NOR |
| 84 | 428 | resto de cabecera de 512, sin validación íntegra en parser |

Enteros LE. build.sh comprueba dirección inicio, capacidad, IVT magic y self pointer; CRC IEEE (zlib). No firma criptográfica; CRC detecta corrupción accidental, no autentica origen. Header::parse valida slot/base/longitud/NOR alineada y suma len+nor. slot_info valida tag parseable, slot coincidente, IVT magic/self pointer, pero no CRC imagen. La etiqueta se escribe después de copiar, verificar y restaurar; no es una transacción atómica completa. La invalidación del tag antiguo ocurre al alcanzar último bloque de borrado; el primer bloque contiene IVT. Tras borrado completo de primer bloque, tag antiguo no basta para slot_info válido. No extrapolar a interrupción dentro de un borrado físico.

### Hallazgos a conservar

1. Header::parse comprueba b.len()<80 pero lee u32 en offset80: para longitudes 80–83 y magic válido, índice fuera de rango en código. Modelo JS reproduce excepción, no ejecución Rust ni prueba de dispositivo. Catálogo puede leer cabecera corta.
2. Suma u32 len+nor sin checked_add: reserva 0xFFFFF000 y len8192 pasa el modelo de aritmética modular de release. No se ejecutó compilación Rust ni se confirmó comportamiento de perfil real.
3. Tag parcial: primer page de 256 bytes incluye todos los campos usados; resto a FF no impide que slot_info acepte si IVT válido. No significa que una imagen previamente verificada haya quedado corrupta, pero invalida garantía de escritura íntegra de 512 bytes.
4. Corrupción posterior: alterar byte de imagen fuera de IVT mantiene slot_info válido aunque CRC difiera. READY no equivale a integridad actual.
5. Restore agrupa EOF y error de lectura y puede terminar con tag tras restauración incompleta. Sin CRC de backup NOR en esta ruta. Estudiar más en fase4.
6. Carga verifica CRC del archivo y flash solo después de borrar slot; un archivo corrupto con cabecera válida puede dejar mod anterior inutilizable. No es rollback A/B.
7. Upload abre destino create/truncate; error durante transferencia elimina archivo, no preserva versión anterior. Readback CRC no igual devuelve error sin borrar destino en esa rama; no se comprueba longitud de readback de forma independiente. No ejecutar upload.
8. Arranque por bandera no vuelve a comprobar tag/CRC o límites de vector en start_picked. No afirmar que una corrupción arbitraria se recupere.
9. Registro de stamps se reescribe al llenar 896 entradas sin comprobar resultado de escrituras; posible pérdida de etiqueta si interrupción durante reescritura. Pendiente de prueba física.

## Pruebas ejecutadas

38 comprobaciones JavaScript, 38 PASS, 0 FAIL, sobre modelos de semántica del código y comprobaciones textuales de los blobs fijados. No son pruebas Rust, emulación de Teensy ni flash real. PASS en casos adversos significa reproducir el resultado esperado del modelo, no superar criterio de seguridad. Se usó memoria local sintética sin dispositivo, sin intentos ni bytes TX.

| ID | Resultado |
|---|---|
| header-valid | acepta 512 bytes, slot1/len8192/NOR4096 |
| header-short-79 | rechaza |
| header-short-80 / 81 / 82 / 83 (4) | bounds error |
| header-84 | acepta modelo, no exige 512 |
| legacy-ROM01 | rechaza |
| slot-zero / slot-two / bad-base / zero-size / oversize / NOR-unaligned (6) | rechaza |
| boundary-fit | len=room-4096 y NOR4096 acepta |
| boundary-over | len=room-4095 y NOR4096 rechaza |
| NOR-wrap-release | len8192, NOR0xFFFFF000 acepta en modelo u32 modular |
| crc-standard | 123456789 => CBF43926 |
| crc-chunked | imagen de 8192, 2 bloques => 9391454F |
| crc-corrupt | byte 200 XOR1 cambia CRC |
| old-tag-erased-IVT | inválido |
| copy-no-tag | inválido |
| complete-tag | válido |
| partial-tag-first-page | válido |
| post-commit-corruption | válido según slot_info modelado |
| ready-no-card / ready-same-crc | true, true |
| ready-new-crc / ready-no-slot | false, false |
| catalog-limits | límites y comparación longitud presentes |
| catalog-stem-not-filename | identidad de header y lookup por stem presentes |
| erase-order | inicio BASE, avance BLOCK y paso Copy presentes |
| dual-crc | doble comprobación presente |
| restore-error-as-eof | rama de error compartida con EOF presente |
| boot-no-tag-check | ausencia slot_info en start_picked |
| flash-range | LO/HI coinciden con slot1 |
| stamp-capacity | 896 |
| erase-block-count | 92 |

Reproducción: crear Uint8Array(512), magic ASCII, escribir u32 LE en 8,12,16,20,80 con DataView; variar valores según tabla. Modelo parse: si len buffer<80 o magic distinto, false; leer u32 a offsets (incluye 80); validar s===1, base===0x60200000, len>0, len<=6025216, NOR%4096===0 y ((len+NOR)>>>0)<=6025216. Imagen sintética de 8192 bytes con byte i=((i*7) XOR (i>>>8))&255, u32 LE 0x402000D1 en offset4096 y 0x60201000 en offset4116. CRC32 estándar (polinomio reflejado EDB88320, inicio/final XOR FFFFFFFF); comparar CRC entero y por dos bloques, cambiar byte 200. Modelo slot_info=tag parseable y dos palabras IVT coinciden. Para tag parcial copiar solo primeros 256 bytes a buffer 512 inicializado FF. Para ready: slot presente y (sin archivo de tarjeta para ese slot o CRC iguales). Comprobaciones restantes son lectura estática de las funciones referenciadas. No se crean ROMs arrancables ni se ejecuta código de hardware.

## Cierre

BBL-02/03/19 investigadas y documentadas; 38/38 comprobaciones de modelos y texto. Validación dinámica de upstream, compatibilidad física y ensayos de corte de alimentación: NO EJECUTADO. No se puede afirmar recuperación segura 100%. Proyectos conceptuales ZERO W/MULTIBOOT pueden estudiar arquitectura separada, inventario verificable y copia transaccional; no trasladar direcciones, imágenes ni operaciones de Teensy al FM-1. Restricciones vigentes: no modificar proyectos, firmware, bootloader, hardware, QueryGate ni STEPPA; no asignar destinos nuevos. No fusionar PR. Fase2 CI verificado PASS: [Shared Catalogue](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47949393527) y [Knowledge Synchronizer](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47949393455) para 258b726. CI de este informe se consultará por su propio SHA. Próxima fase: BBL-04/05/06 persistencia y almacenamiento.
