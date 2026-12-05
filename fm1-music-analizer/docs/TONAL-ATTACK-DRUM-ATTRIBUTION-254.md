# MilkyGoose: la envolvente tonal altera las falsas emisiones de percusión · 254

**Diagnóstico causal; no clasificador aprobado.** Se repite el bajo aislado 248 a ganancia fija. Se cambia solo el tramo inicial tras cada uno de sus 12 comandos, no la altura ni las muestras posteriores. El brazo 5 ms dejó el PCM **idéntico** al original: la rampa acabó antes de afectar al audio. Es control nulo, no prueba de robustez a una intervención real. Con 25 ms, las emisiones de percusión sobre audio puramente tonal subieron de **6 a 24**.

| Entrada | Emisiones de percusión | Cercanas a 16 bombos a ±50 ms | Ruta |
|---|---:|---:|---|
| Bajo intacto | 6 | No hay bombo | Orquestal |
| Bajo, rampa 5 ms (PCM idéntico) | 6 | No hay bombo | Orquestal |
| Bajo, rampa 25 ms | 24 | No hay bombo | Orquestal |
| Bombo aislado | 16 | 16 | Kit |
| Bajo + bombo | 14 | 6 | Orquestal |
| Bajo, rampa 25 ms + bombo | 23 | 8 | Orquestal |

Los emparejamientos temporales en mezcla **no son atribuciones confirmadas**. Incluso sin bombo, seis emisiones del brazo B25 coincidieron con tiempos de la rejilla contrafactual del bombo. La ruta orquestal no cambió entre bajo solo, bajo modificado y mezclas; cambió comparado con bombo solo. Las etiquetas espurias del bajo cambiaron de GM36/41 a GM36/38 sin cambiar el sintetizador. No adoptar un veto por GM o por coincidencia temporal ni suavizar universalmente los ataques.

## Reproducción

Usar la [realización aislada 248](MILKYGOOSE-BASS-ISOLATION-248.md), media mono a 44,1 kHz. En cada comando original, multiplicar las primeras `round(ms·44.1)` muestras por `(1−cos(πi/N))/2`. Fuera de esos intervalos la señal es idéntica. Bombo propio: `0.21·exp(−t/0.042)·sin(2π(44t+105·0.014·(1−exp(−t/0.014))))` durante 160 ms, 16 golpes separados por `60/128` desde 55 ms. Sumar en float64 y convertir a float32 una vez. Revisiones y pesos Dettato 2.0.1 de 247, únicamente etapa percusiva; conservar ruta y emisiones y medir asignación temporal uno a uno. Sin cambios en los umbrales.
   
[Agregado y hashes](TONAL-ATTACK-DRUM-EVIDENCE-254.json), SHA-256 `bd5e58d306d13db0571a4d23b07cccaedc8d5f58da9cb54cf138d1472f55f076`. x86-64 CPU ~1,14–1,47 s por brazo / 401,7 MiB RSS máximo de proceso, no ARM64 físico. La referencia de comandos solo genera los contrastes, nunca entra en una decisión. Licencias como en 245–247, sin redistribuir audio. Rollback: no hay cambios de producción. `confidence:null/BLOCKED_FOR_SELECTION`.
