# AUD-005 · Puerta de solo lectura F03-R5

17/12/2026 · DOTJAV · [SYNC-004](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/263#issuecomment-7807243302) · [F03-R5](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/263#issuecomment-7800390515). Base F03-R4 a23986f2727b428504751384429cce5d7e99b015. Candidato del motor independiente: CODEXJAV, research/usb-storage-cjav-003. Esta entrega no altera el motor ni F04. Arquitectura: main e577c9503a5472f4773b23b0cc8344193f7d96fc consultado, FM1-UNIVERSE.json blob 3a3163f02fa4f784af3c4a56e5058f6cf6e7a695; contrato v2 consultado, sin destinos nuevos.

## Identidad y custodia

Se reutilizó el [manifiesto DOTJOS](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/febe7467b9dbed734832d7d56b79834b92443a98/usb-storage-research/f03-fw-intake/firmwares.json). No se repitió la búsqueda de firmwares ni se ejecutaron instaladores. Las consultas de los candidatos por nombre en la cuenta conectada no aportaron originales en la réplica; el depósito canónico del propietario no es visible desde esta cuenta. Se contrastaron solo las dos fuentes exactas del manifiesto:

| Entrada | Relectura independiente | OLD / NEW declarados y límite |
|---|---|---|
| FLUTTER 0.2-beta | Asset 892695397 del [autor](https://github.com/substatica/flutter-fm1/releases/tag/v0.2-beta), 915.844 B, SHA-256 2878b35efa4c299225530355460ca1d68fc8649bef69f03d3bc614218e3a8bfd, igual al pin; identidad FM-1_827000200 conservada como dato del manifiesto, no como firma o prueba de arranque. | [firmware.json](https://github.com/substatica/flutter-fm1/blob/27bcdef17658a3ef5937696aa4f95e86138a74bf/firmware.json): Puya 856014 / B36014. Declarado, no probado. No se acredita correspondencia reproducible fuente-binario. |
| SAMPLA 1.6 | [Instalador del autor](https://danzaimusic.com/firmware/sampla/SAMPLA-1.6-Installer.html) leído como bytes, SHA-256 6be3fdb124dd3d6fa49fb6867a3f51da4a78eae5ffe26e85b580479828bbf497. Un literal FW_B64, Base64 estricto, resultado 612.225 B SHA-256 7fb613e3db2a54ef2e20e3357120483e7edb23cce323feb128a84f4a1c33d855; coincide con pin FM-1_987. No se tomó stock V15 ni WASM. Primer HTTP 429; después recuperación correcta. | [Manual](https://danzaimusic.com/firmware/sampla/readme/install/): Puya / UC25HQ80, declarado, no probado. GPL-3.0 declarada; fuente exacta y redistribución sin verificar. La [función USB](https://danzaimusic.com/firmware/sampla/readme/usb-drive/) es Host MSC, no USB device. |

En ambos, identidad por coincidencia de tamaño y SHA de procedencia, no firma. No inferir qué flash emulado arranca un original a partir del SKU, del nombre o de otro firmware. Pines para evaluar, no autorización.

**Archivo F03-R4:** recuperado de la réplica autorizada; 142.115 B, SHA-256 2818265f7686becbaccaa87eb42b72724d5262a8e14631e028b7c2e74d37230e. Content hash independiente idéntico al de Dropbox, CRC sin errores en las 101 entradas, 19/19 y 24/24 en los dos manifiestos internos. Biblioteca canónica: ruta no visible; tampoco se encontró el ZIP por nombre ni acceso de escritura verificable. Estado de custodia VALIDATED_SINGLE; no se subió a una carpeta personal alternativa ni se regeneró el ZIP. Pendiente depósito y relectura por titular autorizado. No afecta al dictamen funcional.

## Medio sintético comprobado

Dos superfloppies FAT32 de 34.603.008 B, 512 B/sector, 67.584 sectores, FAT espejo, FSInfo/respaldo, raíz en LBA 1072, nombres 8.3. Dos WAV PCM16 a 44,1 kHz con trama determinista: TONEA.WAV mono contiguo (558 B), TONEB.WAV estéreo fragmentado (1072 B), clústeres 103→47→211. A y B tienen las mismas longitudes, nombres y LBAs; distinto ID de volumen y contenido. El manifiesto fija hashes completos media/WAV/PCM. Para descubrir ambos archivos, no reutilizar LBAs ni TEST.BIN codificados en F03-R4. A/B solo son medios virtuales: no grabarlos en pendrives en este encargo.

    cd usb-storage-research/aud-005
    python make_fixture.py /tmp/aud005-a-b
    python verify_fixture.py /tmp/aud005-a-b fixtures.json
    python -O verify_fixture.py /tmp/aud005-a-b fixtures.json

La carpeta destino debe ser nueva. Python 3.12.16: A/B leídos por verificador independiente del generador, FAT y copias contrastadas, 4 WAV y 4 PCM verificados, negativos por corrupción de datos y de un solo FAT. Repetición normal/-O, mismas pruebas. Regeneración byte a byte comparada con cmp. Sin montaje, audio reproducido, dosfsck ni dispositivo. No se certifica un lector FAT general.

## Matriz de aceptación (no es un log de ejecución del motor)

| Caso | Resultado exigido y evidencia |
|---|---|
| A05-01 · Enumeración | CPU invitada sintética, una sesión conectada, EP0 setup/data/status, dirección y configuración correctas; interfaz MSC/SCSI/BOT, bulk OUT EP1 e IN EP2 acreditados por descriptor y MMIO. Validar GET_MAX_LUN o alternativa BOT de un LUN si se documenta. Evidencia PC+ciclo, CON0/SIEIE, log DMA, CBW/CSW con etiquetas y residuo coherentes. |
| A05-02 · Lectura | LBA auténticos vía DMA EP2 desde CPU; montar FAT por ruta cuando se afirme lectura WAV. Leer contiguo y fragmentado, sin fabricar bytes en guest/host. SHA del WAV completo en búfer antes de decodificar; hash PCM solo si se compara PCM equivalente. Si invitado usa LBAs fijos y FAT se analiza fuera, el dictamen se limita a lectura de sectores. Un READ(10) fuera de capacidad falla sin tocar medio ni devolver datos de otro LBA. |
| A05-03 · Desconectar | Corte antes de data y entre paquetes, incluido el fragmentado y antes del CSW. No éxito tardío ni cola/DMA de la generación anterior; llamada pendiente finaliza por error o timeout acotado y con contador trazable; no mezclar datos parciales en lectura exitosa. |
| A05-04 · Reconectar | A→B de igual capacidad y luego A de nuevo. Reenumerar y remontar; nueva generación incluso al volver al mismo medio. Descriptor, cola, toggles, DMA y sesión no se reciclan. Los nombres/LBAs coinciden, pero los dos hashes WAV corresponden al medio vigente. Rechazar manejador obsoleto y registrar intento/respuesta delimitados por generación. |
| A05-05 · No escritura | Una operación WRITE(10) de prueba solo al modelo sintético read-only, respuesta negativa coherente (CSW no exitoso y sense si implementado), cero bloques confirmados y hashes imagen antes/después iguales. Tras recuperación, una lectura vuelve a dar su hash. Señal WP no sustituye evidencia de rechazo efectivo. |
| A05-06 · IRQ / polling | Pruebas separadas: máscara SIEIE, comando/estado, IRQ USB9 observada por CPU si se anuncia, pendiente/ack/clear y ausencia de IRQ falsa; sondeo corroborado sin depender del camino IRQ. SOF/cadencia de modelo explícitos. Sin fallback host↔device. Repetir baseline y delta device USB/MIDI/audio; declarar incompletas u omitidas. |

**GO sintético:** casos ejecutados por capa, pin inmutable de motor, parches, invitado, medio, herramientas y log verificable, cero regresión atribuida al delta y cero mutaciones. Una entrega parcial puede tener GO acotado a lo que la traza demuestra. **NO-GO para originales** hasta aprobación específica Dirección/EMU para un expediente por original, verificación del paquete y ruta de arranque sin sustituciones, perfil flash explícito justificado, aislamiento sin dispositivos/red, almacenamiento virtual desechable y protegido, límites de tiempo/pasos/recursos con detención segura, traza completa. Si flash UNKNOWN, detener hasta resolver; no probar variantes por ensayo y error. FLUTTER primero; SAMPLA solo con expediente aparte. No certificar físico, audio, rendimiento ni cobertura general FAT/USB. No permitir escritura ni modificar contrato central.
