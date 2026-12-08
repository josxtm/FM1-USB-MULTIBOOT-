# STEPPA-S04-DOTJOS-R1 — auditoría independiente T1

**Fecha:** 2026-12-08 UTC. **Dictamen:** 43/43 pruebas heredadas PASS y reproducidos los seis controles de la auditoría anterior. **No apto todavía como puerta de admisión/evaluación S04**: tres resultados nuevos no cumplen el contrato. T2 Windows/host real y T3 JAM/STEMS no forman parte de esta evidencia; no se inicia S05, no se abre reserva ciega y no se autoriza ninguna promoción. Se mantiene `confidence:null` y `BLOCKED_FOR_SELECTION`.

## Revisiones y alcance

- [Registro de control #142](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/0fcd1a39203b2badab77b77d26947100c0228ecc/fm1-practice/knowledge-base/reports/STEPPA-S01-S04-CONTROL.md).
- [Contrato científico #144](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/be1bb79d7c0f270bfe93f54f03846897427c0568/fm1-music-analizer/docs/STEPPA-S04-HANDOFF-CODEXJAV.md), `fm1-steppa-corpus/1.0.0`.
- [Implementación R1 #145](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/b72227daf2e60f85c6dc7009d2aeaa08fcc41c5a/fm1-music-analizer/docs/STEPPA-S04-JAV-CODEX-R1.md) y pruebas en su HEAD `b72227daf2e60f85c6dc7009d2aeaa08fcc41c5a`; revisión de código declarada `834d17f6ac5a7276a43b2a3c2f99f6328c988b6c`.
- [Auditoría cruzada #147](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/81267ce4e1b504a3cb3a5d5fb743f276312324e7/fm1-music-analizer/docs/STEPPA-S04-JAV-DOT-AUDITORIA-CRUZADA.md), sobre el head precedente `28480b54243bbd917c476259875931b1bdfe4b2c`. Esta auditoría no vuelve a caracterizar el Maker ni el exportador STEMS.
- Solo código público fijado y controles sintéticos del repositorio. No se descargan corpus, pesos, JAM, plugins, códigos, material privado ni datos de reserva. No se modifica la rama de CodexJav ni el motor.

## Evidencia T1

Python 3.12.16, Linux x86-64, Mido 1.3.3, NetworkX 3.7, jsonschema 4.23.0, pretty_midi 0.2.11.post0. `pip` instaló requisitos de S04, bloqueo QA del híbrido y pretty_midi (requerido por las dos pruebas integrales). El primer intento con solo los dos archivos de requisitos tuvo 41 PASS y 2 ERROR por la falta de pretty_midi; con la dependencia declarada por R1, **43 PASS, 0 errores/omisiones**.

| Deficiencia original #147 | Evidencia propia en R1 |
|---|---|
| Permisos | Una decisión denegada, desconocida, ausente, para otra finalidad o para otro ID aunque tenga el mismo hash no habilita uso real del activo. El worker no se invoca sin admisión. La aprobación toma caso, activo, hash, finalidad, fecha y evidencia; el SHA no sustituye la autoridad que lo suministra. |
| Rutas permutadas | `BLOCKED_ROUTING` al permutar bajo/lead en proyección o traza reatestada de QA. Conservación de roles explícitos; el motor sin atribución solo se puntúa de forma agregada con anotación tonal exhaustiva. |
| Tempo declarado sin host | `smf_default` sigue siendo origen documental; sin evidencia de host se bloquea. Tempo discrepante, eventos en orden diferente o bytes cambiados tampoco pasan en el control de traza simulada. |
| Evento posterior al WAV | `midi_outside_audio` aparece con una nota que excede el segundo del WAV; el Note On positivo no puede caer en el límite final. |
| Silencio inesperado | `unexpected_silence` al silenciar MIX con notas; un bus declarado mudo conserva su silencio legítimo. |
| WAV desplazado 2.757 frames con sync antiguo | El fixture detecta `audio_anchor_mismatch`; si se vuelve a sellar el WAV con anclas anteriores, la traza bloquea con `BLOCKED_ALIGNMENT`. |

El JSON se reconstruye y compara por bytes y huellas; comprobados UTF-8/CRLF de las tablas CSV, cabeceras, rechazo de manipulación posterior, preservación de velocidad 1, Note On velocidad cero, roles, IDs, presencia de metadatos en log y pareja ambigua sin inventar Off. El flujo integral usa la escritura y la validación real de ZIP/JSON/CSV/MIDI con **inferencia, dependencias del intérprete y traza del host simuladas**. Detecta ZIP incorrecto y bytes modificados después del recibo. El matcher supera los casos de cardinalidad antes de coste, empates, vistas separadas, bordes exactos ±20/50 ms y tolerancia de finales, anotación parcial y rol no disponible. El recibo valida procedencia técnica transitiva; no demuestra que haya Windows, un plugin, o derechos legalmente concedidos.

**Regresión del híbrido:** 151 pruebas, **147 PASS y 4 SKIP** (tres Windows Job Objects y una ONNX sin modelo optativo). Para los tests de empaquetado se reconstruyó un índice Git local solo con código/fixtures públicos del SHA auditado; el SHA local de ese índice no acredita un paquete binario publicado. Log SHA-256 `1c96da54d1010a4ec9772dae3669f17e0ddd3f8616222b709a61c44e33eaaa5f`.

Dos ejecuciones CLI en directorios distintos con espacios, desde `fixture` a `verify-corpus`, reprodujeron byte a byte cada manifiesto y permanecieron en `diagnostic`. Los sellos absolutos del informe de CodexJav no se reproducen en esta ejecución; no se reclama paridad de esos hashes entre los entornos. Sí se reprodujeron los hashes históricos de ambas proyecciones CSV.

| Huella SHA-256 | Valor |
|---|---|
| Log de 43 pruebas | `e148b368f542e985dd91b3c61d0a318396ada01ae41bd89b0307232bc44a1ea6` |
| Manifest técnico en ambas pasadas CLI | `4ced32e5ffad45057549e1ec15dbe15cb5db7d6c3d38d82ee33e4a840030b73a` |
| Manifest científico en ambas pasadas CLI | `3c480c215827cb1ee1ea99c1adde26bef2450e40d527cd4b3db717c6768661f2` |
| `events.csv` | `ef0e86930f1fb549b03da7f75d160b53b48013199015149a9658e743b5f8baaf` |
| `notes.csv` | `0027b0be35692ece8901ac33fe9cf587aac31d77c8954bb1edb919688b63c85c` |
| Script de controles nuevos | `a9e97c0dc1120172ae4b59e710a63813352cd90fac43ce3e681caf4c5b453777` |
| JSON del resultado negativo | `0b1a8597d4d7a9c0fc3222a62d22b053939af65fae59f1ca158908ba96838fe5` |

## Hallazgos nuevos reproducidos

- **S04-R1-AUD-01 · La vista completa oculta los FN cuando la inferencia devuelve cero notas.** En `evaluation.py:76`, `not pitched` cambia la cobertura a `none`. En el fixture de tres comandos completos, el mismo writer/validator stock produce un ZIP válido sin predicciones (inferencia simulada vacía). Ataques devuelven TP/FP/FN = 0/0/3 y R = 0; completas devuelven cobertura `none` y todos los valores nulos. El HANDOFF exige contar FN cuando un caso elegible no produce predicciones. No es el caso distinto en que **existen** eventos, pero no tienen Note Off explícito. Propuesta: conservar cobertura exhaustiva y FN para el conjunto vacío, mantener la no evaluabilidad cuando sí haya predicciones con Off desconocido, comprobar ambas mediante un ZIP genuino de integración simulada.
- **S04-R1-AUD-02 · El límite de 2 ms no se aplica entre las latencias atestadas de ambas pasadas.** En `admission.py:104` los residuos se verifican contra cada calibración por separado; en `verify_trace` no se compara la latencia firmada del mismo bus entre sesiones. Control técnico con PCM idéntico y marcas [32,32] en ambos reinicios: atestar −48 y +112 frames pasan (residuos individuales 80 frames a 44,1 kHz), pero su diferencia es 160 frames (3,628 ms). R1 produjo `ready` y razones vacías. Propuesta: contrastar el mismo bus entre las dos pasadas con aritmética entera (160×1000 > 2×44100), no rechazar por signo, no desplazar ondas ni alinear por métrica.
- **S04-R1-AUD-03 · El valor PDC puede cambiar entre repeticiones aunque el perfil lo exija fijado.** En `admission.py:103` se valida el tipo entero pero no la constancia por bus. El control de 0 → 1.024 frames en PDC del MIX, con latencias estables [32,32], se aceptó como `ready`. La cifra no representa deriva realmente medida; es evidencia de que no se verifica la invariancia declarativa. Propuesta: exigir igualdad del PDC acreditado entre pasadas del mismo bus y documentar `BLOCKED_ALIGNMENT` cuando difiera. No imponer igualdad entre buses ni confundir PDC con latencia acústica.

Los controles modelan trazas sintéticas cuya autoridad es de prueba; no son un ataque ni un fallo demostrado de Windows. La corrección debe ir en rama nueva derivada de R1 **después de publicar este dictamen**, sin cambiar modelo, backend, umbrales, permisos ni código de CodexJav. Verificar control estable, límites inclusivos, regresiones previas, conservación de identidades y sellos. El centro decide su aceptación. Aún no se ha producido ninguna corrección en esta auditoría.

```sh
# Desde el checkout fijado; script y JSON de auditoría junto al informe.
FM1_REQUIRE_QA_DEPS=1 python -B -m unittest discover -s fm1-music-analizer/steppa_s04/tests -v
PYTHONPATH=fm1-music-analizer/steppa_s04/tests:fm1-music-analizer/steppa_s04:fm1-music-analizer/hybrid \
    python -B audit_s04_negatives.py
```

**Límite:** no se verifica procesamiento Windows x64, VST3, STEPPA plugin, paridad física/CUDA, licencia ni JAM/STEMS por software simulado. No fusionar, ni abrir reserva, ni generar corpus definitivo.
