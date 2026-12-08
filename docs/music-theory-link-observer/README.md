# FM1 MUSIC THEORY F05/F06 — observadores offline v1.0

Propuesta aislada, 2026-12-08. Base LINK 0f46056aa9df9de41c968295cf115b80001d48a5; FM1 UNIVERSE 1.2.0. No se toca router, API, GUI, firmware ni TX. No equivale a STEPPA S05 ni a aceptación de fase. CORE v1.0.0 integrado por PR #179.

## Reproducción
Desde la raíz del checkout, con acceso al commit del catálogo:
```sh
git fetch origin docs/fm1-practice
cd docs/music-theory-link-observer
mkdir core
git show 351ed22461f799ab8ef0a514fbf0cd60a139e9ac:fm1-practice/knowledge-base/music-theory-core/engine.py > core/engine.py
git show 351ed22461f799ab8ef0a514fbf0cd60a139e9ac:fm1-practice/knowledge-base/music-theory-core/build_catalog.py > core/build_catalog.py
git show 351ed22461f799ab8ef0a514fbf0cd60a139e9ac:fm1-practice/knowledge-base/music-theory-core/source.zlib.b64 > core/source.zlib.b64
python core/build_catalog.py
python test_observer.py
```
12 pruebas sintéticas locales PASS; 3 de patrones y 9 de monitor. SHA de catálogo fijado en código. Sin CI de producto ni pruebas físicas acreditadas.
- annotate_pattern: escala explícita, eventos ya decodificados con rol, MIDI y ticks. No interpreta SMF ni metadata Maker; no altera entradas ni identifica tonalidad. No iniciar corpus STEPPA.
- Monitor: copia de mensajes completos de una fuente y canal, secuencia consecutiva; begin solo desde silencio verificado con bend centrado y pedales apagados. Reset ante desconexión/cambio de ruta. Abstención ante huecos y semánticas no soportadas, sin selección única ni probabilidad. Notas nominales MIDI, no audio real. Umbral de tres clases es decisión provisional.
- API web de LINK consultada en la base no expone notas; falta definir productor de copias ordenadas y consumidor UI. No conectar al callback en tiempo real; medir carga ARMv6 y regresiones, nunca añadir suscripciones ALSA ni mensajes TX para esta función.
- ZIP local generado; almacén privado BLOCKED_ACCESS, no se acredita archivado. No publicar ZIP privado.
