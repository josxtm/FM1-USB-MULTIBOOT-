# TD3-INT-001 — Consolidación candidata
2026-12-14 UTC. No release ni alta de destino.
## Entradas verificadas
- CODEXJOS #247: 5529bb13471976e75ae3688db8387640648b4b89 (base de esta rama, conserva sus commits, artefactos y licencia). Su log registra 41/41 PASS, 20 controles, 43 renders, compilaciones reproducibles y audio nativo. No se repitió el build por el director.
- DOTJOS #246: 30d26d968b0007e07537106bd8bd452359f57c71. Siete archivos nuevos transferidos con igualdad de Git blobs. README, HISTORY y KNOWN_ISSUES: adiciones exactas desde la base común, reconciliadas sobre los documentos de CODEXJOS.
- Director #245: ca8c5b5d9e876995e87bf3c1875bbea4fe56f3d3. Cinco archivos nuevos transferidos con igualdad de Git blobs. Repetición local de 16/16 tests PASS en Python 3.13 (0.019 s); cinco blobs de fuente/pruebas coinciden con Git, incluido virtual.py de la base.
## Comprobación independiente de evidencia de audio
Lectura binaria desde el conector GitHub del WAV de TD3-CJ-001; 192044 bytes, RIFF WAVE mono PCM16, 48000 Hz, 96000 muestras, pico absoluto 7648. SHA256 d8a0d73da4a84cc5ca36becfd1f730f43b816162522179f13f7c19ca599b3394 coincide con el manifiesto y el informe. Cálculo SHA256 independiente en el entorno de lectura, autoprueba vector abc PASS. Esto comprueba el artefacto publicado, no reproduce la síntesis ni certifica el ejecutable.
## Puerta de integración
- Pruebas distintas esperadas: 66 = 30 base + 11 CODEXJOS + 9 DOTJOS + 16 director. NO EJECUTADAS juntas. Los resultados de origen no se suman como un PASS de integración.
- Desde td3-mo-emulator: compilar según README; definir TD3MO_NATIVE, TD3_LINK_SOURCE y TD3_FM1_CONTRACT (fuentes exactas y SHA-256 en docs/TD3-DJ-001.md); ejecutar python -m unittest discover -s tests -v y python -O -m unittest discover -s tests -v, registrar PASS/FAIL/SKIP, SHA del ejecutable y árbol. Criterio: cero fallos, cero skips, conservar reproducción de ambos fixtures. El entorno del director sigue sin resolver github.com (git ls-remote exit 128); no se cuenta como fallo de compilación.
- Interop admite solamente referencia, no native; FM1 v1 rechaza TD-3-MO. Mantener abstención hasta añadir perfil independiente revisado. No modificar consumidores ni rutas CHO.
- TD3-007: recortes posibles en ganancia extrema; conservar métricas F32 y avisos. Calibración física, USB SO, Track Mode y verificación eléctrica pendientes.
- Revisar licencias y alcance antes de fusión. No distribuir binario externo. Esta rama no modifica main ni ramas originales de agentes.
