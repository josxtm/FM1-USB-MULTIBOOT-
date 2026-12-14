# TD3-DIR-002 — Track experimental y transporte MIDI
Fecha 2026-12-14 UTC. Base de trabajo 5f9ca9c6f455c83b9aa3e16db20684e39206d48d, rama candidata #248. Entrega independiente, sin tocar las ramas de CODEXJOS y DOTJOS.
## Funciones
- Documento propio td3mo.track.experimental.v1: 1–64 referencias a grupo 0–3 / slot 0–15, 1–64 repeticiones por entrada, hasta 4096 pasos expandidos. Codificación/decodificación JSON determinista; rechaza claves duplicadas y direcciones inválidas. No es el formato Track nativo ni un nuevo SysEx. Los patrones originales no se modifican.
- compile_track: patrones normalizados, conserva procedencia de slot/paso/repetición y métrica individual, incluso cambios normal/tresillo. compile_bank reutiliza el codec Commander existente; enlace preparado pero no ejecutado en esta ronda por falta de la fuente del codec en el árbol local.
- Transport y clocked_track: reproducción offline a partir de eventos completos con índice de muestra, reloj MIDI de 24 PPQ, fuente DIN o USB lógica seleccionada explícitamente. Start reinicia, Stop libera gate, Continue retiene posición sin reactivar nota cerrada. Rechaza pulsos de reloj seleccionados duplicados en una muestra. Sin acceso a puertos reales, sin parser de flujo, sin asociación automática con la configuración de VirtualDevice.
- internal_track: cálculo de pulsos mediante Fraction; 6/8 pulsos por paso normal/tresillo según política anterior. Gate cuantizado a pulsos (no temporización analógica), slide y tie entre patrones, final finito, sin bucle. Devuelve segmentos contiguos y traza MIDI, no WAV ni recibo universal. En eventos de transporte simultáneos se usa el orden de entrada y último estado de esa muestra; no permite representar submuestras. La salida se limita a la ventana solicitada; no emula timeout de reloj físico. No cambia el scheduler de sesiones existente. Adaptación al render nativo (límite 4096 segmentos), panel y Track Mode físico pendientes.
## Ejemplo
~~~python
from td3mo.track import SCHEMA, internal_track
track = dict(schema=SCHEMA, entries=[dict(group=0,slot=0,repeats=1),dict(group=0,slot=1,repeats=1)])
patterns = {(0,0):dict(steps=[dict(time='note',note=36,slide=True)],triplet=False),
            (0,1):dict(steps=[dict(time='note',note=43,accent=True),dict(time='rest')],triplet=True)}
result = internal_track(track,patterns,bpm=120,sample_rate=48000)
~~~
Caso comprobado: 22 pulsos = 22000 muestras, slide a muestra 6000, cierre de nota a 10000, 22000/48000 s totales. No se generó audio.
## Evidencia local
Python 3.13.5. Árbol local mínimo: copias de device.py, midi_input.py, native.py, interop.py, native_evidence.py, virtual.py y cuatro tests existentes de TD3-INT-002 más los dos archivos nuevos. Todos los blobs de dependencias y tests históricos locales coinciden con la rama candidata. python -m unittest discover -s tests -q: 40 PASS, 0 FAIL, 0 SKIP, 0.019 s; python -O -m unittest discover -s tests -q: 40 PASS, 0 FAIL, 0 SKIP, 0.020 s. 12 pruebas nuevas de Track + 28 anteriores. Blobs exactos publicados y ejecutados: td3mo/track.py 1dff369052fe3a898a46c58014783b4ba3384c16; tests/test_track.py de9c2306d0753ac0c8b13679eb5ceff77894630c.
Total esperado si se integra: 90 tests (78 base + 12); no afirmar ejecución conjunta de 90. DNS de GitHub local sigue bloqueado (git ls-remote exit 128); no recompilación Acid-303 ni ejecución del codec en esta iteración. Prueba física, integración FM1 y validación de todo el conjunto pendientes. No release ni workflows nuevos ni cambios a main.
