# MA-EXACT-TIME-001 · candidato aislado · 2026-12-20 UTC

Continuidad de [MA-FASTTRACK-001](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/119#issuecomment-7883620389), [MA-CONTINUITY-001](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/119#issuecomment-7883548391) y [DIR-CJOS-002](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/119#issuecomment-7883487159). Propietario delega ejecución a este hilo y DOTJOS; CODEXJOS indisponible. No aceptación independiente.

Base productor #119 11f2a9a79dad46ec893cc629e13baecda4665cef. Rama aislada feat/ma-exact-time-001. Consumidor #61 84a7236822659262d2badafb15fb041be0eca1e5 sin modificar. D02.1 candidato, schema FM1-CANDIDATE-EXPORT-PROPOSAL/0 experimental. No release.

## Implementación

- exact_time.py conserva tokens numéricos de events.json en lectura separada antes de la validación stock; rechaza claves duplicadas, constantes no finitas, formas temporales inválidas. Referencia: valor racional escrito en el archivo, no decimal anterior a su generación.
- Comprueba extremos contra frames/Fs con Fraction, sin redondeo; duración positiva cuando presente (stock exige duración numérica). Solo reexpresa decimales fijos largos del subconjunto D02.1 si conserva igualdad racional y gramática. Conserva tokens válidos.
- export_candidates.py: modo voluntario --exact-time; la ruta por defecto permanece stock. Retiene validate_archive completo, incluida validación CSV/MIDI y procedencia. Escribe nuevos bytes de observaciones admitidas, no modifica cuarentena respecto a stock. No sobrescribe archivos, limpia temporales y comprueba huellas de origen antes de publicar. No garantiza resistencia frente a cambios concurrentes adversariales de origen: usar copias inmutables de QA. El resultado Python devuelto conserva la vista stock; los bytes JSON emitidos son la referencia del modo exacto. No usar con datos reales sin autorización.
- No se cambia pipeline.py ni evaluate_neon.py; no se corrigen representaciones ya perdidas antes de events.json, ni se amplía admisión respecto a validación stock. Las observaciones muy cercanas que stock rechace siguen rechazadas. No se asigna confidence, velocidad ni etiquetas.

## Resultados propios (local Linux, Python 3.13.5, Node 22.16.0)

23/23 métodos unittest PASS (15 nuevos y 8 regresiones). mido 1.3.3, pretty_midi 0.2.11, jsonschema 4.26.0. No checkout completo: Git por red local indisponible. Se recuperaron mediante GitHub y reconstruyeron byte a byte los cinco archivos stock ejecutados: pipeline.py 614852eb02bb07a68590b930aabdcb445f278c7a, evaluate_neon.py 837d2102d47ef18236583632ed9a5237440c065b, hybrid.py ed665775274411644fd2bae33dabc446bed463c2, midi_export.py 75c2ab4376eb0b266daed0783b475ac3af40f7f0, event.schema.json 6608e0d4581c27aec0c268ad503c53b1e6886e7d. Todos los Git blob hashes coinciden. Adaptadores de inferencia reemplazados por un stub que falla si se instancia; no pesos ni inferencia. Los cuatro métodos de integración ligera usan mocks de validación explícitos en el archivo; el grupo de archivo completo usa las funciones stock reales, sin mocks de WAV, CSV, MIDI o validación. Tests históricos exactos: test_export_candidates.py ecd1d96eb5f9bc2e82aa44d35ed1ed1da08b00c1 y test_evaluator_integrity.py 4c365514f2716cd6974a2c88c01d49eb8b963c14.

| Grupo | Métodos | Resultado |
|---|---:|---|
| exact_time | 8 | PASS |
| exact_export (mocks explícitos) | 4 | PASS |
| exact_archive (WAV PCM16 real sintético 20 s, ZIP/CSV/MIDI reales, seis combinaciones de FIN en dos perfiles, CSV corrupto) | 2 | PASS |
| exact_consumer (cuatro exports reales de QA, parser/reloj fijados) | 1 | PASS |
| regresiones stock export/evaluator | 8 | PASS |

El archivo completo con FIN excedido por 10^-18 s es admitido por el exportador stock como 20.0 en ambos perfiles de motor. El candidato lo rechaza antes de escribir. FIN inferior y exacto se conservan; archivos normales byte a byte iguales, cuarentena intacta. No equivalencia de análisis musical ni ejecución de motores: perfiles de metadatos de QA.
Consumer: parser json.mjs b69cffad3a2b6ba83d818989bc0a9bf1589eb847 y clock.mjs 8d112742f287aff569a3d3565d4ffd0bff69c8cc cotejados. Ambos perfiles proyectan [877590,882000] con exactEnd=false, residual -441/10000000000000000 frame, o exactEnd=true y residual 0 según FIN. Sin ancla, BLOCKED_ALIGNMENT. No se ejecutó admisión completa review()/receipt del nuevo productor: #61 fija commit histórico d847b6f, no etiquetar la revisión nueva como histórica. Queda ratificación de compatibilidad por coordinación y Dirección. No se reabren RP03/RP04/V08.

## Reproducción por DOTJOS

Checkout aislado del candidato fijado, dependencias QA existentes autorizadas. Desde fm1-music-analizer/hybrid:
    PYTHONPATH=. SEQTIK_RP_DIR=/ruta/checkout-84a7236/track-studio/rp python -m unittest discover -s tests -p 'test_exact*.py' -v
    PYTHONPATH=. python -m unittest discover -s tests -p 'test_export_candidates.py' -v
    PYTHONPATH=. python -m unittest discover -s tests -p 'test_evaluator_integrity.py' -v

Confirmar integridad/diff, versión exacta, tests no omitidos, límites de D02.1, preservación de stock y cuarentena, correspondencia fila/archivo, no sobrescritura, cobertura de caso frontera y semántica del resultado Python vs JSON. Añadir solo controles imprescindibles del delta. Dictamen independiente GO/NO-GO para candidato sintético, separar admisión de productor real/pin/custodia. Publicar resultado en #119 y enlazar #5. No fusionar, cambiar ramas ajenas, activar CI, usar datos reales, pesos, inferencia, emuladores o hardware. Sin ZIP privado nuevo ni publicación de WAV. RP01 ratificación pendiente; RP05 BLOCKED_CONDITIONS (fuente autorizada, custodia, alineación y pin real).
