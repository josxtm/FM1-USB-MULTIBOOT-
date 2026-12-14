# TD3-RC1-INT-004 — Banco persistente conectado al panel
Fecha 2026-12-14 UTC. Base de trabajo 9000b4a40c034b01b1c476efad9cd38336d32133, PR #253. Sin cambios en main, otros módulos ni hardware.
## Desbloqueo del códec
Recuperación por conector GitHub y reconstrucción local exacta de td3mo/vendor/commander_protocol.py: 23597 bytes, blob b7fce58fbe698b652bd13fb70d41883d8287ddb2; commander_adapter.py 90a69ff351d2ddd801bf00b87c9bb8c69361c459. Se conservaron las fuentes originales de licencia MIT, no se implementó un sustituto. Comprobados mediante git hash-object.
Ejecutado tools/check_rc1_track.py (blob 471ceaa7e20075cd89fed43fab0e9e864baf27a1) con --backend reference --with-bank en Python normal y -O. Ambos resultados coinciden mediante diff -rq. El recibo nuevo tiene bank_read_checked=true y SHA256 cfffab0a340c31d15f428be16604de884442ea744d38f0c2b19d5dbe8428cae4. Snapshot sintético 9f9c516b1f078bcb6963a312e655649ef8c9ae5523c211f9606c3577aaa22fa1; WAV ad03f97ac8771951c9fe226aa963087f4e5952f8a6c83ab3bec2b84ab21f76c3; traza d5b21e5aab6c7d33bf17a13eb27bce6f305c2ac69851d71ba0f9347817807b22; report.json 95478736f81416f46e10db7e5ebde912b7d0e67172fe2c0ddb72d722fc5e4fc7. 22000 muestras a 48 kHz, pico 14667 PCM16, cero recortes. Se publica únicamente el recibo, no un banco de usuario ni WAV nuevo.
## Edición bidireccional del banco virtual
BankPanel es una extensión del panel semántico que posee una instancia VirtualDevice privada, creada nueva o desde snapshot. Lee los 64 slots mediante tramas virtuales y reutiliza el códec original con plantilla de datos. En modo pattern_write valida el patrón, prepara el candidato, verifica la relectura y solo entonces confirma el cambio. Los demás slots y configuración se conservan. Edición sin cambios preserva exactamente todos los bytes. Ediciones reales conservan marker/reserved y los pasos ocultos a nivel lógico según el códec; no se garantiza identidad de todas las palabras internas tras reordenar notas. Admite las 37 alturas MIDI 24..60 representables, sin truncar ni saturar alturas fuera de rango. Las banderas Accent/Slide se almacenan solo en pasos Note. No persiste pistas ni estados transitorios; no replica las pulsaciones físicas.
~~~python
from td3mo.bank_panel import BankPanel
p = BankPanel()
p.select_mode('pattern_write')
p.select_pattern(0,0)
p.write_pattern(dict(steps=[dict(time='note', note=36, accent=True)], triplet=False))
p.save_bank('snapshot-new.json') # nuevo archivo; no reemplaza
restored = BankPanel.load_bank('snapshot-new.json')
assert restored.read_pattern() == p.read_pattern()
~~~
## Pruebas ejecutadas
Python 3.13.5. Árbol local mínimo de TD3-RC1-INT-003 (54 pruebas), dos tests originales de Commander (blob 956400e689017582d1b50b2f1b642b5f2e3fc147) y diez pruebas nuevas. Normal 66/66 PASS en 0.291 s; -O 66/66 PASS en 0.277 s, sin skips ni fallos. Blobs exactos nuevos: bank_panel.py 09288830a4fa296d15c04682a1b9f04a42194b37; test_bank_panel.py c37038057fbbcef94f8784e331c7853dfcc854e2. Incluye edición, snapshot en disco, aislamiento de slot, preservación de datos reservados, 37 alturas, error atómico, transporte y cadena panel->banco->pista->audio de referencia idéntico al fixture anterior (mismo SHA256 WAV). Todos los demás archivos del subconjunto cotejados con las versiones previas de la candidata. Las pruebas nativas existentes en el subconjunto utilizan dobles explícitos, no Acid-303.
## Puerta final
El conjunto esperado sube de 122 a 132 pruebas (las dos originales del códec ya estaban contabilizadas). tools/validate_rc.sh debe exigir 132 por modo y mantener los pines y ensayos previos. NO EJECUTADO el conjunto completo; falta el motor nativo y las fuentes externas de LINK y FM1 en este árbol local. Git HTTPS sigue exit 128 (Could not resolve host: github.com). CODEXJOS acreditó el motor y 88 pruebas de su rama, no la presente candidata. Queda pendiente el ensayo Acid-303 de pistas y la regresión integral. La extensión FM1 continúa como propuesta, sin alta de perfil ni destinos CHO. La calibración física es independiente.
