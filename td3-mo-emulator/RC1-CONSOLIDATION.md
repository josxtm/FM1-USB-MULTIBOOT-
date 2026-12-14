# TD3-RC1-INT-003 — Candidata consolidada
Fecha: 2026-12-14 UTC. No release estable, no autorización física.
## Procedencia
- CODEXJOS #251: 9eb775fadd47e96b5696072c61821afde101308c, base de la rama; 88/88 pruebas por modo según sus logs, conserva protección de recorte, pines, guía y evidencias.
- DOTJOS #250: f623b04946d886571ff2d41d674bae5071cb2853, siete archivos nuevos importados con igualdad de Git blobs. README, HISTORY y KNOWN_ISSUES incorporan sus adiciones sobre la documentación de CODEXJOS.
- Director #249/#252: 978960ff12ef16d902ed74f6617a26d4059b270b / 21530261460f93ec2a51e7e0de798976b8e61d1a, ocho archivos nuevos importados con igualdad de Git blobs.
- Recuento de descubrimiento esperado: 88 tests históricos según registro de CJ-002 + 8 universal + 12 track + 7 panel + 7 track_audio = 122. No se considera 122 PASS por sumar resultados de ramas.
## Ejecución independiente local
Python 3.13.5. Árbol mínimo de 54 tests y sus dependencias; se aplicaron las diferencias de CODEXJOS, verificando los blobs contra la candidata: interop.py 5a1a255007752a92bbaf6d3ad2069acb8e8b4186, native.py edfe7da43863c1c7710daf26ddb0bd897a5440cf, native_evidence.py 49cd38fac51cd2b9fd1c6c22c7ff9f17faf53751, session_json.py 6e96456647e19368d20a64c35b4e7e27413d9512, virtual.py f16ad51a58dec713a26f3f15134ca0edccb88989. Resto de archivos locales coincide con los blobs publicados en entregas previas. python -m unittest discover -s tests -q: 54 PASS (0.030 s), Python -O: 54 PASS (0.033 s), 0 fallos/omisiones en ese subconjunto.
El nuevo tools/check_rc1_track.py (blob 471ceaa7e20075cd89fed43fab0e9e864baf27a1) se ejecutó en ambos modos con --backend reference, sin --with-bank. Reloj interno y MIDI USB lógico dieron la misma traza; audio repetido idéntico, 22000 muestras a 48 kHz, pico 14667 PCM16, 0 recortes. Ambos directorios de resultados coinciden mediante diff -rq. Recibo exacto en evidence/TD3-RC1-INT-003/reference-track-acceptance.json (SHA256 b58638f015a74fde48587b3992a84859931fcfb847f1b92984349739ce10677f); WAV ad03f97ac8771951c9fe226aa963087f4e5952f8a6c83ab3bec2b84ab21f76c3, traza d5b21e5aab6c7d33bf17a13eb27bce6f305c2ac69851d71ba0f9347817807b22. El recibo etiqueta bank_read_checked=false. No se distribuye WAV nuevo ni binario.
## Puerta de aceptación pendiente
Desde td3-mo-emulator, con checkout original y entorno reproducible de LINUX-RC1.md:
~~~sh
sh tools/validate_rc.sh output/rc1-consolidated
~~~
El script conserva los pines históricos, exige exactamente 122 pruebas sin skips por modo, reconstruye las sesiones originales y coteja el recibo universal. Añade la prueba real de banco->snapshot->normalización->panel->pista->WAV con ambos backends y Python normal/-O, comparando resultados de cada backend por separado. El tramo --with-bank y la prueba con Acid-303 todavía NO EJECUTADOS por el director; Git HTTPS local exit 128 (DNS). No se rebajan las exigencias de pines si falla el build.
## Límites
- El flujo de banco preparado solo lee patrones de la memoria persistente al panel; no implementa escritura bidireccional del panel al banco original. Track Mode sigue experimental.
- El escenario universal es una propuesta con dos planes FM1 y tres sumideros lógicos, no ejecución simultánea de tres motores. El contrato FM1 v1 sigue rechazando TD-3-MO.
- Calibración física, USB SO, puertos eléctricos, Filter In/FM/CV y paridad exacta de firmware no acreditados. No cambios a main, consumidores, ramas de origen, permisos ni workflows.
- No declarar RC1 aceptada hasta obtener logs conjuntos, recibos, huellas y revisión. Mantener separada esta rama de las entregas originales.

## Actualización TD3-RC1-INT-004
El bloqueo del códec se resolvió por reconstrucción exacta verificada. Prueba --with-bank de referencia PASS en normal/-O, recibos idénticos. BankPanel conecta la edición lógica al banco virtual persistente, valida relectura y conserva slots ajenos. Regresión local ampliada 66/66 por modo (54 anteriores, 2 tests históricos del códec, 10 nuevos). Puerta integral actualizada a **132 tests**, todavía pendiente, además del render de pista nativo. [Informe y evidencias](docs/TD3-RC1-INT-004.md). Las secciones anteriores son históricos, no el estado vigente.

## Actualización TD3-RC1-INT-005
Regresión consolidada: 132 descubiertas, 121 PASS, 0 FAIL, 11 SKIP exclusivamente de Acid-303, normal y -O. LINK y contrato FM1 exactos recuperados; escenario universal reproducido con su SHA histórico. [Informe](docs/TD3-RC1-INT-005.md) · [normal](evidence/TD3-RC1-INT-005/normal.log) · [optimizado](evidence/TD3-RC1-INT-005/optimized.log). Puerta estricta no superada hasta ejecutar las 132 sin skips y pista nativa. Los estados anteriores son históricos.

## TD3-CJ-003 · Cierre de la validación virtual

El 14 de diciembre de 2026 se ejecutó `sh tools/validate_rc.sh output/rc1-final` sin cambios sobre la revisión `39652299480b777ae4f434782d6b01502ee2d37d`. **132/132 PASS por modo, 0 FAIL, 0 ERROR, 0 SKIP.** Pista Acid-303 con banco de 64 posiciones, 22 000 muestras a 48 kHz y cero recortes. Se verificó adicionalmente la recarga desde disco mediante BankPanel. [Informe final y huellas](evidence/TD3-CJ-003/README.md) · [Log del procedimiento](evidence/TD3-CJ-003/validation.log). Este resultado resuelve los pendientes virtuales de INT-005 y mantiene los límites de calibración y admisión FM1.
