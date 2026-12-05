# Jersey: acortamiento y división del mismo evento por REPAIR, cortes 179–181

Fecha: 2026-12-05 UTC. Fase 14. Desarrollo causal sobre [el banco 169–172](JERSEY-PATTERN-BUS-169-172.md), no reserva independiente. Grupo tonal y batería se mantienen separados. `confidence:null` / `BLOCKED_FOR_SELECTION`. No se modifica la salida stock ni se activa ningún corrector.

## 179 · JERSEY-GATE-WITNESS · PASS de QA causal

**Hipótesis.** En esta mezcla, la nota que REPAIR acortó tiene soporte periódico de la misma fuente después del recorte. Para contrastarlo se mantuvieron instrumentación, otras notas, bombo, posiciones y efectos. Sobre [el proyecto público CC0 del productor rikimaru_tokyo_japan_hardcore](https://lmms.io/lsp/23789), conservar la preparación 171 (incluida la corrección documentada de longitud del patrón); elegir sub_bass, slot pos 768, clave LMMS 56 / altura acústica 32, pos local 1344 (58,5 s). A: gate original de 96 ticks; H: 48 ticks, sin mover onset; O: omitir solo ese comando. Renderizar en solo y mezcla, con efectos stock P y bypass L de los cuatro canales ya descritos. Dos renders por brazo, 24 en total; comparación de PCM float32 sobre 47,5–60 s / 44,1 kHz, sin normalización. Los cuatro A coinciden con el PCM 171. Revisión LMMS alpha.2 `4e677cb6c6ab7ac8bec221097053753c1eb273e3` (GPL-2.0-or-later); NumPy 2.3.5 y SciPy 1.17.0. No se repitió inferencia.

**Criterio fijado antes del render.** Restar A−O y H−O, por separado en mezcla y solo. Exigir residuo entre ambos contrastes ≤1e−5 FS en [−100, +750] ms del ataque y señal precursora plana. Ajustar seno/coseno y DC a la frecuencia nominal en ventanas de 100 ms; exigir R² ≥0,80 y amplitud ≥0,002 FS. Bloques de 441 muestras, umbral RMS max(1e−4 FS, 1 % del pico RMS); su último bloque no es final audible ni Note Off. Abstenerse si no hay PCM reproducible, aparece un plugin requerido ausente, el contraste interacciona con otra fuente o no pasa la puerta periódica.

**Resultados.** Residuos máximos locales P: 3,50e−7 (A−O) y 3,28e−7 FS (H−O); L: 4,47e−8 FS en ambos. Prefijo A/H idéntico hasta al menos +350 ms. En A−O persiste la altura a +480, +620 y +700 ms (R² >0,99999 en mezcla P y L); H−O no supera R² 0,42 a +480 ms y no aporta esa altura a +620/+700. Los últimos bloques RMS quedan a +870 ms en A y +490 ms en H. La versión original respalda una continuación periódica mucho después de que REPAIR separe la nota; tampoco convierte automáticamente RAW en un final audible correcto.

## 180 · RAW-END-CARRIER-EDGE · FAIL como corrector

**Hipótesis.** El audio original y la procedencia de la nota podrían respaldar una restauración sin usar stems ni referencias. La entrada es PCM estéreo no modificado y enlace único GROUPED→REPAIR→RAW; salida: candidato de reemplazo de final o abstención. Filtro: MIDI 24–43, retención, onsets a ≤25 ms, prolongación propuesta 160–600 ms, RAW de ≥400 ms, dentro de soporte, sin solapar otra emisión de la misma altura. En mono medio, ajustar seno/coseno nominal con Hann de 80 ms, centro a REPAIR−60 ms, un tercio y dos tercios de la extensión, RAW−80 ms, y RAW+170 ms. Las cuatro primeras ventanas exigen amplitud ≥0,002 FS, R² ≥0,80, razón amplitud máxima/mínima ≤1,5 y desfase absoluto circular ≤π/6 frente a la primera. La última debe quedar ≤20 % de la menor amplitud anterior. Si falta soporte o hay conflicto: abstenerse.

**Resultado.** En las cuatro trazas, un único candidato pasó elegibilidad temporal y se abstuvo por solapamiento (0 de 1 activaciones, 0 de 4 archivos editados). En el control, la regla aceptó la nota de gate largo **y** una fuente de relevo coherente a la misma altura; ambas señales se reducen al mismo PCM s16le (hash compartido en el manifiesto). Una nota continua más allá de RAW se rechazó. El test positivo por sí solo no identifica propiedad de la portadora. No hay reserva independiente ni estimación de confianza; no promover ni borrar la emisión competidora automáticamente.

## 181 · QA de la edición atómica · PASS diagnóstico, BLOCKED como selector

En XPM, las dos emisiones GROUPED de la altura 32 vienen del **mismo token RAW 70**: la variante del token se acorta 390,217 ms y el slot 0 de su misma ventana genera un evento nuevo 19,439 ms después. La emisión nueva no conserva raw_id en la salida REPAIR; la traza de candidatos sí aporta vínculo de ventana y token. Restaurar solo el final RAW produce un solapamiento nuevo de 370,777 ms. La pareja de control restaura el primer final y retira **solo** el candidato insertado; hecho a posteriori con este testigo causal y referencias conocidas, no una regla.

| XPM, mismos 10 comandos | Inicio TP/FP/FN | Nota completa TP/FP/FN | F1 completo |
|---|---:|---:|---:|
| GROUPED intacto | 10/64/0 | 0/74/10 | 0,00 % |
| Extensión sola (solapamiento inválido) | 10/64/0 | 1/73/9 | 2,38 % |
| Edición conjunta oracular | 10/63/0 | 1/72/9 | 2,41 % |

Altura corroborada, inicio/final contra comando (no contra la cola), mir_eval 0.8.2, onset ±50 ms, tolerancia final max(50 ms, 20 % de la duración), y mismo corte de emisiones ≤ alcance 171 (inicio <11,70 s). Pareja oracular: identidades completas +1/−0, ataques +0/−0; 18 emisiones de batería conservadas fuera de la métrica tonal. El caso muestra por qué debe evaluarse todo el grupo relacionado aunque suba el F1. No justifica suprimir nuevos ataques con la misma procedencia: pueden ser reparaciones beneficiosas. Criterio de aceptación para uso futuro: no añadir FP, no perder ataques ni notas completas, pasar reediciones independientes con positivos y con reataques genuinos, unísonos y ecos negativos.

[Manifiesto de resultados y hashes](JERSEY-RAW-END-EVIDENCE-179-181.json), SHA-256 `d36601353f3f2fa37535047265d3f0355f132a17d55df81f7afe0224f81bdb93`; planes 179/180 `588c4e8a0d21747bb9eb48090987e197d697da50bafa9997e61f7923d663513d` y `33f44eb86005dbfb9c1147a18e7582dfafc5d63f0d6fefa38a57f1be319ef5d1`. No incluye PCM, proyecto ni pesos redistribuidos. El análisis 179 tardó ~1,9 s sin inferencia; el proponente 180 y la puntuación 181 tardaron menos de 1 s cada uno en esta máquina, incluido arranque. Coste de producción no estimado. No se modificaron Codex ni el maestro.
