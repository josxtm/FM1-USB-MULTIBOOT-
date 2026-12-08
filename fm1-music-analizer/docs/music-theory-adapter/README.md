# FM1 MUSIC THEORY → MUSIC ANALIZER: adaptador diagnóstico 1.0

2026-12-08. F04 preparada, no integrada en el maestro privado ni aceptada como nueva fase STEPPA. Referencia FM1 UNIVERSE v1.2.0 y corte 307; no modifica transcripción stock, separación ni política de selección.

## Reproducción
Desde la raíz del repositorio con acceso a Git, recuperar la dependencia canónica (no duplicar su mantenimiento):
```sh
git fetch origin docs/fm1-practice
cd fm1-music-analizer/docs/music-theory-adapter
mkdir core
git show 351ed22461f799ab8ef0a514fbf0cd60a139e9ac:fm1-practice/knowledge-base/music-theory-core/engine.py > core/engine.py
git show 351ed22461f799ab8ef0a514fbf0cd60a139e9ac:fm1-practice/knowledge-base/music-theory-core/build_catalog.py > core/build_catalog.py
git show 351ed22461f799ab8ef0a514fbf0cd60a139e9ac:fm1-practice/knowledge-base/music-theory-core/source.zlib.b64 > core/source.zlib.b64
python core/build_catalog.py
python test_adapter.py
python adapter.py notas.csv --pitch midi --start inicio --end final --out diagnostico.json
```
Cabeceras del CSV de ejemplo ficticias: comprobar las reales en maestro. Los eventos deben ser tonales, tiempos en segundos, MIDI entero 0..127. No inferir percusión ni convertir unidades sin evidencia. No sobreescribir entrada/salida existente. Solo Python estándar; Windows MSI no probado. El catálogo queda fijado por SHA-256 d9e08c1ff738dbce5a01c3ca750c952b1ad718483b292dd8dd468b33b669f424.

## Resultados y límites
11 pruebas sintéticas locales PASS (incluidas 12 transposiciones mayores y caso de inversión), código y tests con blobs idénticos a los archivos ensayados. El adaptador segmenta por fronteras de eventos; devuelve candidatos exactos de clases simultáneas, bajo por nota activa mínima, y escalas compatibles con el conjunto global, no tonalidad. Umbral por defecto 80 ms y tres clases distintos para acordes, cinco clases para escalas: decisiones experimentales no calibradas. Mantiene ambigüedad, no selecciona; confidence:null / BLOCKED_FOR_SELECTION. No certifica precisión en audio, corpus independiente, ni incorporación a producto. No cambia fase STEPPA, permisos o AUTO-RESOLVED. Siguiente paso: responsables de MUSIC ANALIZER prueban contra CSV real y reserva etiquetada, sin alterar motor.

CORE publicado y fusionado en base central por [PR #179](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/179). 
