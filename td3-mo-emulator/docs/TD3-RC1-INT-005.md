# TD3-RC1-INT-005 — Regresión consolidada sin ejecutable nativo
2026-12-14/15. Código ensayado: bdd3dd5b7261c326ad233f591f25389361f3f7f9, PR #253. Python 3.13.5, Linux, reconstrucción local por lectura del conector de los archivos originales, cotejo de blobs Git. No cambios funcionales.
## Dependencias recuperadas
- LINK midi_engine.py, revisión 0f46056aa9df9de41c968295cf115b80001d48a5, blob b93da399df759046a5835cdad007384d736f69f0, SHA256 1d9ffcc1799e01f9438464e9918197338e665fec509135d557d54386262e8ced.
- FM1 lab_contract.py, revisión ec7ea14f3c18e4c8ec4b75cd1da2f06454b3bbee, blob 54d9d57b041165db19ce379c94ce163bcba85187, SHA256 c12cc677cbe53a5a2758c3e2d56d01430bbddaee07613b6137aae566691e0e15.
Ambos pines reproducidos exactamente. Código externo solo en entorno local de pruebas, no copiado a consumidores ni nuevas rutas.
## Resultados
Con las variables TD3_LINK_SOURCE y TD3_FM1_CONTRACT apuntando a las fuentes fijadas, y TD3MO_NATIVE sin definir:
- python -m unittest discover -s tests -v: 132 descubiertas, 121 PASS, 0 FAIL/ERROR, 11 SKIP, 6.973 s.
- python -O -m unittest discover -s tests -v: 132 descubiertas, 121 PASS, 0 FAIL/ERROR, 11 SKIP, 7.802 s.
Registros originales reconstruidos byte a byte desde la salida local, con igualdad de Git blobs. normal.log SHA256 8f568b86ac2927126351062011948678e1cdb536c6202653bcf16799b254bb1c; optimized.log SHA256 9c299ffe724661ab2483f52eab6aa8e329977f8b3347d4a94c4a33ae958c7109. El único cambio entre registros es la duración. Las 11 omisiones son ocho Acid303Tests y tres ReleaseCandidateTests que requieren TD3MO_NATIVE. No hay omisiones por LINK/FM1.
## Reproducción del escenario
Render de referencia 96000 muestras, 48 kHz, pico PCM16 14659, 0 recortes. WAV 729d55d6dff194d3682843a4dc5c289d226900058f6f7703dbcf8a20ed02d4ba; informe c50fd157324a2863bedf0911c11b8b817d863a09ee5fb7e3439b713ef601dabd; traza d86438a17c868454dd5c90212744dbcde63148994926a8ddc5a23212ab88944b. Todos coinciden con TD3-DJ-001/002 y CJ-002.
Recibo universal normal y -O idéntico: SHA256 ec1002b652e5c8c06a53b3749b5acfd3aa5106c79dd40a55869bd92f939eb839, coincide con evidencia de DOTJOS. Estado VERIFIED_OFFLINE_PROPOSAL, 96 pulsos por sumidero, error digital 0 muestras, physical_tx_attempts=0, cho_registered=false. Los dos perfiles FM1 siguen PLANNED_NOT_EXECUTED; no se ejecutaron motores FM1.
## Pendiente
Git directo continúa exit 128 (Could not resolve host github.com). No se ha compilado o ejecutado Acid-303 en esta iteración. Falta puerta estricta completa de 132 sin omisiones, incluidos los renders de pista con banco y Acid-303, pines históricos, recibos y revisión. Mantener borrador #253 y ejecutar desde entorno de CODEXJOS con acceso a fuentes:
~~~sh
cd td3-mo-emulator
sh tools/validate_rc.sh output/rc1-final-int005
~~~
No modificar criterios ni sustituir motor por referencia. Sin release, sin cambios a main ni consumidores; no implica calibración física ni admisión FM1 v1.
