# STEPPA-S04-JAV-CODEX · Infraestructura externa de referencias

**7 de diciembre de 2026 UTC · CodexJav · PASS de infraestructura con controles sintéticos.** La validación del host Windows, los plugins y los formatos propietarios sigue bloqueada. El centro decide el cierre conjunto de S04. **S05 permanece en `NOT_STARTED`.**

La [revisión de auditoría R1](STEPPA-S04-JAV-CODEX-R1.md) documenta las nuevas puertas y reemplaza el procedimiento de admisión original.

## Baseline y alcance

- Guion y autorización de primera ronda en PR #142, head `bdaf06f525c449afe0947d686c82a6724ae737fd`. Knowledge Synchronizer `47936555380` y Shared Catalogue `47936555270` finalizaron en success. S00 de ingeniería aceptada en PR #143. [Acta de S00](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/bdaf06f525c449afe0947d686c82a6724ae737fd/fm1-practice/knowledge-base/reports/STEPPA-S00-CONTROL-2026-12-07.md) · [PR #143](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/143)
- Base de ingeniería inicial y origen del PR S04, `feat/fm1-music-analizer-codexjav` en `d847b6ffaa1d00c8c5c41b30c3fd21a18c1c6f53`, verificada de nuevo contra el remoto. Paquete experimental 051 en `a130e127883e376d528fdcd1f221430de72eb3f7` con SHA-256 `b30eb056e8f1fcf9070211a1850506152f3019a8106ee01aaf34376c8c348349`. La plataforma objetivo sigue siendo MSI Windows x64, 16 GB, GTX 1060 6 GB Pascal `sm_61`, Dettato 2.0.1 stock CPU primero. CI histórico Windows Server 2022 acredita CPU. CUDA `2.6.0+cu126`, MSI físico y operación sin WAN siguen pendientes. [Auditoría 051](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/d847b6ffaa1d00c8c5c41b30c3fd21a18c1c6f53/fm1-music-analizer/hybrid/WINDOWS-INSTALLATION-051-RESULT.md)
- Implementación `f9fdc32f2a27817550f3e4946149d07bfae0c452` en `feat/steppa-s04-jav-codex`. Diff limitado a `fm1-music-analizer/steppa_s04/` y este informe. El HANDOFF de DotJav se cotejó en `be1bb79d7c0f270bfe93f54f03846897427c0568`. [PR #144](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/144) · [HANDOFF fijado](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/be1bb79d7c0f270bfe93f54f03846897427c0568/fm1-music-analizer/docs/STEPPA-S04-HANDOFF-CODEXJAV.md)

## Contrato de la herramienta

| Ruta relativa a `steppa_s04/` | Implementación |
|---|---|
| `smf.py` | Vista diagnóstica de SMF tipo 0/1 PPQ con Mido 1.3.3, SHA-256 de origen, orden por pista, ID estable `e:<pista>:<ordinal>`, delta y tick, tiempo en fracciones exactas de µs. Conserva eventos de nota, On-0, CC64/RPN, bend, programa y metadatos. Tempo positivo en pista conductora, default SMF explícito si falta, rechazo de tempos simultáneos contradictorios, tipo 2, SMPTE y errores de contenedor. Los bytes originales se usan para custodiar la representación exacta. La vista semántica no garantiza un volcado crudo de estados SMF. |
| `wave_qa.py` | Lee RIFF por chunks con límites, incluyendo chunks adicionales y su relleno. Perfil PCM firmado LE 16/24/32, mono/estéreo, con validación de layout y tamaño. Por bus, hashes de contenedor y PCM, geometría, pico, muestras en los raíles y diferencia RMS y máxima entre renders. Dos marcas técnicas fuera del material evaluado miden desplazamiento firmado, deriva, diferencia entre pasadas y posición relativa al mix. |
| `manifest.py` | Sello técnico `FM1-STEPPA-S04-RENDER/1` para `own_smf`. Verifica SHA del SMF, pista cero-based y canal en rutas 1–16, identidad del renderer declarada, hashes, buses, preroll, cola y calibración. Escribe el manifiesto sin sobrescribir, con UTF-8 y LF. `verify` exige el SHA-256 publicado por el productor y recalcula toda la evidencia. Los motivos de revisión impiden ejecutar la pasarela. |
| `engine_bridge.py` | Con control técnico superado, copia solo el mix verificado a un directorio con ID efímero y encadena el CLI `hybrid/rpi4/run_engine.py` en Dettato CPU. Usa el SHA del manifiesto Dettato stock y deja el ZIP de resultados separado. Para el fixture propio llama a `evaluate_neon.validate_archive` y `hybrid.evaluate`, con vistas independientes de ataques y finales detectados frente a comandos. |
| `fixture.py` y `tests/test_pipeline.py` | Control original de transporte de un segundo, fuera del piloto. Dos generaciones de WAV por paquete con mix y dos stems. Incluye nota suave real, On-0, cambio 120→150 BPM, reataque al mismo tick, cambio de programa, CC y bend. La segunda vista de tiempos del fixture se define independientemente del parser. |

El sello técnico registra evidencia previa a admisión. El contrato científico `fm1-steppa-corpus/1.0.0` del HANDOFF sigue siendo la referencia para JSON/CSV de corpus, permisos por activo, fuentes de tempo contrastadas y vistas puntuables. Esta entrega no emite esos CSV ni realiza pairing científico, desempate lexicográfico o métricas por rol. La prueba utiliza el comparador stock en un fixture con identidades inequívocas. El adaptador conserva las notas suaves, registra los mensajes fuera de la vista de notas y no aplica máscaras de Maker. La proyección de formato específico y el puente hacia el contrato científico quedan sujetos a una prueba de admisión con activos autorizados.

## Host de render Windows x64

| Candidato | Evidencia verificable | Decisión |
|---|---|---|
| **DawDreamer 0.9.0** · GPL-3.0 del host | PyPI ofrece `dawdreamer-0.9.0-cp312-cp312-win_amd64.whl`, SHA-256 `0076ebe3de73d0888bc6e5cc08ddb95e71d738dc587afbc7df1bf542e945f5b9`. Código fijado en `25a84b2d65054117c7b76d99fddb46d1d479f61c`. Render offline por bloques, DAG, estado, latencia reportada por plugin, tempo del transporte y exportación por procesador con `get_audio(name)`. | Primer candidato de prueba de rutas, buses y tempo. Su `load_midi` invoca JUCE, que ordena Off antes de On simultáneos y por defecto crea Off para emparejar. `beats=False` convierte a segundos y carga eventos, mientras que el reloj BPM del engine se programa aparte. La traza de eventos y el reloj observado son condiciones de admisión. |
| **Pedalboard 0.9.26** · GPL-3.0 del host | PyPI ofrece `pedalboard-0.9.26-cp312-cp312-win_amd64.whl`, SHA-256 `816b7063d3befb00263bfee7656932ee5f51788c586d5184d4d61f7a85f61aea`. Código fijado en `05e8f0b3c4851e77485d7e842dc0355b44106471`. API documentada para instanciar VST3 y enviar mensajes MIDI temporizados desde el proceso llamador. | Alternativa de control para inyectar eventos explícitos. Verificar orden, reinicio, transporte, buses y cualquier consulta de tempo del plugin. |

Ningún candidato queda homologado. Los SHA del wheel provienen del registro PyPI, no de una instalación ni de ejecución. El host y los plugins permanecerían en un proceso y entorno distintos de MUSIC ANALIZER. Las licencias de host y los términos de los plugins, presets y WAV derivados se verifican por activo y finalidad. [DawDreamer PyPI](https://pypi.org/project/dawdreamer/0.9.0/#files) · [DawDreamer API fijada](https://github.com/DBraun/DawDreamer/blob/25a84b2d65054117c7b76d99fddb46d1d479f61c/Source/source.cpp) · [Lectura MIDI JUCE fijada](https://github.com/DBraun/DawDreamer/blob/25a84b2d65054117c7b76d99fddb46d1d479f61c/JuceLibraryCode/modules/juce_audio_basics/midi/juce_MidiFile.cpp#L405) · [Pedalboard PyPI](https://pypi.org/project/pedalboard/0.9.26/#files) · [API Pedalboard fijada](https://github.com/spotify/pedalboard/blob/05e8f0b3c4851e77485d7e842dc0355b44106471/README.md#using-vst3-or-audio-unit-instrument-and-effect-plugins)

### Render independiente previsto

Cada ejecución parte de una sesión recién cargada, proyecto y estado fijados por SHA, ruteo pista/canal→instrumento→bus, reloj del host contrastado con el SMF, frecuencia, bloque, modo offline, PDC, ganancia, semilla si existe y tiempos de preroll/cola registrados. Capturar el mix del máster y cada bus a puntos conocidos del mismo grafo. Cuando el host solo pueda exportar solos en pasadas separadas, repetir la sesión por bus y registrar el efecto de retornos, compresión y sidechain. Medir su alineación con dos pulsos en una exportación de calibración separada que recorra el mismo camino. Registrar `sample_ref = sample_observed - latency_samples` como transformación documentada, sin modificar los WAV originales. La diferencia de offset o deriva por encima de la tolerancia técnica (máximo 2 ms) bloquea la pasarela. Diferencias de PCM requieren revisión y conservación de la salida exacta por hash. MIX y stems se verifican individualmente.

## Reproducción del control

Desde la raíz, ejemplo PowerShell tras instalar los requisitos en un venv Python 3.12. Preparar ruedas con una descarga previa si el entorno se instala sin red.

```powershell
py -3.12 -m venv .venv-steppa
$py = ".\.venv-steppa\Scripts\python.exe"
& $py -m pip install -r fm1-music-analizer/steppa_s04/requirements.txt
$cli = "fm1-music-analizer/steppa_s04/steppa.py"
$case = Join-Path $env:TEMP "fm1-s04-control-$([guid]::NewGuid())"
& $py -B $cli fixture $case
& $py -B $cli inspect-smf (Join-Path $case "source.mid")
$seal = & $py -B $cli seal $case
& $py -B $cli verify $case $seal
```

Para importar una salida propia, crear `source.mid`, `recipe.json`, `repeat1/` y `repeat2/` siguiendo el árbol que crea `fixture`. Cada carpeta de repetición necesita `mix.wav`, los stems declarados y un `<bus>.sync.wav` por bus. El JSON del fixture documenta nombres, tipos y unidades de la receta, incluidas las marcas de calibración en frames, los buses y las huellas declaradas de host y estado. Un expediente `checks_passed` ha superado comprobaciones técnicas. La prueba no acredita por sí sola derechos, grado de cobertura o adecuación acústica. STEMS, Maker, rutas ambiguas y WAVEFORMATEXTENSIBLE requieren perfiles de admisión propios.

Con el entorno CPU existente y los pesos autorizados, `run-engine <caso> <sello> --model <DETTATO-MANIFEST.json> --engine-python <python-del-perfil-CPU> --output <directorio-nuevo>` pasa únicamente el mix. `score-control <caso> <sello> <result.zip>` usa el oráculo del control y requiere además las dependencias de QA del híbrido. No usarlo para datos reales ni calibración. Para ejecutar la suite desde raíz, instalar los requisitos de QA del workflow `fm1-music-hybrid.yml` junto con los pines S04 y usar `python -B -m unittest discover -s fm1-music-analizer/steppa_s04/tests -v`.

## Evidencia y cierre

Linux x86-64, CPython 3.12.14. Suite S04 **14 PASS**. Suite existente del motor **147 PASS, 4 SKIPPED** antes y después, con `FM1_REQUIRE_QA_DEPS=1`. Se omitieron tres pruebas Windows Job Objects y una de ONNX con modelo optativo. La prueba de puente usa el ejecutor, comprobador de ZIP y evaluador reales con inferencia simulada. Las tres notas exactas producidas por la simulación validan la interfaz y el cálculo de métricas, sin medir precisión de Dettato. Dos ejecuciones CLI completas desde directorios nuevos obtuvieron el mismo sello. Los casos negativos detectaron manipulación, rutas incompletas, silencios o ambigüedad de las marcas, clipping digital, deriva y PCM divergente.

| Evidencia del control | SHA-256 o medida |
|---|---|
| SMF original | `a62bcf9532bfcb8cb9b70c3d292978166c52d10785e4e568c18b5e0755f8757c` |
| Manifiesto de ese entorno | `62e435a3a9f3b1ec7b5e27501711ea40eae47d325cf2d4e924282c1bcd00ffff` |
| Archivo mix y su PCM | `52f6d34f52e8e3a22b961e1cf04dc3134321c8b7dd618fabd022713800f4f17f` · `4521641977d1f2c552973f758f6dd5c77b057dfec7636ff508983eee119b3468` |
| Tres buses en ambas repeticiones | 44.100 frames, estéreo PCM24 a 44,1 kHz. Cero muestras en los raíles. Ambos pulsos a +32 frames (0,7256 ms), deriva y diferencia RMS cero. |
| Bitácoras locales S04 y regresión | `f2a6aac879fdc43563cb9ab473604159039eb7a05096955277f62475e283b9ff` · `0ae4f658061d4d1ca79de3bf2538dfd81c1a56685e84f7f985c78126026f75b2` |

**NO EJECUTADO:** carga de plugin, render Windows, Maker o STEMS, Dettato con pesos reales en este corte, prueba física/GTX 1060 y corpus S05. El HANDOFF aporta diagnóstico Maker, pero falta admitir una ruta legal y verificable de host y establecer la traza de tempo, eventos, rutas, permisos y hashes. STEMS sigue pendiente de JAM autenticado autorizado. No se accedió a la reserva. El rollback consiste en retirar este paquete externo y sus salidas de prueba. El backend, los modelos, los umbrales y los workflows conservan sus bytes del baseline. El estado de la rama y el SHA de publicación figuran en el PR.
