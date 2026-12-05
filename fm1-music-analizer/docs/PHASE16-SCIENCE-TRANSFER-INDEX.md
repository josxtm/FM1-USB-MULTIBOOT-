# FM1 MUSIC ANALIZER · Índice de transferencia científica · Fase 16

05/12/2026 · Auditoría 029. Solo ciencia y QA. Selección automática desactivada: `confidence:null` / `BLOCKED_FOR_SELECTION`. Objetivo ≥95 % de precisión **y** sensibilidad sobre dominio validado, inicio y nota completa por separado: todavía no demostrado.

## Punto de partida, no repetir

- [257 · DUAL-BOUNDARY-232](DUAL-BOUNDARY-ARCHIVED-257.md): **C, rechazado como selector**. Settel con eco supera todas las guardas y añade un falso positivo. Conservar Tectonic como desarrollo y el negativo como regresión; no cambiar el algoritmo congelado.
- [258 · Retardo fuera de ajuste](HELDOUT-DELAY-WITNESS-258.md): **A/C, diagnóstico y no incorporar como veto**. Retardo exacto, 2,22 % explicado en la nota falsa de 257. Repeticiones PCM idénticas no resuelven la fuente.
- [259 · Final prematuro Tectonic](TECTONIC-RAW-END-ADMISSION-259.md): **A, admisión bloqueada**. PCM histórico válido; recortes nuevos no deterministas. No sustituir el WAV ni inferir Note Off.

## Resultados de fase 16

- [261 · Ataque localizado a dos resoluciones](LOCALIZED-HARMONIC-FLUX-261.md) (**C, rechazado**): cero corroboraciones en el bajo original. Pasa 4/6 AM y 4/6 ecos; conservar como QA negativo, no como selector. Sin cambios en notas.

## Codex, solo lectura

[PR #119](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/119) en borrador, head `90ed046df563d4770df49da0b8053020e7956e92`; [comparación con 07e24fb](https://github.com/josxtm/FM1-USB-MULTIBOOT-/compare/07e24fb...90ed046) de documentación solamente. [CI ligero 47548863094](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47548863094) verificado en verde, sin nuevo artefacto. [Paquete experimental v0.1.0, artefacto 15939478063](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47536999708/artifacts/15939478063) verificado por metadatos de CI, no reinstalado por Dot. Sus pruebas declaradas son x86-64, no validan Android/TLS LAN/ARM64 ni paridad musical. No consta v0.2.0 publicada en este head. Raspberry Pi 4 Model B, 4 GB ARM64, procesamiento secuencial offline y presupuesto orientativo 2,5 GiB; sin certificación física.

Leyenda: **A** diagnóstico; **B** experimental; **C** rechazado para uso operativo; **D** validado independientemente; **E** transferible. Un vector transferible para QA no autoriza activar un corrector. No publicar audio, pesos ni el maestro. No editar la rama de Codex, PR, hardware, firmware ni FM1 PRACTICE.

- **260 · A, diagnóstico causal acotado:** [DETTATO-NEURAL-BRANCHES-260](DETTATO-NEURAL-BRANCHES-260.md). Las seis cabezas se mantienen bit a bit con los observadores en 8/8 brazos; sustituir el contexto de la mezcla por el del bajo aislado devuelve 6/7 picos de ataque, cambiar solo el stem directo devuelve 0/7. No implica recuperar notas en inferencia real ni identifica una capa individual. Usar como QA y priorizar localización dentro del camino contextual, no desplegar donantes.


### Auditoría posterior de Codex · ARM64 nativo genérico

- La PR #119 permanece en borrador. Head `79a00cd` incorporó los cortes Dot 249–259, incluido el rechazo 257, y cambios en backend, trabajador, validación del ZIP e interfaz. [CI ligera 47549500980](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47549500980) en verde, sin nuevo paquete.
- [CI ARM64 47548986409](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47548986409) **PASS en el commit anterior `87c1f58`** con runner `ubuntu-24.04-arm` nativo, no Raspberry Pi ni QEMU. Ejecuta unittest e inferencia Basic Pitch ONNX en señales sintéticas; instala dependencias en línea con `--no-deps`; `pip check` no bloquea la prueba. No prueba instalación completa offline, Dettato, paridad musical, Android ni Raspberry Pi física. El [artefacto 15944079837](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47548986409/artifacts/15944079837) es diagnóstico, no instalador v0.2.0.


### 262 · Contraste por tramos de Dettato

[CONTEXT-DELTA-262](CONTEXT-DELTA-262.md), **A: diagnóstico causal de laboratorio**. El primer tramo convolucional 0–4 ya cambia el resultado en ambos sentidos. También lo hacen por separado las dos atenciones finales; la GRU final sola no cambia los objetivos. Los trasplantes alteran picos fuera de los objetivos y requieren un donante aislado. No incorporar ni suprimir capas. Próxima prueba: localizar la pérdida dentro de 0–4 o ensayar un testigo conservador a partir solo del PCM original, con fuentes confundibles y reserva nueva.


### 263 · Verificación técnica ARM64 de Codex

[Informe 263](CODEX-ARM64-NATIVE-QA-263.md): CI nativa Ubuntu ARM64 en `87c1f58`, 110 pruebas superadas y una omitida, Basic Pitch ONNX de verdad. Aparte, 8/8 pruebas del servidor y una exportación verificada con el head `79a00cd` en x86-64. No es instalador v0.2.0, marcha física en Pi 4 ni equivalencia entre versiones de ORT.

**Después:** [candidata v0.2.0 experimental](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47549846158/artifacts/15944962147) publicada. Dot reconstruyó el ZIP interior exacto desde `6a3d9f9` y verificó 126 entradas del manifiesto. No incluye modelos ni wheelhouse; no instalada en Pi 4. El head `26e7fb7` tiene la CI ligera en verde y absorbe 260–261.


### Fase 16B · Cierre 232 y diagnóstico por operador

[Índice de fase 16B](PHASE16B-SCIENCE-TRANSFER-INDEX.md). DUAL-BOUNDARY-232 queda **rechazado como selector automático** y congelado con el control Settel 257. [264](CONTEXT-OPERATOR-SPLIT-264.md) verifica paridad y distingue convolución temporal y mezcla de alturas en 0–4: trasladar solo la segunda rescata los picos del bajo en laboratorio, sin reproducir la pérdida inversa y con numerosos cambios colaterales; la interacción coherente D→P reproduce el contraste bidireccional. No usar donantes ni desactivar capas. CONTEXTUAL-CANDIDATE-AUDIT queda experimental, sin selección ni cambios sobre el motor. `confidence:null/BLOCKED_FOR_SELECTION`.


### Seguimiento fase 16B

El [índice 16B](PHASE16B-SCIENCE-TRANSFER-INDEX.md) consolida 264–267. La prueba 267 no recupera notas en Tectonic y confunde ecos largos e intermodulación con eventos; no activar.
