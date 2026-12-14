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

## F02/F03/F05/F06 — clock and native bridge — 2026-12-14
New 9 tests PASS, 0 FAIL (6 sync, 3 native request validation; separate from 12 earlier tests, no full suite rerun). Two smoke assertions PASS with local C++ stub: payload output length and trailing-data rejection; stub deliberately emits zeros, no real audio. Python and C++ source blobs checked against local: sync.py b03ceee010d9676754902826cca5cdfc28946566; test_sync.py c44a22012b2eb0ae8600c7399f3d1e5098d7d8da; native.py 262d8c619c2019cdb11060942fb1d71927125532; test_native.py aeb9f80e9b88f6ff6ccf06e16460f22bac4805d9; native_voice.cpp 8f14bb4bec761f72c67916f9ac55fc03158bcded. Source manifest contains nine verified upstream blob IDs. Direct git DNS failure reproduced; archive/raw download attempts unavailable. Native compile and upstream Commander codec execution still not accredited; no workflow or hardware access. No distribution of native binary.

Final regression of updated capability contract: 12/12 PASS (9 new sync/native tests + 3 rerun contract tests), 1.525 s. Verified Git blobs: __init__.py 85daed2d068a20b27e1bff255b78ddbe1d9f5a93; __main__.py e668d57d7067714938341ca6e5a75f9506858418; test_contract.py ecd4821749a8126b854cd1970c2bf4c3695d7b7c. Across sessions 21 distinct tests passed; not a single full-suite run. Two original codec tests remain unexecuted.

## F04/F05/F08/F09 — sesión integral y desbloqueo del codec — 2026-12-14
Python 3.13.5. Reconstrucción exacta de fuente TD-3 Commander (666 líneas, 23597 bytes; Git blob b7fce58fbe698b652bd13fb70d41883d8287ddb2) y adaptador 90a69ff351d2ddd801bf00b87c9bb8c69361c459; tests originales del adaptador PASS (2). Suite completa en una sola ejecución: python -m unittest discover -s tests -v, 30 PASS, 0 FAIL, 1.568 s. Incluye siete tests de sesión nueva; equivalencia WAV/trazas para patrón sintético escrito y leído en VirtualBank como SysEx vs pasos, y rechazo de trama inválida o doble entrada. No hardware ni dataset de fábrica. Identidades ejecutadas: run.py 8227e8ec6116fad6de8df51cace95144513dd5ab; test_run.py 25541a2c68ec36e71302025988316b65703b9754; __init__.py 0023514b8f80513f252484677b56cf423a4efa91. Fixture diagnostic.json 5a5810bb08d92ef5367f4afd2db55c19ea9dac95. Sesión reproducible: python -m td3mo.run fixtures/diagnostic.json output/session --backend reference. Resultado 48 kHz, 96000 muestras, 2 s, pico 14659 PCM16, 0 clips; WAV SHA256 729d55d6dff194d3682843a4dc5c289d226900058f6f7703dbcf8a20ed02d4ba (idéntico al render anterior), trace.json d86438a17c868454dd5c90212744dbcde63148994926a8ddc5a23212ab88944b, report.json c50fd157324a2863bedf0911c11b8b817d863a09ee5fb7e3439b713ef601dabd. Resultados temporales QA, no release. Acid-303 sin compilación real, no workflow nuevo ni integración de producto ajena.

## TD3-CJ-001 · ejecución nativa · 2026-12-14 UTC

Rama `feat/td3-mo-codexjos-native` desde `feat/td3-mo-emulator-lab` en `891eacdd465ad21ab5b5cd6796ba437070cb77ea`. Consultados inventario y FM1 UNIVERSE de main `11d3ecb6d285c854a27979e99fe929cd6a28c0ad` y alta documental propuesta en PR #244. Evidencias específicas de este módulo, sin nuevo destino CHO, entregable privado ni cambios en main o workflows.

La consulta y clonación iniciales fallaron con `Failed to connect to proxy port 8080`. La conexión Git HTTPS autorizada recuperó Acid-303 `a4b6d227000abaac707228fcf0f5f448b2519a92`. Compilación local sin parches ni dependencias adicionales. Añadidos cotejo automático de los nueve blobs, métricas F32 previas al recorte, aislamiento de ajustes experimentales de entorno, patrón nativo y análisis repetible. Actualizado el estado de capacidades y su prueba. Se documenta TD3-007 por recorte a ganancia elevada.

Antes de los cambios pasaron las 30 pruebas existentes. Con el ejecutable explícito pasaron [41 de 41](evidence/TD3-CJ-001/tests.log), sin omisiones. Sin esa variable se omiten ocho integraciones. [Registro técnico, entorno, hashes y límites](evidence/TD3-CJ-001/README.md) y [comandos](README.md). La validación es local. Queda abierta la caracterización física, fuera del alcance de esta directiva.

## TD3-DJ-001 · 2026-12-14 UTC
- Auditoría independiente y adaptador de relectura offline a partir de `891eacdd465ad21ab5b5cd6796ba437070cb77ea`. 30/30 base, 39/39 normal y -O con referencias exactas de LINK y Emulator Lab. [Evidencia y reproducción](docs/TD3-DJ-001.md).
- Sin cambios al motor existente, perfil nativo, firmware, otros módulos ni workflows; física y ejecución Acid-303 no evaluadas.

## Consolidación candidata — TD3-INT-001
Importación exacta de siete archivos de DOTJOS y cinco del director, encima del commit de CODEXJOS. Los tres documentos compartidos incorporan las adiciones de DOTJOS preservando las de CODEXJOS. La prueba digital 16/16 fue repetida localmente; no es una regresión integral. Ver INTEGRATION-STATUS.md.

## TD3-INT-002 — extensión del verificador
Añadido native_evidence y soporte opt-in de pines nativos a interop, sin alterar la salida del backend reference. 12 pruebas sintéticas nuevas y 16 digitales repetidas conjuntamente: 28/28 PASS en modo normal y -O. Suite de integración esperada 78, pendiente de ejecución completa. Ver INTEGRATION-STATUS.md para huellas, alcance y limitaciones.

## TD3-CJ-002 · v0.1.0-RC1 · 2026-12-14 UTC

Rama `feat/td3-mo-codexjos-validation` sobre PR #248 en `5f9ca9c6f455c83b9aa3e16db20684e39206d48d`. Inventario y FM1 UNIVERSE de main sin cambios en `11d3ecb6d285c854a27979e99fe929cd6a28c0ad`. La consulta inicial de Git falló con `Failed to connect to proxy port 8080`. La conexión HTTPS autorizada recuperó la candidata y las dos revisiones de prueba. Se reutilizó el checkout limpio de Acid-303, se comprobaron nueve blobs y se recompiló.

Se reprodujeron las 78 pruebas originales y se añadieron diez regresiones. Se alinearon las reglas de entrada entre el productor y el verificador, se optimizó la conversión PCM16 y se añadió protección opcional de recorte. Nueva [guía Linux](docs/LINUX-RC1.md) y [ejecución completa](evidence/TD3-CJ-002/README.md) con 88/88 pruebas por modo, sesión nativa, traza, logs, mediciones y hashes. Resultados locales del módulo, sin cambio de contrato central, destino CHO, automatizaciones, distribución de binarios ni publicación estable.

## TD3-DJ-002 · 2026-12-14 UTC
- Propuesta de envoltorio externo compatible con FM1 v1; perfil TD-3-MO de referencia, dos roles FM1 planificados y un reloj verificable en memoria.
- Ocho pruebas nuevas: 78 PASS / 8 SKIP en el conjunto (normal y -O). Los casos nativos quedan pendientes, sin repetir compilación. [Reproducción](docs/TD3-DJ-002.md).

## TD3-RC1-INT-003 · Consolidación final candidata
Rama independiente basada en TD3-CJ-002 (9eb775fadd47e96b5696072c61821afde101308c). Importación exacta de siete archivos TD3-DJ-002 y ocho TD3-DIR-002/003, conservando el código estabilizado y todas las evidencias. Los tres documentos compartidos incorporan las adiciones de DOTJOS y estos apuntes. Regresión conjunta de 122 tests pendiente; no release. Ver RC1-CONSOLIDATION.md.

## TD3-RC1-INT-004 · Banco y panel bidireccionales
Recuperado códec exacto por conector. Prueba de pista de referencia con banco PASS, normal y -O. Añadidos BankPanel y diez tests; regresión parcial 66/66 por modo, incluye dos tests históricos Commander. Nueva puerta integral 132, pendiente. [Evidencia](docs/TD3-RC1-INT-004.md).

## TD3-CJ-003 · Validación integral de RC1 · 2026-12-14 UTC

Rama `feat/td3-mo-codexjos-final` desde la PR #253 en `39652299480b777ae4f434782d6b01502ee2d37d`. Inventario y FM1 UNIVERSE de main en `11d3ecb6d285c854a27979e99fe929cd6a28c0ad`. La consulta inicial de Git devolvió `Failed to connect to proxy port 8080`. La conexión HTTPS autorizada recuperó la candidata. Se recompiló Acid-303 y se ejecutó el procedimiento original sin modificar los criterios. Pasaron 132/132 pruebas en cada modo, incluidos los once casos omitidos en INT-005. La pista nativa se reprodujo desde el banco persistente. [Registro, entradas, logs y SHA-256](evidence/TD3-CJ-003/README.md). Evidencia local del módulo, sin alta CHO, cambios de consumidores ni release.

## TD3-PUB-001 · 2026-12-15 UTC
Normalización documental RC1 conforme a FM1 DOCUMENTATION STANDARD v1.0; actualización del guion, arquitectura, límites, entrada y protocolo de mantenimiento. Evidencia funcional: CJ-003 y RC1-ACCEPTANCE.md (132/132 por modo; 16/16 hashes auditados). No nueva compilación, versión, release, automatización ni integración de producto. Alta/aviso del universo mediante PR documental #244; acuses y archivo privado pendientes de verificación.

### Acta de publicación TD3-PUB-001
PR documental #244 integrada en main: merge 21d739bd62d77abd864084a11b2f8e6a7d595042; head validado 41d233ca07e3f1c1967adcbf0aec0b14dc162471, CI [FM1 Project Registry PASS](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/49418893644). Lectura posterior de main: FM1 UNIVERSE 1.6.0 (32 nodos, 78 relaciones, 21 proyectos, 8 protocolos), aviso [TD3-NOTICE-001](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/main/STATUS.md) presente. Comprobados todos los nodos/aristas/proyectos anteriores, 4 vínculos descriptivos nuevos, 7 documentos de main y 5 documentos propios sin cambios funcionales. Se conservan las evidencias originales y el acta RC1. El director no recompiló el motor. Publicación GitHub confirmada; acuses individuales NO ACREDITADOS. Archivo privado: NOT_VALIDATED, sin copia privada comprobada de esta publicación; no se ha identificado una vía autorizada para transferir los archivos Git exactos a ambos depósitos desde esta sesión. No publicar como entrega archivada; conciliación mediante procedimiento central existente. No se aporta lote duplicado ni se crean destinos CHO para un estado de producto; la fuente canónica se referencia desde el inventario y STATUS. No nuevas automatizaciones, permisos, releases ni cambios de hardware.
