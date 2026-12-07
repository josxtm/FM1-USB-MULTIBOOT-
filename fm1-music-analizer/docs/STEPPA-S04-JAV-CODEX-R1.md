# STEPPA-S04-JAV-CODEX-R1 · Correcciones de auditoría

**7 de diciembre de 2026 UTC · CodexJav · PASS T1 de software con controles propios.** T2 (host Windows y plugins) y T3 (STEMS y JAM) siguen bloqueados. La aceptación conjunta de S04 corresponde al centro. S05 permanece en `NOT_STARTED`.

| Referencia | Revisión |
|---|---|
| Baseline fijo de MUSIC ANALIZER | `d847b6ffaa1d00c8c5c41b30c3fd21a18c1c6f53`, `feat/fm1-music-analizer-codexjav` |
| Head anterior auditado y punto de partida R1 | `28480b54243bbd917c476259875931b1bdfe4b2c`, PR #145 |
| Código y pruebas R1 | `834d17f6ac5a7276a43b2a3c2f99f6328c988b6c`, misma rama `feat/steppa-s04-jav-codex` |
| Control central | PR #142 `0cdf1cc254ad404196c5c61da0f7295bcab306b0`, CI `47942336178` y `47942336179` success |
| Contrato y auditoría independiente | HANDOFF #144 `be1bb79d7c0f270bfe93f54f03846897427c0568`, auditoría #147 `81267ce4e1b504a3cb3a5d5fb743f276312324e7` |

[Control central fijado](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/0cdf1cc254ad404196c5c61da0f7295bcab306b0/fm1-practice/knowledge-base/reports/STEPPA-S01-S04-CONTROL.md) · [HANDOFF](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/be1bb79d7c0f270bfe93f54f03846897427c0568/fm1-music-analizer/docs/STEPPA-S04-HANDOFF-CODEXJAV.md) · [Auditoría de DotJav](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/147) · [PR de ingeniería](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/145)

## Seis controles de la auditoría cruzada

Reproduje los seis sobre un checkout separado del head anterior, con un directorio nuevo por control y un sello calculado después de la mutación. Los seis devolvieron `checks_passed` y cero avisos. Reproduje también el límite del evaluador stock: +50.001 µs entraba como TP completo por su redondeo en segundos. La capa nueva usa enteros en µs y conserva ese stock intacto.

| Negativo | Resultado R1 |
|---|---|
| Derechos denegados en la receta | El texto de procedencia no autoriza la inferencia. Registro de confianza ausente, finalidad distinta, permiso ausente, desconocido o denegado generan `BLOCKED_RIGHTS` antes de invocar el worker. Un permiso para un asset con bytes idénticos no cubre a otro asset. |
| Rutas bajo/lead permutadas | `BLOCKED_ROUTING` al contrastar la ruta científica con la técnica. Una traza permutada también bloquea aunque su archivo y permisos estén correctamente sellados. |
| Tempo por defecto sin reloj de host | Se registra `smf_default` de 500.000 µs/negra como origen documental y `BLOCKED_TIMING` para uso científico. Un tempo de host discrepante o un orden de eventos entregados distinto bloquea tras cotejar bytes, IDs y ticks. |
| Nota posterior al WAV de un segundo | `midi_outside_audio`. Se contrasta cada evento canalizado con la ventana de su bus y mix, el origen calibrado y el borde previo a la cola. El límite de Note On positivo es estricto al final, y Note Off puede coincidir con el borde. |
| MIX completamente silencioso | `unexpected_silence` si hay eventos musicales esperados y la región musical carece de muestras activas. Un bus explícitamente mudo, con razón declarada y contrastada en la traza aprobada para uso real, conserva su silencio. Los huecos musicales del control siguen en los WAV. |
| Audio desplazado 2.757 frames con sync antiguo | El fixture detecta `audio_anchor_mismatch` aunque el sync aún mida `[32,32]`. Una prueba separada quita el ancla sintética, vuelve a sellar los WAV desplazados y actualiza las huellas citadas por la traza. La admisión devuelve `BLOCKED_ALIGNMENT` al contrastar las ventanas PCM independientes de principio y fin. 2.757 frames equivalen a 62,517 ms a 44.100 Hz. |

Otros controles rechazaron un eco técnico dominante común a ambas marcas pero incompatible con la latencia acreditada, los picos empatados, un componente de renderer sin archivo, un cambio de bytes del estado, los ZIP inválidos tras salida cero, los inventarios ZIP no permitidos y las salidas alteradas después del recibo. Un contraste de ruta seca/húmeda conserva una sola nota de comando y registra el eco en la vista acústica.

## Contrato y reglas de ejecución

- **Autorización.** En `admission.py`, el registro externo `FM1-STEPPA-APPROVALS/1` contiene decisiones por caso, ID de activo, SHA-256 y finalidad. Cada fila lleva `authority_ref`, `evidence_ref` y `checked_utc`. El productor entrega el SHA del registro por un canal de confianza independiente. La herramienta compara los bytes y aplica precedencia denegado > desconocido > permitido. Para `internal_eval`, todos los activos del expediente, incluidas proyecciones y WAV derivados, requieren una decisión positiva. La autoridad que entrega el SHA certifica el contexto jurídico. El código verifica identidad, finalidad, integridad y alcance de esa decisión.
- **Formato científico.** En `corpus.py` y `references.py`, `corpus.json` declara `schema_version: 1.0.0`, estado `ready/diagnostic/blocked`, procedencia, permisos, inventario, tiempo, rutas, renders, máscara y evaluación. `events.csv`, `notes.csv`, `acoustic.csv`, `mask.csv` y `metrics.csv` usan encabezados del HANDOFF, UTF-8 y CRLF. Cada archivo se regenera y contrasta por bytes y SHA-256. La evaluación publica su `metrics.csv` separado y enlazado a las entradas. Las notas suaves y los diez On del gemelo propio conservan sus IDs y eventos. Los solapes que no tienen Off verificable retienen su ataque y declaran `overlap_ambiguous`. El original SMF sigue disponible por hash.
- **Evidencia de sesión.** El registro fija conjuntamente el SHA técnico, el de `case.json` y el de `host-trace.json`. La traza `FM1-STEPPA-HOST-TRACE/1` aporta dos reinicios, host VST3 Windows, actividad fuera de red, hashes de host/plugin/estado, tempo, eventos entregados, ruteo, PDC, preroll, cola, hashes de PCM/WAV/sync y dos anclas independientes por bus activo. El código lee los componentes y verifica sus bytes. El sello técnico por sí solo conserva `not_attested_by_technical_seal`. La admisión toma el origen del retardo firmado acreditado, verifica el residuo en muestras por repetición y por bus con techo de 2 ms, y aplica la compensación una vez. La traza y el acto externo de aprobación son condiciones conjuntas.
- **Matching.** En `matching.py`, flujo de coste mínimo por caso, vista, rol e identidad de altura. Maximiza cardinalidad, minimiza primero la suma del error de ataque y después la del final para completas. Se elige una solución estable por IDs y se marcan las identidades que pueden cambiar en otro óptimo, incluido quedar sin pareja. Vistas independientes de ataques a ±50.000 µs, diagnóstico a ±20.000 µs, y completas con `5 × |fin_pred − fin_ref| ≤ max(250.000, gate_us)`. Ambos extremos son inclusivos. El motor sin roles solo utiliza la vista tonal agregada exhaustiva. La parcial deja FP, precisión y F1 nulos. Las completas de comando carecen de métrica cuando la predicción no ofrece Note Off explícito. Se conservan `confidence:null` y `BLOCKED_FOR_SELECTION`.
- **Pasarela y salida.** En `engine_bridge.py`, resolución del intérprete antes de cambiar cwd, soporte de rutas absolutas, relativas, UNC y espacios, argumentos sin shell y retención del launcher del venv. Solo el mix verificado entra en el directorio temporal de trabajo del proceso. Ese diseño controla la entrega de datos al worker, y la ejecución ciega futura requiere aislamiento de custodia. Tras salida cero se revalida el ZIP con el validador stock y se coteja su resumen. El recibo fija el mix, manifiesto científico, registro, baseline, flags, huellas del intérprete, registros de instalación de dependencias, modelo, ZIP y resumen. El cálculo de métricas verifica de nuevo el recibo, los hashes y el resultado. Una salida fallida queda en el temporal y no se publica.

Para preparar un expediente autorizado, preservar el inventario bajo `source.mid`, `recipe.json`, `case.json`, componentes, `host-trace.json` y las dos carpetas de repetición. `fixture` muestra los campos del camino propio de diagnóstico. Las estructuras de traza y aprobación y su enlace se pueden reproducir con los proveedores **simulados** de `tests/test_contract.py`. El inventario para revisión puede calcularse con permiso de diagnóstico y se sella en un directorio de caso nuevo al aplicar la aprobación. Los comandos `seal-corpus` y `verify-corpus` aceptan `--registry` y `--registry-sha256`. `run-engine` requiere ambos, el SHA de `corpus.json`, el manifiesto Dettato stock y un directorio de resultados nuevo fuera del caso. `score-corpus` requiere además el SHA del recibo publicado y un directorio separado para métricas. Maker y STEMS solo admiten una representación bloqueada de esquema, con la máscara vacía y sin lectura de esos activos.

## Evidencia reproducible

Linux x86-64, CPython 3.12.14, Mido 1.3.3, NetworkX 3.7, pretty_midi 0.2.11.post0, jsonschema 4.23.0. Para QA se usaron los mismos pines del workflow del híbrido y los requisitos de `steppa_s04/requirements.txt`.

```sh
FM1_REQUIRE_QA_DEPS=1 python -B -m unittest discover -s fm1-music-analizer/steppa_s04/tests -v
FM1_REQUIRE_QA_DEPS=1 python -B -m unittest discover -s fm1-music-analizer/hybrid/tests -v
p=fm1-music-analizer/steppa_s04/steppa.py
d="$(mktemp -d)/control"
python -B "$p" fixture "$d"
tech="$(python -B "$p" seal "$d")"
python -B "$p" verify "$d" "$tech"
scientific="$(python -B "$p" seal-corpus "$d" --technical-sha256 "$tech")"
python -B "$p" verify-corpus "$d" "$scientific"
```

| Resultado | Evidencia |
|---|---|
| Suite S04 **43 PASS** | Log SHA-256 `e4bc4f3a99a36607d2397883e6d462bb69e79e502305e0230616e148b4da17bc`. Los controles incluyen ±49.999/50.000/50.001 µs, ±19.999/20.000/20.001 µs, umbral de fin con gate mayor, ambigüedad y matching frente a un caso que falla con greedy. La prueba integral usa runner y ZIP stock, con inferencia, dependencias de ejecución e inspección de host simuladas. |
| Regresión de motor **147 PASS, 4 SKIPPED** | Log SHA-256 `9d841516e99d8071c5d0f63116c9f1dd76c7597d6d98a894e59445f59622b532`. Se omitieron tres pruebas exclusivas de Windows Job Objects y una de ONNX con modelo real optativo. |
| Reproducciones previas | SHA-256 de los seis controles y borde stock `7fbdbf36aeec87af84550197ff57325924dcf5f0dd6a1bba39b85ae22433ac97`, y de la primera suite negativa contra el head inicial `a992475da32be951d90ae32f41586a4900741c5c4baeef67401bc7b474f99429` (4 fallos y 3 errores esperados). |
| Dos ejecuciones CLI en directorios con espacios | Sello técnico reproducible `d4fe5cf9766fe28d838be221c9845e838407edfbcdd0ca3a7961cfed3e35752e`. Manifiesto científico reproducible `15542fe2f279fc1e68c2671908f1001a6b54cd68b8b6078166632152ba69fb4a`, admisión `diagnostic`. `events.csv` `ef0e86930f1fb549b03da7f75d160b53b48013199015149a9658e743b5f8baaf`, `notes.csv` `0027b0be35692ece8901ac33fe9cf587aac31d77c8954bb1edb919688b63c85c`. |
| Rutas de intérprete | Prueba del mismo selector con sintaxis Windows, rutas relativas/UNC y espacios y ejecución real de Python desde un cwd distinto en Linux. Windows nativo sigue pendiente. |

**Bloqueos y retirada.** Falta T2 con permisos acreditados y un único host Windows x64, traza real, dos pasadas offline y anclas de identidad medidas. Maker queda cerrado hasta comprobar procedencia, máscara lateral y entrega real al plugin. T3 requiere un JAM auténtico permitido y repetir el exportador STEMS. La GTX 1060, MSI físico, CUDA, plugins y pesos reales no se ejecutaron. El diff de `fm1-music-analizer/hybrid/` y `.github/workflows/` respecto al baseline es vacío. El trabajo no accedió a la reserva ni generó S05. La retirada consiste en omitir el paquete externo y conservar los recibos de los ensayos. El PR se publica para revisión sin fusión.
