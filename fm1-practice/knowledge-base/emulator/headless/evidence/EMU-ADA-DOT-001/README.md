# EMU-ADA-DOT-001 / r1 — banco independiente OTA
Fecha UTC: 2026-12-22. Estado: GO del banco comparativo FakeFM1, **NO-GO para certificar OTA real del EMULATOR LAB**. Rama independiente emu-ada-dot-001/ota-validation; referencia de integración #233 ec7ea14f3c18e4c8ec4b75cd1da2f06454b3bbee. El proyecto conserva su motor y CODEX su transporte.

## Fuentes, historial y límites
- [Integración #233](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/233): nueve perfiles, sin OTA ni lectura de contenido físico de Flash certificadas; relectura de metadatos flash.
- [Auditoría estática #273](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/273) y [91/99 previas](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/264#issuecomment-7965334871), [seis ensayos sintéticos anteriores](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/264#issuecomment-7965169976): se reutilizan como antecedentes; no se repiten las suites.
- [Lecturas nativas anteriores](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/264#issuecomment-7965503642), [OTA-002](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/264#issuecomment-7965552763) y [OTA-003](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/264#issuecomment-7965598934): ID V15, inicio KICK, una respuesta de bloque y avance de petición registrados por otro ejecutor; no son nuestra prueba ni acreditan recepción de todos los bloques, escritura o arranque del loader; RPC USB no disponible (-32601).
- [Fuentes Adafruit fijadas](https://github.com/adafruit/Adafruit_Learning_System_Guides/tree/988cbb98eb45afeaedda7fa6bf9e1b63a2196a4f/FM-1_Flasher): ZIP recuperado del almacén autorizado, 762046 bytes, 76 entradas CRC OK, SHA-256 858ed3b374eaf66e483b5768af7dc8b0829214f1a4f79fb6d7ecd53f7497bdbc. Cuatro blobs imprescindibles verificados con identidad Git upstream y SHA-256 en results.json. GPL-3.0-only en los módulos utilizados: no se incluyen fuentes ajenas, SDK, binarios, FWSC, claves ni datos de firmware. El banco importa fuentes originales sin editarlas.
- FM-1_015.fwsc 699956 bytes SHA-256 db1642b2b6fa5c2cccb11ffd13878068bb28601678d3644049f99dc40e7edb8a, verificado de bytes antes/después, archivo local solo lectura. No se ejecutó el binario ni se conectó hardware.
- [Contrato de CODEX publicado](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/264#issuecomment-7965751472): diseño explícito de API, sin implementación entregada al corte. No se reproduce el transporte. Interfaz de ensayo en ADAPTER-CONTRACT.md.

## Ejecución reproducible
Linux x86_64, CPython 3.12.16; sin dependencias externas excepto las cuatro fuentes originales fijadas. Extraer ZIP auténtico en privado, colocar el FWSC exacto en ruta local de solo lectura y lanzar en ejecutor autorizado, sin acceso USB. El adaptador solo utiliza el reloj y transporte FakeFM1, con enlace de observación de mensajes; no importa fm1usb. Usar directorios nuevos.

    PYTHONDONTWRITEBYTECODE=1 python3 ota_bank_initial.py --upstream /ruta/privada/upstream --firmware /ruta/privada/FM-1_015.fwsc --output run1
    PYTHONDONTWRITEBYTECODE=1 python3 ota_bank.py --upstream /ruta/privada/upstream --firmware /ruta/privada/FM-1_015.fwsc --output run2 --only N05_WIRE_CHECKSUM_RECOVERY

El primer inyector N05 modificó por error un bit de cabecera, no checksum. Se conservó su registro como N05a y solo se reejecutó ese control con bit del checksum exacto, N05b. ota_bank_initial.py es una reconstrucción textual del primer script mediante inversión de ese delta local (no se registró hash pre-run); ota_bank.py es el banco actualizado reproducible. No se reejecutaron los demás casos. No usar Python -O: las aserciones del FakeFM1 original desaparecerían; el propio banco rechaza ese modo. No se cambió ningún validador para aprobar resultados. Exit 0 significa que los resultados coinciden con el perfil esperado, incluidos defectos reproducidos; no significa 100% de seguridad.

Cada JSONL contiene eventos completos del observador (dirección, reloj virtual, fase, comando, dirección de imagen, secuencia, tamaño, SHA de trama, progreso, fallos y resets), **sin payload binario privado**. stdout íntegro run1.log/run2.log. En results.json se fusionan ambos intentos por ID distinguible; los resultados originales y todos los JSONL se preservan en el ZIP privado. SHA256SUMS incluye entregables de Git; manifest completo adicional para ZIP. No publicar trazas que incluyan los bytes originales. Tiempo simulado no es medida de rendimiento real.

## Resultados propios
20 controles (18 PASS, 2 FAIL de seguridad; ambos defectos reproducidos). 0 firmware ejecutado. Los 20 son controles de banco/protocolo, no pruebas en el motor nativo.

|Capacidad|FakeFM1 + Updater original|FM1 EMULATOR LAB #233 / candidato reactivo|
|---|---|---|
|Identidad y tramas|PASS; P01 descubre FM-1_900 sintético, ota-FM-1_015, FM-1_015; parser wire independiente y correlación con peticiones|PASS comunicado de lectura previa; nueva comparación BLOCKED|
|Solicitudes y bloques completos|PASS; 22017 B app y 603136 B loader; 3761 eventos de trama observados en P01 incluidos TX, RX y ACCEPTED; no equivalen a 3761 tramas únicas|Inicio y siguiente petición comunicados; totalidad NOT_EXECUTED|
|Transición, reenumeración, segunda etapa, reinicio|PASS **modelo**; reset loader, reset app; identidad final stock y 32 bloques factory de 512 B (36 comandos con comienzo de bancos)|NOT_EXECUTED|
|Flash antes/después y persistencia|NOT_EXECUTED: FakeFM1 valida bytes recibidos, no implementa Flash persistente. Shadow en RAM independiente reconstruye exactamente 603136 B de rango de imagen de segunda etapa; no es dirección física de Flash ni readback del invitado|NOT_EXECUTED: exigir snap inicial/final y lectura de regiones del motor|
|SHA ausente en metadata, SHA incorrecta, contenido alterado, CRC|PASS N01-N04 (metadata ausente/incorrecta y hash de bytes alterados; CRC de entrada con inspect separado)|BLOCKED|
|SHA computada ausente ADA-01|**FAIL**: check_sha256(lambda:None) retorna sin error. Digest computado incorrecto se rechaza; no confundir con metadata ausente|BLOCKED; exigir fail-closed|
|Checksum/encuadre, longitud, límites|PASS: N05a cabecera dañada, N05b checksum, N06 truncamiento: descartados y reintento; N07 fuera de imagen y N08 longitud 513 rechazados|BLOCKED|
|Respuesta corta/duplicada antigua|PASS (N09/N10) detección por aserción de FakeFM1; no acredita rechazo del loader real ni del updater frente a dispositivo malicioso|BLOCKED|
|Respuesta perdida/reintento, timeout, interrupción|PASS N11/N12/N13. Una pérdida recuperada; pérdida sostenida timeout; interrupción synthetic detiene progreso. No prueba rollback de Flash real|BLOCKED|
|Identidad incompatible, doble dispositivo|PASS N14/N15 sin transferencia; N14 migración no autorizada, no equivale a verificar chip JEDEC|BLOCKED|
|Fallo de persistencia ADA-04|**FAIL**: destino temporal previo eliminado antes de rename, fuente inexistente produce FileNotFoundError; copia anterior deja de existir|BLOCKED; requerir transacción fail-closed, rollback y receipt|

### Evidencia de regiones en el observador, no lectura real
P01: SHA-256 imagen de Flash extraída de la **entrada FWSC** y reconstruida por los bloques observados c1068a403c04a6378a626afb66cc217f72d13f10aa200e983b7a9817cc1dac03. Banco factory reconstruido / esperado ecad0b8620f9d784d46c8da1e3c5de02c40214649ed8dec218026431046aad25. Shadow inicial FF y final en results.json, cobertura cuantitativa, no bytes exportados. No deducir offsets físicos, borrado NOR, páginas protegidas, atomicidad, reinicio real o identidad a partir de estos hashes. Para autorizar un experimento real virtual, proveer un mapa de flash verificable y perfil aislado de flash descartable.

## Defectos y acción
- ADA-01: no promover una sesión si no hay digest computado y cotejado con pin. Debe fallar antes de habilitar transferencia. No editar validadores históricos.
- ADA-04: no promover una escritura o catálogo sin conservación de versión anterior y recibo independiente de persistencia. El ensayo solo demuestra pérdida de archivo temporal bajo fallo de rename, no pérdida física de flash.
- El transportador reactivo de CODEX aún estaba en diseño a este corte; esperar SHA, identidad del motor, interface de enlace y dumps de Flash virtual, no crear otra implementación. Comparar alcance por capacidad, conservar FAIL/BLOCKED/NOT_EXECUTED y evitar promover a OTA real mientras faltan ambos stages, identidad y comparación Flash exacta.
- DOCUMENTATION STANDARD y CENTRAL ARCHIVE v1.4: código y resultados sanitizados en PR; ZIP íntegro de auditoría con manifiesto y logs completos en destino privado. Referencias y estado de custodia por DIR-SYNC #264. No merge ni automation.
