# Fase 17B · Open-Unmix UMX-HQ · primer corte de DotJav (308-DOTJAV)

**Dictamen experimental: `FAIL_MUSICAL_GATE`**. `confidence:null` · `BLOCKED_FOR_SELECTION`. Un mecanismo y una realización diagnóstica, no una versión de producto. [Protocolo previo](PROTOCOL-17B.md) · [Métricas y hashes](METRICS-308-DOTJAV.json) · [Reproducción](README.md).

## Resultados

| Objetivo | Métrica | Stock → estimación | Identidades ganadas / perdidas | Emisiones sin pareja en el objetivo |
| --- | --- | --- | --- | --- |
| Melodía, canal `other` | Ataque | 32/32 → 32/32 | 0 / 0 | 241 → 259 |
| Melodía, canal `other` | Nota completa | 21/32 → 19/32 | 1 / 3 | 252 → 272 |
| Bajo, canal `bass` | Ataque | 72/72 → 72/72 | 0 / 0 | 0 → 1 |
| Bajo, canal `bass` | Nota completa | 72/72 → 71/72 | 0 / 1 | 0 → 2 |

**Decisión: no incorporar UMX-HQ para esta ruta.** Recuperó solo 1 de 11 completas melódicas omitidas, perdió 3 que ya eran correctas y perdió 1 nota completa de bajo. Conservó los ataques de ambos objetivos. La caída está en la métrica de final de comando; no identifica qué parte del separador o del transcriptor la causó.

El umbral era recuperar al menos diez de las once notas completas melódicas omitidas, sin perder las identidades correctas previas. En el inserto solo, Dettato alcanzó 32/32 completas en 306; ese techo histórico no es una salida de este separador. Las notas completas se evalúan contra duraciones de comando, no finales acústicos. Las emisiones sin pareja son solo del objetivo y la banda anotada, no falsos positivos globales. `other` no acredita identidad instrumental.

## Evidencia y límites

- Partida: guion y [corte 307](../PHASE17A-FINAL-307.md) desde `4d2a9346d1b32d19354c0c4db106e4f74cfe86d7`, [corte 306](../PHASE16O-FINAL-306.md), [External Intelligence](../external-intelligence-v1.0.md), [plataforma MSI](../PLATAFORMA-MSI-WINDOWS-CUDA.md) y [traspaso a Codex](../DOT-TO-CODEX-HANDOFF.md). No se encontró 17B posterior en la rama científica ni en las PR/commits públicos consultados; no se presupone visibilidad de trabajo privado.
- Se reconstruyó la mezcla PCM16 exacta de First Light y se reprodujo el SHA de las emisiones stock de 306. Los cuatro checkpoints UMX-HQ se verificaron contra los checksums publicados. La primera carga se detuvo antes de separar por tres buffers heredados de transformada; se comprobó su contenido y se mantuvo la carga estricta de los parámetros. No se cambió el mecanismo, la asignación ni los umbrales.
- Se sellaron los WAV estimados y las capturas antes de abrir el MIDI para evaluar. Los pesos, WAV, MIDI y transcripciones privadas no se publican. Seis pruebas unitarias sintéticas y control de silencio PASS; banco independiente, repetición bit a bit del separador, paridad CPU/CUDA y prueba física del MSI **SKIPPED**.
- Separador y control de silencio: 3.51 s dentro del proceso. Ejecución completa de esa etapa: 6.31 s, pico 1319.8 MiB de RSS del proceso. Linux x86-64 CPU; no mide VRAM, ni rendimiento del MSI Windows/GTX 1060. Tiempos de transcripción paralelos, no son una medida de latencia aislada; se publican en el JSON.
- Sin retocar el candidato tras ver el resultado. No hay integración ni selección de motor. El backend de Codex, la rama científica original, PRACTICE y el maestro privado quedan intactos.
