# Historial y changelog
## Unreleased — 2026-12-14
Añadido: estructura headless, guion F00–F10, contrato de capacidades, registro de candidatos, incidencias y tests de contrato. Base main 11d3ecb6d285c854a27979e99fe929cd6a28c0ad.
No hay release, binario, artefacto privado ni firmware. El motor y hardware no se ejecutan. Las pruebas deben registrarse con evidencia posterior; ausencia de registro = NO ACREDITADO. No se crea workflow ni se cambian permisos. 

## F00 — verificación local 2026-12-14
Fuente: 316d5b1b26190254e0a7be4196128052322c1c46. Copia local reconstruida a partir de lectura GitHub, verificada con git hash-object: __init__.py 3d907427d130c1466fe614eeba97ac9f643c30e2; __main__.py e668d57d7067714938341ca6e5a75f9506858418; test_contract.py 7e3d2a417119b67087ee9eb5ecea911135c28a3d.
Python 3.13.5; python -m unittest discover -s tests -v: 3 PASS, 0 FAIL, 1.680 s. python -m td3mo capabilities: JSON correcto, infrastructure_only, hardware_access=false, 10 capacidades planned. Motor, CI y hardware: no ejecutados. Fuentes candidatas: 9, JSON recuperado y parseado. F00 técnica validada localmente; alta central pendiente.

## F01–F09 — prototipo offline parcial — 2026-12-14
Python 3.13.5, GNU g++ 14.2.0. Reconstrucción local de archivos propios, verificada por blobs Git: virtual.py a0d84fdf71c3e5f94162168039769845cd5eab33; test_virtual.py 8dd2376dab3a21290cceb1e7365e691b4af82a1f; reference.py 5d19e54e2c12c311e6b83d1c25c9c7a04fed0dcf; test_reference.py 55ebec3efb3fa0d4d00abb7985a7a86c118f8de3; __init__.py 45d2e326b905818d9a2610fe122b1813ccc2fd19; test_contract.py 5896428f7e2f1dcd682add959b1dce5f918db9d3.
12 tests locales PASS, 0 FAIL, 1.978 s (3 contrato, 6 banco/secuenciador/MIDI, 3 DSP diagnóstico). Dos tests adicionales de codec upstream preparados, no ejecutados en runner. No confundir 64 slots sintéticos con patrones de fábrica.
Fixture diagnostic.json: render WAV mono PCM16, 48000 Hz, 96000 muestras, 2 s, pico 14659/32767; 20 segmentos y 16 eventos MIDI; SHA-256 WAV 729d55d6dff194d3682843a4dc5c289d226900058f6f7703dbcf8a20ed02d4ba. Resultado temporal de QA, no release ni artefacto musical de usuario; reproducible con fixture publicado. DSP aproximado no es Acid-303.
Script native: sh -n PASS; ejecución real sh tools/build_acid303.sh /tmp/td3-acid-checkout /tmp/td3-native-result EXIT 128, fatal: Could not resolve host: github.com. No compilación nativa ni pruebas físicas. Código MIT externo copiado sin cambios, licencia preservada, igualdad de blobs comprobada. No ejecución del códec acreditada. No se crean workflows nuevos. Main sin cambios por esta ejecución.
