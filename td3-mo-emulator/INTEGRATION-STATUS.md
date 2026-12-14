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

## TD3-INT-002 — verificador de recibos nativos
La CLI td3mo.interop acepta recibos del backend external_native_unverified solo con dos pines externos: informe y ejecutable. Valida la identidad y los 20 controles con los valores por defecto del adaptador native, frecuencia 44.1/48/96 kHz, coherencia de recortes y picos F32/PCM16, y las comprobaciones WAV/MIDI/Sync existentes. No ejecuta binarios, no autentica el ejecutable ni relee el F32 (solo se registra el digest), no certifica hardware. Conserva exactamente la forma de salida de referencia y native_v1_eligible=false. El alcance es verificación de recibo, no alta FM1.
Evidencia independiente: se recuperó interop.py original con blob aefefce82a20ff22aedcfa7f2e72e8c801d018ed y native.py 080b993f9b08993f042805cccf36d3432f87c2f4. Python 3.13: en árbol mínimo local, 28/28 PASS normal (0.020 s), 28/28 PASS -O (0.053 s), 0 skips. 12 pruebas nuevas de validación de metadatos/recibos sintéticos (no renders Acid-303), más 16 digitales de TD3-DIR-001. Blobs exactos publicados y ensayados: interop.py fe3a88d272e9187129bc604d3501abbdd32a13e3; native_evidence.py 2cae95b55a173263bf3f5157ea5c653731e4f3de; test_native_evidence.py a0ee422425eedf9162456d1b237c8bf45c2f789b; test_interop_native.py 2481e96edf64560d4c530bd8ca0db3750b2744b2. Los cinco blobs digitales coinciden con #245. La suite integral esperada aumenta a 78 pruebas; NO EJECUTADA como conjunto. Git HTTPS local exit 128 (DNS); faltan compilación independiente y fuentes completas para repetir todo. La interop del recibo nativo real aún requiere una sesión completa con trace.json; el WAV publicado ya fue verificado en TD3-INT-001. No se modifican otros módulos, ramas de origen, main ni workflows.

## TD3-CJ-002 · v0.1.0-RC1 · 2026-12-14 UTC

Se completó la puerta conjunta sobre la cabeza `5f9ca9c` de la PR #248. Pasaron 78/78 pruebas tanto en Python normal como con `-O`. La RC1 `afa7c7a` pasó 88/88 en cada modo, sin fallos ni omisiones. Se usaron ambos consumidores fijados y el build nativo real. La verificación por pines de las sesiones nativa y de referencia, la reproducción del WAV y la comparación de trazas se completaron. [Registros y resultados](evidence/TD3-CJ-002/README.md) · [Procedimiento Linux](docs/LINUX-RC1.md).

Esta evidencia sustituye las anotaciones históricas de ejecución conjunta pendiente. La admisión a FM1 v1, la integración física y la publicación estable quedan fuera de esta validación.

## TD3-RC1-INT-003
Las 78 pruebas previas se ejecutaron íntegramente por CODEXJOS y su entrega supera 88 por modo. La rama consolidada contiene las aportaciones nuevas de DOTJOS y el director. Puerta actual: 122 tests previstos, sin omisiones, más comprobaciones de pista nativa y escenario universal. Regresión local parcial 54/54 y pista de referencia reproducible; ver [consolidación](RC1-CONSOLIDATION.md). No afirmar aceptación integral.

## TD3-RC1-INT-004
Recuperado códec exacto, lectura del banco con referencia validada y edición lógica de patrones integrada mediante BankPanel. 66/66 tests locales en normal/-O. Puerta vigente 132 por modo; no ejecutada íntegramente. [Evidencias](docs/TD3-RC1-INT-004.md).

## Actualización TD3-RC1-INT-005
Regresión consolidada: 132 descubiertas, 121 PASS, 0 FAIL, 11 SKIP exclusivamente de Acid-303, normal y -O. LINK y contrato FM1 exactos recuperados; escenario universal reproducido con su SHA histórico. [Informe](docs/TD3-RC1-INT-005.md) · [normal](evidence/TD3-RC1-INT-005/normal.log) · [optimizado](evidence/TD3-RC1-INT-005/optimized.log). Puerta estricta no superada hasta ejecutar las 132 sin skips y pista nativa. Los estados anteriores son históricos.

## TD3-CJ-003 · Validación final virtual · 2026-12-14

**PASS** en la revisión consolidada `39652299480b777ae4f434782d6b01502ee2d37d`. Las 132 pruebas pasaron en Python normal y optimizado, sin omisiones. El render nativo con banco y las comparaciones de audio, recibos y trazas se completaron. [Resultados y reproducción](evidence/TD3-CJ-003/README.md). El contrato FM1 v1 sigue sin admitir TD-3-MO. Sin release ni acreditación física.
