# 17D · Reloj PCM robusto · Corte 310-DOTJAV

**Resultado: útil en Acid y conservador en Neon; no reemplazar el reloj histórico.** El mecanismo PCM [congelado](PROTOCOL-17D.md) dio 141 BPM en Acid Techno WIP sin consultar el motor elegido. Dio 126 en First Light, y se abstuvo en Neon por desacuerdo entre mitades. Se conservan `confidence:null` y `BLOCKED_FOR_SELECTION`.

## Tempo y estabilidad

| Banco / condición | BPM de referencia | Salida · error | Mitades | Máximo amplio 50–320 |
| --- | ---: | --- | --- | --- |
| Acid Techno WIP, PCM exacto 309 | 141 | 141 · 0 | 141 / 141 | 141 |
| First Light, PCM exacto 306/308 | 126 | 126 · 0 | 126 / 126 | 250 (doble, −2 BPM frente a 252) |
| Neon Skyline, PCM exacto 83 | 124 | Abstención (candidato 109) | 154 / 109 | 109 (otro error) |
| Tectonic, control nativo LMMS, PCM distinto de 223 | 140 | 140 · 0 | 140 / 140 | 140 |

PCM históricos exactos: **2/3 aceptados y exactos**, MAE de **0 BPM solo entre aceptados**, una abstención; **ningún error emitido de mitad o doble**. Incluyendo el control distinto de Tectonic: 3/4 aceptados. La búsqueda amplia habría preferido un doble aproximado en First Light; lo evitó el prior de 100–160, no una resolución autónoma y demostrada de todos los múltiplos. El prior excluye mitades y dobles de los BPM de los cuatro bancos. En todos los casos aceptados las dos mitades coincidieron (dispersión 0 BPM); son mitades de una misma toma, no otras realizaciones. En Acid 309, BP había propuesto 115 y lo rechazó; en Neon, el reloj 304 sí había admitido 124. Este último es un coste real de cobertura; no se sustituye su valor histórico por 109 ni se propone un reemplazo global.

No encontré copia verificable del recorte Tectonic 223 (SHA PCM esperada en el manifiesto). El nativo se midió separadamente como control de tempo; **no** acredita reproducir notas o patrón del histórico. No se encontró una reserva musical no utilizada: todos los bancos son diagnóstico. Los ocho tests sintéticos no son una reserva musical.

## Reproyección de notas intactas

Pares exactos / pares de referencia por longitud; misma identidad, origen 0, 4/4 y ambas vueltas completas sin ambigüedad. Los pares están alineados por longitud y no implican motivos distintos. En mezcla son comparaciones con comandos del objetivo de banda, no certificación de fuente o preset.

| Brazo | 16 · 32 · 64 pasos | Pasos correctos / omitidos / añadidos | Fuera de rejilla / compases ambiguos |
| --- | --- | --- | --- |
| First Light, inserto grave · DET | 0/0 · 0/0 · 2/2 | 72 / 0 / 0 | 0 / 0 |
| First Light, inserto melódico · DET | 0/0 · 0/0 · 1/1 | 32 / 0 / 0 | 0 / 0 |
| First Light, mezcla grave · DET | 0/0 · 0/0 · 2/2 | 72 / 0 / 0 | 0 / 0 |
| First Light, mezcla melódica · DET | 0/0 · 0/0 · 0/1 | 32 / 0 / 241 | 0 / 4 |
| Acid, grave · DET | 0/0 · 0/3 · 0/1 | 39 / 65 / 0 | 0 / 0 |
| Acid, melódico · DET | 0/7 · 0/3 · 0/1 | 38 / 10 / 0 | 0 / 0 |
| Acid, grave · BP | 0/0 · 0/3 · 0/1 | 25 / 79 / 9 | 24 / 8 |
| Acid, melódico · BP | 0/7 · 0/3 · 0/1 | 3 / 45 / 15 | 10 / 7 |

Se reprodujeron los tres pares exactos de 64 pasos de los insertos de First Light (dos graves y uno melódico), con las capturas GROUPED idénticas a las de 306. En Tectonic se conserva el positivo histórico de 16 pasos sin reclamar una nueva comprobación. Neon no gana un patrón: su reloj se abstuvo y su repetición incompleta de 304 sigue sin validar. En Acid se habilitó la comparación de rejillas que había quedado sin puntuar en 309, pero no se obtuvo ningún par exacto con ninguno de los dos motores. El reloj correcto no compensó las omisiones o los pasos de más. No se exportaron notas, audio, pesos ni nuevos patrones de práctica.

## Alcance y fuentes

[Agregado y hashes](METRICS-310-DOTJAV.json) · [Código y receta](README.md) · [304](../PHASE16K-FINAL-304.md) · [305](../PHASE16M-FINAL-305.md) · [306](../PHASE16O-FINAL-306.md) · [309](../phase17c-dotjav/RESULT-309-DOTJAV.md). Una evaluación, un mecanismo. No detecta libremente el primer tiempo o el compás, no admite una deriva de tempo arbitraria ni modifica ninguna emisión. Linux CPU, no MSI Windows/CUDA ni hardware FM-1. No se modificaron CodexJav, el maestro privado, PRACTICE ni las ramas originales.
