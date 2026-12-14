# TD3-DIR-003 — Panel semántico y audio de pista
Fecha 2026-12-14 UTC. Base TD3-DIR-002 (978960ff12ef16d902ed74f6617a26d4059b270b, PR #249). Entrega independiente.
## Alcance
- Panel headless: cuatro modos semánticos Pattern Play/Write y Track Play/Write; selección grupo/slot, escritura validada de patrones normalizados y pistas experimentales, interbloqueo durante transporte, reloj interno o DIN/USB lógico, indicador Gate y cursor de paso. No replica pulsaciones físicas, otros LED ni gestos del firmware. El panel tiene una copia de sesión de los patrones suministrados; la escritura no altera el banco SysEx persistente ni otros consumidores. No emula reloj Trigger, ni gestiona recepción de notas durante reproducción.
- Panel.preview genera traza de pista a reloj interno con frecuencia de muestreo explícita; Panel.receive maneja transporte MIDI externo sin render en tiempo real.
- track_audio.render_trace valida segmentos contiguos, flags, duración, coherencia MIDI y frecuencia de muestreo. Produce WAV PCM16 mono y recibo propio td3mo.track.audio.experimental.v1 con SHA256, pico, recorte y controles efectivos. Reutiliza DSP existente; referencia explícita o ejecutable nativo explícito, sin fallback. El límite de 4096 segmentos del motor nativo se conserva. No pretende ser el recibo td3mo.session.v1 ni un perfil FM1 aceptado.
## Ensayo reproducible
~~~python
from td3mo.panel import Panel
from td3mo.track import SCHEMA
from td3mo.track_audio import render_trace
p=Panel({(0,0):dict(steps=[dict(time='note',note=36,slide=True)],triplet=False),
         (0,1):dict(steps=[dict(time='note',note=43,accent=True),dict(time='rest')],triplet=True)})
p.select_mode('track_write')
p.write_track(dict(schema=SCHEMA,entries=[dict(group=0,slot=0,repeats=1),dict(group=0,slot=1,repeats=1)]))
p.select_mode('track_play')
wav,report=render_trace(p.preview(),48000,'reference')
~~~
Ejecutado localmente: 22000 muestras, 48000 Hz, 44044 bytes WAV, pico PCM16 14581, 0 recortes. SHA256 WAV 87da8f1ab2a7a1b62e32d38696ba188761c4652d1fe95528bd3453865a9800d1; traza canónica d5b21e5aab6c7d33bf17a13eb27bce6f305c2ac69851d71ba0f9347817807b22. Motor de referencia aproximado, no Acid-303. No se publica el WAV.
## Pruebas y evidencias
Python 3.13.5; 54/54 PASS normal y -O, 0 FAIL, 0 SKIP, ambas 0.032 s en reejecución final. Árbol local mínimo: 40 pruebas de TD3-DIR-002/INT-002/DIR-001 y 14 nuevas (7 panel, 7 audio). Dependencias locales verificadas mediante git hash-object; reference.py coincide con blob 5d19e54e2c12c311e6b83d1c25c9c7a04fed0dcf. Nuevos blobs ejecutados y publicados: panel.py c16a1dd10dd587a0e54f58fc4224c4fd047a34a5; track_audio.py b2dd041c3c5c6551adb9a1821236ebea43bfea21; test_panel.py abb1b67ce27a9585ba4c03a5ab6d2789b6da710a; test_track_audio.py ca9fbcd00ff35734bd329351e9072b80936b5c77.
El test de conversión nativa usa un doble explícito (F32 sintético), no ejecuta Acid-303; prueba de ejecutable ausente verifica ausencia de fallback. No recompilación ni ensayo nativo de pistas. Git directo en entorno director sigue bloqueado por DNS (exit 128). Falta integración de banco SysEx con panel, render de reloj externo, verificación nativa y regresión completa. Total previsto antes de nuevas aportaciones de los agentes: 104 tests (90 + 14), no ejecutados conjuntamente. No cambios a main, consumidores ni ramas de agentes.
