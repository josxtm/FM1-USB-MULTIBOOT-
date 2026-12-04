# DETTATO-REPAIR-CAUSAL-96

04/12/2026 · External Intelligence Fase 12 · validación científica

**PASS para atribuir estas regresiones a operaciones concretas y transferir vectores de observación. FAIL para el filtro de final acústico ensayado. BLOCKED para cambiar las decisiones de producción.** No se modifica la rama de Codex, la PR ni el maestro. Se conservan la selección bloqueada y `confidence:null`.

## Dónde se pierde una nota

[Dettato 2.0.1](https://github.com/kobimusic/dettato/tree/v2.0.1) dispone de tres operaciones distintas. RAW entrega candidatos por altura y voz. REPAIR usa evidencia del propio modelo, ocho segundos por ventana y contexto de notas de igual altura; recibe una nota convertida a un token, no un instrumento confirmado (campo de instrumento inicial 0). La confianza RAW codifica velocidad para esa entrada, no probabilidad calibrada.

- **Eliminar por puntuación**: dentro de la ventana propia, una puntuación interna de conservación menor que 0,4 descarta el token. **Eliminar por frontera**: si el inicio propuesto sale de la ventana [0,8), se sustituye el score operativo por −1 aunque el original fuese alto. Un token no visitado por ninguna ventana pasa al resultado sin edición del modelo; una ventana con más de 4096 tokens también se omite. Un inicio negativo RAW puede pasar por REPAIR; no significa que deba exportarse.
- **Editar inicio y duración**: corrección de inicio en bins de 5 ms dentro de ±0,5 s; nuevo final igual al inicio editado más la duración escalada con factor exponencial en pasos de 0,05 log. El código protege un mínimo de 1 ms a la entrada y 10 ms a la salida de REPAIR. El mismo token conserva su altura. No hay, en esta etapa, una fusión explícita de dos tokens conservados: un alargamiento más una eliminación pueden producir una sola nota aparente.
- **Inserciones**: dos candidatos por token, con umbral 0,6 y corrección de altura/tiempo para cada propuesta. El antiduplado de REPAIR descarta inserciones cercanas a un token conservado de igual altura (distancia menor que 30 ms), y compara inserciones entre sí; no elimina un token conservado por tener cerca otro conservado.
- **GROUPED**: usa el instrumento predicho y la pertenencia a grupo; al construir cada pista sí elimina el segundo candidato de igual altura a ≤30 ms dentro de esa pista. No es la misma operación ni sucede por coincidir la altura en pistas distintas. El pipeline eleva el final a un mínimo de 30 ms en el eje interno antes de agrupar; el empaquetado de pistas aplica un mínimo de 20 ms en el eje original. Los programas GM son hipótesis, no identificación de instrumento ni evidencia independiente. No se asignó causalmente el recorte de eventos fuera del banco a la deduplicación: son casos distintos.

## Ensayo causal

Capturar copias de los candidatos que devuelve `model.candidates` y de `edits` en la ejecución habitual, sin cambiar arrays, umbrales, orden o modelos. Conservar permutación exacta de RAW a tokens ordenados, eje de afinación y su escala al WAV, puntuación original y efectiva, ventana, inicio/fin crudos y propuestos, clase de edición, inserciones y resultado posterior. No aproximar la correspondencia por cercanía. Repetir `apply` de serie con los datos capturados: los eventos reconstruidos son idénticos. Después variar una sola operación en copias para observar sus efectos. Las referencias intervienen únicamente al puntuar. Comparación uno a uno comprobada con `mir_eval 0.8.2`, semitono exacto, ±50 ms inicio y máx(50 ms, 20 % del gate) para final de comando; no final audible.

La captura reprodujo los eventos previos de [Dancer, corte 87](DOT-TO-CODEX-HANDOFF.md) y [Tectonic, corte 89](LMMS-TECTONIC-BELL-89.md) en el ámbito puntuado, además del caso G2 de ThreeOh, reconstruido con el render de Acid Banger de Vitling (CC BY 4.0, revisión `bb93d972d9c656fe0acc861c94a492b56634d5e7`, Node 24.22.3 y node-web-audio-api 2.3.0). LMMS 1.2.2, revisión `94363be152f526edba4e884264d891f1361cf54b`, proyectos legítimos del paquete (Dancer CC BY-NC, Tectonic CC BY según el inventario). Comparar hash del bloque PCM de Dancer: no modificar el sello RIFF original. Ejecutar CPU, PyTorch 2.7.1, audio mono a 16 kHz, mismos pesos que los bancos previos, guardia offline de conexión Python. Son renders musicales, no un banco ciego de generalización. Se puntuó solo REPAIR en las ablaciones, sin extrapolarlas a GROUPED.

| Banco, operación | Inicio TP/FP/FN | Completa TP/FP/FN | Identidades completas vs. REPAIR |
|---|---:|---:|---:|
| Dancer sub, RAW | 22/0/2 | 17/5/7 | +3 / −0 |
| Dancer sub, REPAIR | 18/1/6 | 14/5/10 | referencia |
| Dancer sub, GROUPED | 18/1/6 | 14/5/10 | +0 / −0 |
| Dancer sub, conservar solo finales RAW de tokens retenidos | 18/1/6 | 15/4/9 | +1 / −0 |
| Dancer sub, anular solo el rechazo de score | 22/1/2 | 16/7/8 | +2 / −0 |
| Tectonic mezcla, RAW | 157/50/17 | 147/60/27 | +10 / −5 |
| Tectonic mezcla, REPAIR | 142/17/32 | 142/17/32 | referencia |
| Tectonic mezcla, GROUPED | 142/17/32 | 142/17/32 | +0 / −0 |
| Tectonic mezcla, conservar solo finales RAW de tokens retenidos | 142/17/32 | 137/22/37 | +0 / −5 |
| Tectonic mezcla, anular solo el rechazo de score | 157/50/17 | 152/55/22 | +10 / −0 |

- Dancer: los cuatro ataques válidos perdidos pasaron al rechazo por puntuación (ninguno por frontera). De las tres notas completas perdidas, dos corresponden a ese rechazo y una a un final que se prolongó. En el caso de altura 33, el primer final pasa de 6,600679 a 7,040315 s, y el ataque siguiente cae por score 0,145047. El primero sigue retenido (0,975209). El agrupador no fusionó esos dos eventos: al recibirlos ya solo quedaba uno. La inserción adicional no recuperó un ataque de referencia.
- Tectonic: las 15 pérdidas de ataque y las 10 identidades completas RAW perdidas corresponden al rechazo de score. De los ataques, 14 de las pérdidas eran de la voz Bell. El mismo filtro también evita 33 FP de inicio. Anularlo recupera 10 notas completas pero añade 38 FP completos. El editor de finales aporta cinco identidades completas legítimas: restaurar todos los finales RAW de los retenidos elimina exactamente esas cinco. Entre REPAIR y GROUPED desaparecen tres eventos al borde, de inicio −10 ms previamente pasado sin edición, fuera de la métrica; no equivalen a 3 pérdidas musicales.
- No se vieron expulsiones por frontera en estos dos bancos; se valida esa ruta con vector artificial, no se presenta como causa observada.

- ThreeOh G2: RAW y REPAIR conservan los dos ataques (2/0/0). El primer final pasa de .276602 a .331800 s, sin baja de score (0,924994); la etapa agrupar conserva el final erróneo. Nota completa RAW 2/0/0 → REPAIR 1/1/1. Retroceder solo el final recupera exactamente una identidad, sin pérdida en ese vector.

## Criterio selectivo ensayado y abstención

Se ensayó solo sobre tokens retenidos: extensión propuesta 75–350 ms, ataque movido a lo sumo 25 ms, cuerpo ≥110 ms, altura 50–1.000 Hz, ventanas Hann [−65,−15] y [+20,+70] ms respecto al final RAW. Se exige cuerpo ≥0,005 RMS, energía explicada por cinco armónicos ≥55 % y caída ≥18 dB tanto de amplitud total como de componente armónica. Se busca la mejor rejilla de −20/0/+20 cents del cuerpo y se fija para el lado posterior. Solo propone **límite acústico local**, no Note Off. Nunca acepta un evento fuera del WAV ni relaja reglas originales.

**Cero propuestas** en 18 tokens retenidos Dancer y 169 con edición activa Tectonic, y 2 en ThreeOh; ninguno de los retenidos por pasar sin modelo recibe corrección. El alargamiento G2 (~55 ms) queda fuera del intervalo congelado de la regla. La batería inicial aceptó 2 cortes secos y se abstuvo en 9 controles (sustain, AM, modulación continua de fase, cola, eco temprano, reataque, percusión, nivel bajo, fuera de soporte). La prueba independiente sintética presenta un descenso temporal de nivel al 2 % durante 115 ms, con una única excitación y continuidad de fase: el criterio acepta falsamente los **dos** (MIDI 55 y 64) antes de que reaparezca la misma nota. No aumentar la cobertura: tanto una extinción aparente como un salto de fase son insuficientes para certificar fin o reataque. No se estima calibración ni se recomiendan cambios de umbral.

## Vectores para Codex

[Vector JSON y salidas observadas](DETTATO-REPAIR-CAUSAL-96-VECTORS.json), SHA-256 `af06d0bac736103af0237ddfd2ba31c3b27b1f59ee0536fb6106047049ffffc0`. Con un candidato simulado (sin pesos), pasar las cuatro entradas p48/.02/.09, p49/.10/.21, p60/.50/.65, p60/.52/.69, todo en segundos y con score RAW 0,8. Simular:
- p48: el inicio propuesto −.01 y score .9 originan score efectivo −1, se descarta.
- p49: score .39, se descarta aunque el inicio permanezca en ventana.
- p60: quedan las dos entradas originales; primera se prolonga a .92. Inserción p60/.513/.80/.99 se elimina por proximidad; inserción p60/.561/.65/.75 pasa.
- Inserción p62/.70/.85/.59 no pasa; inserción p63/.75/.90/.60 sí.
- Resultado de REPAIR: `[60,.50,.92,false], [60,.52,.69,false], [60,.561,.65,true], [63,.75,.90,true]`. GROUPED: mismo grupo para todos da 3 eventos, dedup 1; con segundo p60 en grupo distinto quedan 4, dedup 0. Compara los límites y el contenido antes y después; no dejes que el observador influya en la salida.

Interfaz de observación: ID estable `window_input_index` + ID de RAW vía permutación, para inserciones `window/input_token/slot`, con coords explícitas `retuned` y `original`; marca pases directos, eventos sin identidad resoluble y salida serializada. No usar propuestas o etapas del mismo motor como evidencia independiente. Los modelos y fuentes de Dettato están identificados como Apache-2.0; aquí no se redistribuyen pesos, audio ni código de producción.

## Integridad y coste

- SHA-256 de `plan.json` (evidencia de laboratorio privada): `0fe003bbc7cae73eb357f1e3e0c3cc0a30147d802e5c5baaa5da563d88f76057`.
- SHA-256 de `dancer-sub.json` (evidencia de laboratorio privada): `d17d6d713ac5de05501d56373248fef7a0fd743cdc344b0679a1686265fb0a19`.
- SHA-256 de `tectonic-mix.json` (evidencia de laboratorio privada): `27fc2a52dec52824f38a73c1f99d97351b590729987f8979713042e1d61ab823`.
- SHA-256 de `threeoh-g2.json` (evidencia de laboratorio privada): `418a4fbec0a569eb0acdcdfdb4eb5132380abef8b380e54aed5c57299060cc36`.
- SHA-256 de `scored.json` (evidencia de laboratorio privada): `d23dc579e1fd269d918f8d395f1555fea01dd696d75c5ac174822104db88e5b3`.
- SHA-256 de `end-plan.json` (evidencia de laboratorio privada): `314855924f07e6ae8872b4e4bdc8d0584ae1ba5addd3e00414045c0dc5840d69`.
- SHA-256 de `end-controls.json` (evidencia de laboratorio privada): `bc68142913547f9cd3d9fdae8e55caeb22d0447f842aabb6bea76a4c1ade1f11`.
- SHA-256 de `held-end.json` (evidencia de laboratorio privada): `d326dc31e9fa5ce2258b33ad6062e3996df5db75f274b422eb2ac8981c5ca0b9`.

Pesos congelados Dettato/transcriptor, reparación, agrupación: revisiones `a0d1e354d282c4ed458b83b287065587979b053e`, `5633f28ee330a48bc31bdd3f9f98bb1a71206141`, `5a94cea2329f53228d7bcf1fd6a9f8d9778cc75b`. Inferencia y captura, CPU: Dancer 77,85 s / 1.561 MiB, Tectonic 83,72 s / 1.581 MiB (ambos concurrentes), G2 25,36 s / 1.216 MiB (aislado). No se mide la carga de pesos ni el coste incremental de la captura.
