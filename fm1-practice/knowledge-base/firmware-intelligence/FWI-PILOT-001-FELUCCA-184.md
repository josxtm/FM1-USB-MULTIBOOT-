# FWI-PILOT-001 — Felucca 1.8.4 / primera integración independiente

Fecha: 2026-12-14 (Europe/Madrid). Consumidor FIRMWARE INTELLIGENCE, FWI-001. Orden del propietario: primera prueba con un perfil validado del emulador central. Aviso [EMU-NOTICE-001 #234](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/234), candidato [EMU-CJ-004 #233](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/233), revisión exacta ec7ea14f3c18e4c8ec4b75cd1da2f06454b3bbee. ACK_READ del aviso por este consumidor; no implica acuse de otros. #233 y #234 abiertos en borrador, sin fusión al consultar. Estado global LAB_VALIDATED / UNIVERSAL_ACCESS_PENDING.

## Dictamen de esta petición

**PLANNED_NOT_EXECUTED / BLOCKED_ACCESS**. Plan oficial ejecutado y validado en Linux x86_64 Python 3.13.5. No se inició el motor ni se ejecutó el FWSC. No se generaron capturas, audio, recibos ni PASS funcionales. No se usó mock ni motor alternativo.

## Identidad y acceso

| Componente | Evidencia propia |
|---|---|
| Contrato lab_contract.py | Recuperado del candidato fijado, hash Git local idéntico al blob remoto 54d9d57b041165db19ce379c94ce163bcba85187. CLI example --full y plan ejecutadas con éxito. |
| Dispatcher lab_dispatch.py | Lectura remota del blob 46558938e1c08335b782338f34ef24c8df70d907; no ejecutado. |
| Motor original TAR Linux x86_64 | Metadatos Dropbox: 3039602 bytes; SHA256 fijado del TAR 68ab90db2ed4aac39de8f97c48c934350a5c489c5ab50669d56b2aef26a2d5d0. |
| Felucca FWSC 1.8.4 | Metadatos Dropbox: 610286 bytes; SHA256 esperado fdc33af18a8af69a5c4a490afe94e116a5b486608ebb0a17ecb6e539ee3c4ebe. |
| Custodia | Ambos content_hash del proveedor coinciden con SHA256(bytes.fromhex(SHA256 publicado)), aplicable por ser archivos inferiores a 4 MiB. No constituye lectura de bytes local ni verificación binaria independiente. |
| Worker | Linux x86_64, Python 3.13.5, websocket-client 1.9.0. Sonda unshare -Urn true: exit 0. No acredita aislamiento completo. |
| Transferencia | Conector privado devolvió enlaces temporales; mecanismo de transferencia al worker rechazó la URL no vista (no se preabrió un enlace sensible de un solo uso). Resolución DNS del host Dropbox y github.com: getent exit 2. Releases oficiales inaccesibles mediante consulta web. Sin entradas locales en /mnt/data. |
| FWI originales | Carpeta de originales de FWI consultada: vacía; la copia localizada pertenece a EMULATOR LAB. No se movió, copió ni publicó ningún original. |

No divulgar rutas, IDs ni URLs privadas. No se afirma que el conector haya perdido acceso a Dropbox: se localizan metadatos pero falta transporte binario al entorno actual. No intentar eludir restricciones ni habilitar servicio compartido.

## Contrato universal v1 — petición reproducible

```sh
python3 -B lab_contract.py example native-felucca-184 --full > request.json
python3 -B lab_contract.py plan request.json > plan.json
```
Resultado real: PLANNED_NOT_EXECUTED. SHA256 canónico de petición: `f9a999cdc05939307736f328c66c39b6703b214491b4bd241e5968f45afe25b6`.

```json
{
  "schema": "fm1.emulator.test/v1",
  "profile": "native-felucca-184",
  "mode": "FULL_SYSTEM",
  "engine_sha256": "dcd6016abb2c8166e919ff9b4742543f04b1df916c568b5fe80afdf1774302b6",
  "subject_sha256": "fdc33af18a8af69a5c4a490afe94e116a5b486608ebb0a17ecb6e539ee3c4ebe",
  "subject_kind": "FWSC",
  "duration_ms": 2800,
  "capabilities": ["lcd.ppm","usb.audio.in.s16le","usb.midi.host_to_device","usb.midi.bidirectional","usb.sysex.read","panel.input"],
  "events": [
    {"at_ms":2000,"type":"note_on","channel":1,"note":60,"velocity":100,"transport":"usb"},
    {"at_ms":2400,"type":"note_off","channel":1,"note":60,"velocity":0,"transport":"usb"}
  ]
}
```

| Capacidad solicitada | Estado propio |
|---|---|
| lcd.ppm | NOT_EXECUTED |
| usb.audio.in.s16le | NOT_EXECUTED |
| usb.midi.host_to_device | NOT_EXECUTED |
| usb.midi.bidirectional | NOT_EXECUTED |
| usb.sysex.read | NOT_EXECUTED |
| panel.input | NOT_EXECUTED |

Contadores propios: 1 plan validado, 0 arranques, 0 capacidades ejecutadas, 0 PASS, 0 FAIL, 6 NOT_EXECUTED; bloqueo de acceso previo a ejecución. No confundir falta de ejecución con fallo del firmware. No hay prueba física.

## Evidencia histórica (ajena a este piloto)

[Informe EMU-CJ-004 fijado](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/ec7ea14f3c18e4c8ec4b75cd1da2f06454b3bbee/fm1-practice/knowledge-base/emulator/headless/evidence/EMU-CJ-004/README.md): 14/14 escenarios nativos de todos los perfiles, paridad PCM16 de Felucca, LCD/panel y MIDI USB virtual según perfil. En [#226](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/226) se reportó consulta SysEx de lectura ED_DESC y respuesta, captura PCM16 estéreo 44,1 kHz y cambio LCD en pruebas anteriores. No se reutiliza el PASS como resultado propio.

## Interés para MWAVE-FM1

ALTO como candidato técnico prioritario (no nota musical definitiva): evidencia histórica y perfil de FWSC completo, utilidad potencial para SCREEN/ANALIZER (LCD y consultas), LINK/USB LAB (MIDI y audio virtual), CHORDS/PRACTICE (estímulos reproducibles), MUSIC ANALIZER/MUSUK/ARTIST LAB (señal digital y futura comparación tímbrica). El guion de 2,8 s no determina calidad sonora, polifonía, secuencias, efectos, estabilidad larga ni idoneidad Boris Brejcha/High-Tech Minimal. BB-001: INCOMPLETE, sin puntuación. Clasificación de popularidad TOP 10 no acreditada.

## Reanudación y difusión

Recuperar originales exactos por canal autorizado en worker privado, verificar bytes TAR/FWSC y ejecutable extraído por SHA fijado, comprobar sandbox y dependencias del candidato, y lanzar el dispatcher oficial con la petición anterior, raíz nueva y --trusted-lab solo tras validar condiciones. Releer recibo mediante --verify-only y registrar evidencia propia; repetir para caracterización musical. No flashear, no hardware ni redes físicas. No activar automatizaciones nuevas ni modificar motor.

Este informe es un registro de bloqueo, no lote de capacidades confirmadas. Remitir a Emulator/QA y CHOA para auditoría mediante PR FWI y aviso en #233. Los acuses de terceros y la integración del informe permanecen pendientes. Doble respaldo privado del informe no acreditado; aplicar directiva de archivo antes de cierre. No certificar el piloto hasta CAPTURE_VERIFIED y relectura independiente.
