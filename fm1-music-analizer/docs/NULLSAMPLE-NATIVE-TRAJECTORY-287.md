# NULLSAMPLE-NATIVE-TRAJECTORY-287 · El reloj del oscilador del bajo 808

**PASS para una referencia sintética de trayectoria en un stem aislado; diagnóstico, no corrector ni reserva independiente.** Fase 16D, 5 de diciembre de 2026 UTC. Conserva el BLOCKED de 286 para tratar como altura acústica el MIDI de comando sin corroboración.

## Qué información nueva aporta

La frecuencia instantánea que usa realmente el sintetizador queda disponible mediante un observador pasivo antes de generar la sinusoide. Así puede contrastarse una discrepancia entre el target MIDI y el PCM sin transponer notas, corregir el reloj ni retocar el umbral del ensayo anterior. Mismo fragmento y mismo motor que el 286; la prueba aporta un testigo nuevo, no un grupo adicional.

[Nullsample (nullsample.maqsudjon.com)](https://huggingface.co/datasets/Maqsudjonpolatov/nullsample-multitrack/tree/3b22000b2f3dffc69b9d7654ca62e53f1b153754), audio/JSON CC BY 4.0. Motor [c912de6](https://github.com/maqsudjon-cell/nullsample/tree/c912de6da8dc5c66871a8acb8c0441a2d4666193), AGPL-3.0-or-later; 54 archivos extraídos selectivamente y comprobados mediante sus blobs Git. Node v24.22.3 x86-64, sin instalar dependencias npm, NumPy 2.3.5 y FFmpeg 7.1.5. Protocolo congelado `fe22292021392753dbf4e500b536252798b3675b888a79ffa40030fb656ea4db`.

## Control de no interferencia y comparación

1. Cargar el preset `hyperpop` y renderizar solo el bus `bass808`, semilla `NULL-0001`, 44.100 Hz. Dos procesos con el motor original y un tercero con una copia de observación que solo registra índice absoluto, frecuencia `f` y amplitud antes de multiplicar la sinusoide. Consultar [la operación original](https://github.com/maqsudjon-cell/nullsample/blob/c912de6da8dc5c66871a8acb8c0441a2d4666193/core/bass808.ts). WAV PCM16 y PCM interno float32 idénticos entre los tres renders. Traza continua de **5.027.210 muestras**; mismo número de tramas que el MP3 publicado una vez decodificado. Los 174 comandos conservan pitch y los extremos del JSON difieren como máximo 0,050 ms de su tiempo en muestras.
2. Mantener las 20 ventanas de 140 ms del 286 y su mismo pico espectral, banda y tolerancia de ±50 cents. Medir Pearson a desfase cero entre los canales medios del MP3 decodificado y del render nativo. Comparar el pico con el MIDI de comando y con la mediana de la frecuencia de la traza, ponderada por Hann² y amplitud² del oscilador. Registrar por separado la extensión P5–P95 de esa traza.
3. Reproducción del controlador: comparar SHA del PCM/L/R intercalado y WAV de las tres ejecuciones, sellar la traza; medir solo sobre ventanas activas con ambos RMS ≥0,001 FS, con la misma función de 286 de búsqueda de FFT de 65.536 puntos en 25–230 Hz. En esta fase no se modifica ni se ejecuta un transcriptor sobre los estados internos.

## Resultado

- **20/20** ventanas acústicamente activas y con correlación de ambos PCM ≥0,9 en el reloj original. Mínima: **0,999340**. No prueba igualdad PCM con el MP3 ni sincronía de todas las secciones de la mezcla.
- Pico del MP3 frente al comando: **6/20**, como en 286. Pico del MP3 frente a trayectoria nativa: **20/20**. El PCM original sin pérdidas da los mismos recuentos.
- **14/20** ventanas corroboran la trayectoria, no la altura nominal. **16/20** presentan una extensión P5–P95 superior a 50 cents. Hay seis comandos con bandera `glide` entre los probados; no se atribuyen los 14 casos únicamente a esa bandera.
- 3,37–3,47 s por render y aproximadamente 1,49 s para el análisis. RAM y ARM64 físico no medidos. Los hashes permiten comparar sin compartir el audio o la traza.

## Transferencia

Se admite el reloj de trayectoria solo para esta cadena, este stem y las ventanas corroboradas. Mantener columnas separadas para altura de comando, trayectoria de fuente y estimación desde la mezcla. No adjudicar instrumento o Note Off por una trayectoria y no entrenar un selector con 20 ventanas de la misma semilla. Los stems tienen procesamiento de máster distinto de la mezcla; no sustituir la mezcla con su suma. `confidence:null` / `BLOCKED_FOR_SELECTION`. Rollback: omitir el observador local y conservar el motor original intacto.

[Evidencia agregada y hashes](NULLSAMPLE-NATIVE-TRAJECTORY-EVIDENCE-287.json), SHA-256 `4878037c17bf6945b0405baa908dc5af2ced74adab78511d18da4288189a5d70`. No se publican PCM, traza, partitura, código instrumentado ni pesos.
