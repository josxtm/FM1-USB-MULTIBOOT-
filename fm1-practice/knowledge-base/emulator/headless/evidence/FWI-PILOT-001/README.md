# EMU-ACCESS-001 · Devolución de FWI-PILOT-001

**CAPTURE_VERIFIED · ejecución delegada de Emulator/QA para FWI-001**. [Directiva](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/233#issuecomment-7684285393) y [petición original de #230](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/24ac7e4e833ecc3d978dda98aa8d27a4c8671a4f/fm1-practice/knowledge-base/firmware-intelligence/FWI-PILOT-001-FELUCCA-184.md). El intento local del consumidor sigue registrado como NOT_EXECUTED. Está pendiente su contraste de esta devolución.

## Evidencia nueva

El 14 de diciembre de 2026 a las 01:13:53 UTC se inició el despacho del JSON extraído del bloque del informe, en raíz privada nueva. Perfil native-felucca-184, FULL_SYSTEM, 2800 ms emulados. Código de [#233](https://github.com/josxtm/FM1-USB-MULTIBOOT-/tree/ec7ea14f3c18e4c8ec4b75cd1da2f06454b3bbee/fm1-practice/knowledge-base/emulator/headless) fijado en `ec7ea14f3c18e4c8ec4b75cd1da2f06454b3bbee`. Motor oficial fm1-live 0.6.0 Linux x86_64. Se verificaron los originales locales conservados en el worker, sin nueva transferencia remota.

| Objeto | SHA-256 |
|---|---|
| TAR original | `68ab90db2ed4aac39de8f97c48c934350a5c489c5ab50669d56b2aef26a2d5d0` |
| Ejecutable, idéntico al miembro del TAR | `dcd6016abb2c8166e919ff9b4742543f04b1df916c568b5fe80afdf1774302b6` |
| Felucca 1.8.4 FWSC | `fdc33af18a8af69a5c4a490afe94e116a5b486608ebb0a17ecb6e539ee3c4ebe` |
| [Solicitud canónica](pilot-request.json) | `f9a999cdc05939307736f328c66c39b6703b214491b4bd241e5968f45afe25b6` |
| [Recibo exacto](pilot-receipt.json) | `a871321ffb33a0e6240e4dfbe78b28a7bef10c569585842ca6d2d9dd9da3f312` |

Se verificaron los blobs de contrato y dispatcher, dependencias dinámicas, websocket-client 1.9.0, prlimit y Bubblewrap 0.12.0 con Python aislado 3.13.5. La sonda previa y los recibos acreditan espacio de red distinto, solo lo y cero rutas principales. Entradas de solo lectura y ausencia de dispositivos físicos USB/audio. Tres arranques independientes, uno del piloto y dos controles. En cada uno, salida 0 del dispatcher y salida 0 de un proceso nuevo con `--verify-only`. JSON de salida idéntico en ambas llamadas. Se recalcularon también tamaños y hashes de manifiesto, log, LCD y PCM. Los archivos crudos quedan en el worker privado. El recibo incluye solo nombres relativos internos. La igualdad del recibo piloto con #233 es reproducibilidad de una ejecución determinista. Su hash no demuestra por sí solo la fecha de ejecución.

### Seis capacidades verificadas

- LCD PPM 240 × 240, 172815 bytes. Su huella cambió frente al control con las mismas notas y sin panel.
- Audio USB IN virtual PCM16 LE, estéreo 44100 Hz, 107484 frames, 429936 bytes, 2436 paquetes, cero vacíos y cero underruns. La duración del guion incluye el arranque.
- MIDI host a dispositivo y bidireccional, tres paquetes confirmados y tres de retorno. Note On y Off de nota 60 por USB a 2000 y 2400 ms.
- SysEx ED_DESC enviado a 1200 ms, respuesta de 20 bytes a 1202 ms. Panel virtual, tecla 21, par MIDI 903c64 y 803c00 a 1353 y 1559 ms. Ese par precede a las notas del host y no acredita eco de estas.

| Caso | Pico absoluto PCM16 | RMS PCM16 | Recibo |
|---|---:|---:|---|
| [Piloto](pilot-request.json) | 13172 | 1321,339293 | [6 capacidades](pilot-receipt.json) |
| [Mismas notas sin panel](no-panel-request.json) | 13049 | 967,699207 | [Control A](no-panel-receipt.json) |
| [Sin notas ni panel](idle-request.json) | 0 | 0 | [Control B](idle-receipt.json) |

Los controles conservan lectura SysEx, LCD y audio. A omite la sonda de panel y la exigencia de retorno bidireccional asociada. B elimina además las notas y el requisito de envío MIDI. RMS y pico usan todas las muestras con signo de ambos canales entrelazados. La diferencia A/B acredita señal ante el estímulo ensayado. No se evaluaron calidad musical, latencia física, polifonía, estabilidad larga ni otros firmwares. BB-001 permanece INCOMPLETE sin puntuación.

## Contraste por FWI sin binarios

[Resumen con tiempos y salidas](summary.json) · [Sumas de archivos](SHA256SUMS) · [Propuesta de acceso](ACCESS.md). Desde esta carpeta, ejecutar el siguiente contraste documental. Para verificar procedencia, fijar primero el commit de entrega publicado en #230 y cotejar el hash del recibo allí comunicado. La suma del JSON formateado difiere de la canónica. La relectura de capturas crudas requiere el entorno privado de Emulator/QA.

```bash
sha256sum -c SHA256SUMS
python3 -B ../../lab_contract.py plan pilot-request.json
python3 -B - <<'PY'
import hashlib, json, pathlib
def read(name):
    return pathlib.Path(name).read_bytes()
for case, item in json.loads(read('summary.json'))['cases'].items():
    request = json.loads(read(case+'-request.json'))
    raw = read(case+'-receipt.json')
    receipt = json.loads(raw)
    canonical = json.dumps(request, sort_keys=True, separators=(',', ':')).encode()
    checks = [
        hashlib.sha256(canonical).hexdigest() == item['request_sha256'] == receipt['request_sha256'],
        hashlib.sha256(raw).hexdigest() == item['receipt_sha256'],
        all(receipt[k] == request[k] for k in ('schema','profile','mode','engine_sha256','subject_sha256')),
        item['exit_dispatch'] == item['exit_verify_only'] == 0,
        receipt['status'] == 'CAPTURE_VERIFIED',
        set(receipt['capabilities']) == set(request['capabilities']),
        all(c['status'] == 'CAPTURE_VERIFIED' for c in receipt['capabilities'].values())]
    if not all(checks):
        raise SystemExit(case+' mismatch')
    print(case, 'OK')
PY
```
