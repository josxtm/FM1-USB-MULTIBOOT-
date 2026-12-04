# DETTATO-WINDOW-COUNTERFACTUAL-97

04/12/2026 · External Intelligence Fase 12 · validación científica

**PASS para detectar dependencia del contexto de ventana sin cambiar el audio. FAIL para la invariancia completa de +8 s en Tectonic. BLOCKED para reubicar ventanas, conservar RAW por defecto o activar un selector.** La selección sigue en `BLOCKED_FOR_SELECTION` y la confianza en `null`.

## Hipótesis causal

Con RAW y evidencia interna idénticos, la posición de las ventanas de REPAIR puede cambiar el resultado musical. Hay dos efectos distintos: (a) las notas vecinas que recibe la red y sus tiempos dentro de la ventana alteran la predicción aprendida; (b) un inicio propuesto fuera de la ventana altera la admisión incluso si la red recomienda conservarlo. La abstención no se decide por proximidad a una frontera: que una reparación cambie con otra partición no demuestra cuál de las dos es correcta.

## Reproducción

- [Dettato 2.0.1, fuente y licencia Apache-2.0](https://github.com/kobimusic/dettato/tree/v2.0.1), CPU PyTorch 2.7.1, NumPy 2.2.6 y `mir_eval 0.8.2`. Configuración original `keep_th=.4`, `insert_th=.6`, máximo 4096 tokens por ventana, `L_WIN=8` s; sin cambiar el veto, mínimos ni antiduplado. Pesos de [Evidence](https://huggingface.co/kobimusic/dettato-evidence/tree/5633f28ee330a48bc31bdd3f9f98bb1a71206141), SHA-256 `25f06767a6ad72a9d409701b11ae500bd54622b3d7ddde8dd51152a148a3833a`. Código de `repair.py`: `f408c925945447c4dbab0decc63e93767a0d3c8c72f849ab9cad94f582c32ea8`.
- **Tectonic** de Farbro, [receta LMMS fijada](LMMS-RENDER-REPRODUCTION.md); fuente de demo CC BY según el inventario LMMS. Se usó el fragmento original de 604.800 frames a 44,1 kHz, sin alterar nivel, no la mezcla Bell aislada del corte 96. SHA-256 del WAV `61b06a2e779b2627e8b6e6e45552e19b87af5f4603299d9dac1868cf79277bf8`; referencia `84c2c7a60ed73e096b4d1545a1f16e2b2e6a0f2834264a4a81f9acc957b76386`.
- **Neon Skyline**, [receta Vibez fijada](NEON-SKYLINE-RENDER-REPRODUCTION.md): primeros 672.000 frames a 48 kHz nativos del mix del demo del repositorio Vibez (GPL-3.0-or-later), sin kit añadido ni cambio de render. SHA-256 del WAV completo `4dfc27d04fa2556a7dec29ac2bd3fa635b3efa9b0bcaffcb1bd66cf4f3b40bf7`. Referencias originales de bajo `34d1e9d891faeb2855c0d76173ad48b20289f34115974aebb28fcc3d672d89ac`, acordes `8421e01bb27d93ddaefee8a07043a67a0f6cb8ed2ebe87a1e14cd6cfc0ca95c5`, lead `d6c5668cad996938ca1b16415028b7619fc0feb7d7ef39c615b5031e05dd023c`. Son composiciones renderizadas de autores/cadenas distintos y previamente conocidas: no son reserva nueva ni grabaciones comerciales.
- Conservar audio a nivel original, promediar estéreo y remuestrear mediante `Audio.at(16000)`. Ejecutar `pitched` con los pesos locales; interceptar `repairer._run(res, ev)` para copiar las entradas sin alterar las salidas. Las dos ejecuciones tuvieron factor de afinación 1. Guardar etiqueta de etapa, índice de token ordenado y puntuación antes/después del veto. No tratar los 769 valores ni la puntuación de conservación como probabilidades.
- Puntuación posterior de REPAIR (no reagrupado) uno a uno comprobada con `mir_eval`: semitono exacto, ±50 ms de inicio y final dentro de máx(50 ms, 20 % del gate). Referencias con inicio en [0,5 s, T−0,5 s) y final hasta T−0,1 s; predicciones con inicio en el mismo intervalo y duración positiva. El final es de comando, no corresponde al final audible ni se usa en inferencia. Las identidades se refieren a índices de la referencia congelada, no a coincidencias musicales presumidas entre motores.
- Plan SHA-256 `d5b3cb58d1660281e330e4c768fc6951c0e197c50bcae4325575ff5d2913e216`. En la comprobación previa se rechazó 44,1 kHz como asunción para Neon; se fijó 48 kHz nativo y se conservó el objetivo de 14 s **antes de inferir Neon**. No se retocó ningún umbral ni selección de notas. Véase [manifiesto agregado](DETTATO-WINDOW-COUNTERFACTUAL-97.json), hash del agregado local `07203a4cdf97152ce6a3812d1a6e912e9e160ea7f0cdf43f7744d2513d4acb19`.

```text
k, perm = input_notes(RAW)                 # copiar, no editar el productor
ev = congelar(evidencia[perm])
para Δ en {0, 2, 4, 6, 8} segundos:
    k2 = copia(k); k2.on += Δ; k2.off += Δ
    E = REPAIR.edits(k2, ev)               # ventana original [0,8) en reloj local
    P = REPAIR.apply(k2, E)
    devolver P con reloj restado Δ y factor de afinación original
    puntuar solo tras devolver P
verificar Δ=0 exactamente contra REPAIR original

para cada frontera natural b con vecinos en ambos lados:
    L = tokens [b−1,b); R = tokens [b,b+1)
    con reloj local fijo t0=b−1 y mismos tokens/evidencia:
        comparar candidates(L+R) con candidates(L) y candidates(R)
    medir cambios de score/tiempo antes de aplicar veto
```

## Resultados

La segunda ejecución completa de Tectonic reprodujo exactamente los candidatos, las decisiones, las salidas y las identidades de la primera, incluidos los tres casos negativos. Coincidieron también los SHA-256 de tokens y evidencias. No se repitió la captura completa de Neon.

Orden TP/FP/FN; precisión, sensibilidad y F1 de nota completa en porcentaje. “Ganadas/perdidas” compara identidades completas con REPAIR de serie, no con RAW.

| Composición | Reloj (s) | Altura/inicio | Nota completa | P / S / F1 | Ganadas/perdidas | Cambios de conservación, tokens comunes |
|---|---:|---:|---:|---:|---:|---:|
| Tectonic | +0 | 144/16/30 | 144/16/30 | 90,00 / 82,76 / 86,23 | +0 / −0 | 0 |
| Tectonic | +2 | 143/21/31 | 143/21/31 | 87,20 / 82,18 / 84,62 | +2 / −3 | 14 |
| Tectonic | +4 | 136/25/38 | 136/25/38 | 84,47 / 78,16 / 81,19 | +0 / −8 | 23 |
| Tectonic | +6 | 141/14/33 | 141/14/33 | 90,97 / 81,03 / 85,71 | +2 / −5 | 14 |
| Tectonic | +8 | 144/16/30 | 144/16/30 | 90,00 / 82,76 / 86,23 | +0 / −0 | 0 |
| Neon Skyline | +0 | 27/0/3 | 24/3/6 | 88,89 / 80,00 / 84,21 | +0 / −0 | 0 |
| Neon Skyline | +2 | 28/0/2 | 25/3/5 | 89,29 / 83,33 / 86,21 | +1 / −0 | 1 |
| Neon Skyline | +4 | 29/0/1 | 28/1/2 | 96,55 / 93,33 / 94,92 | +4 / −0 | 2 |
| Neon Skyline | +6 | 28/0/2 | 26/2/4 | 92,86 / 86,67 / 89,66 | +2 / −0 | 1 |
| Neon Skyline | +8 | 27/0/3 | 24/3/6 | 88,89 / 80,00 / 84,21 | +0 / −0 | 0 |

RAW de Tectonic: 157/50/17 de altura/inicio; 148/59/26 completas. RAW de Neon: 29/1/1 y 27/3/3. GROUPED de serie tuvo los mismos recuentos que REPAIR de serie en el ámbito evaluado. No se repitieron otros motores: el contraste aísla solo REPAIR. Tiempo de adquisición original con dos procesos en paralelo: ~74 s y ~77 s, pico RSS ~1,580 y ~1,590 GiB por proceso, respectivamente; no es una medida de latencia de despliegue.

- **Cohortes con reloj idéntico**, ±1 s de la frontera de 8 s: Tectonic, 20+17 tokens, **4/37** cruzan el umbral aprendido .4 al separar o reunir a los vecinos. Neon, 4+3 tokens, **0/7**. Ninguno cambió inicio ≥10 ms o fin ≥50 ms en esta ablación. Aquí ni el veto ni el reloj local explican esos cuatro cruces.
- **Reloj +2 s** de Tectonic: se observó un candidato con score ≥.4 rechazado por frontera; esto no acredita que la nota fuera correcta. En Neon no se observó ese veto; con +4 s se editó ≥50 ms el final de dos tokens conservados en ambos relojes. No se atribuyen las cuatro recuperaciones exclusivamente a sus finales.
- **Control +8 s**: preservó las identidades puntuadas de ambos bancos y todas las decisiones en tokens visitados en ambas condiciones. No cumplió la tolerancia original de 0,2 ms en toda la salida de Tectonic: tres inicios RAW negativos se saltan REPAIR en el caso original, pero son visitados con +8 s; el final cambió hasta **16 ms** al volver al eje original. Para los eventos de inicio no negativo, constatación posterior: máximo `1.78e−15 s` en ambos bancos. El caso negativo debe etiquetarse como paso directo fuera del dominio de las ventanas originales y nunca activarse por desplazamiento.

## Transferencia y abstención

Para QA, conservar como observables `token_index`, pertenencia a la cohorte, `window_start`, score antes de veto, score operativo o marca de paso directo, inicio/fin crudos y propuestos, escala de afinación y procedencia separada de inserciones. Los desplazamientos y la unión de cohortes son **contrafactuales de diagnóstico**, no entradas nuevas al motor de producción; no votar por ventanas ni elegir el reloj por F1. El mismo +4 s recuperó cuatro notas completas de Neon, pero perdió ocho correctas en Tectonic y añadió nueve falsos positivos netos. No se puede aprobar ese desplazamiento, retirar el veto ni usar desacuerdo como confianza. Una siguiente prueba necesitaría evidencia acústica local independiente y reservas congeladas con mejoras y regresiones de REPAIR, incluidos reataques, resonancia, efectos y controles de modulación.

No se publican audio, MIDI, evidencia neuronal, pesos ni código del maestro. No se modifican la PR #119, la rama de Codex, la v2.77 ni el recuento privado de estabilidad.
