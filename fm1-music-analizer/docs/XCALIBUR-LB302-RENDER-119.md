# XCALIBUR-LB302-RENDER-119 — entrada ciega de proyecto electrónico

**Fase 14 · 2026-12-04 · BLOCKED para reserva nativa.** El prerregistro, la verificación de una discrepancia real de PCM y el control causal son reproducibles. Ninguna inferencia, altura/ataque/final musical ni preset original se evaluó.

## Fuente y entrada congelada

[A song made with only LB302](https://lmms.io/lsp/18587), publicado por Xcalibur en abril de 2021. La ficha lista **Creative Commons (by)** sin especificar versión; mantener atribución y no replicar aquí audio, proyecto o datos. El proyecto declara LMMS 1.2.2, contiene 18 instancias LB302 y dos grupos de pistas de instrumentos, y la inspección estructural no halló rutas de sample externo. No se consultaron comandos de nota ni se abrió piano roll. Archivo fuente SHA-256 `7edab641f93ca9a56ea050cce953148c13018ebecdb1605899ce2f21f51a7114`. Prerregistro `5c58997530ff68044c85a73c20f73e4c0839d741ca83e0199eae1cf70ee71c67`: titular nativo sin cambios renderizado dos veces en LMMS 1.2.2, estéreo f32 a 44,1 kHz; solo si coincide PCM exacto se conserva un fragmento fijo de 14 s a partir del 40 %.

### Causa investigada

La diferencia **no es solo RIFF/PEAK**: los bloques PCM difieren ampliamente aun sin efectos. En la copia sin efectos se mutearon solo las cuatro instancias identificadas con `shape=7`, todas en la caja de ritmos. El [código LB302 fijado](https://github.com/LMMS/lmms/blob/94363be152f526edba4e884264d891f1361cf54b/plugins/lb302/lb302.cpp) asigna ese valor a WHITE_NOISE; el [oscilador](https://github.com/LMMS/lmms/blob/94363be152f526edba4e884264d891f1361cf54b/include/Oscillator.h) genera muestras mediante `fast_rand()`. El efecto de mutear esas cuatro pistas es medible en la copia seca, pero el residuo y el alcance del azar en la cadena nativa no quedan explicados completamente.

| Control (dos renders por fila) | Tramas en cada WAV | Tramas con PCM distinto | Máximo absoluto de diferencia f32 |
|---|---:|---:|---:|
| Proyecto exacto, mezcla original | 3.907.328 | 3.742.115 | 1,18099213 |
| Copia con 26 cadenas de FX deshabilitadas | 3.907.328 | 2.471.273 | 0,82553500 |
| Misma copia seca, más mute de 4 instancias WHITE_NOISE | 3.907.328 | 179.553 | 6,10948e−7 |

Nunca se comparó un render nativo con una copia seca como si fueran el mismo audio. La diferencia restante, aunque pequeña, incumple el criterio exacto. Los avisos de Carla y `lsmod` fueron conservados; no se atribuye el residuo a una causa no ensayada.

### Receta de reproducción y próximos límites

- LMMS tag `v1.2.2`, commit `94363be152f526edba4e884264d891f1361cf54b`, AppRun SHA-256 `7a4b1f6b892025e82ec47b364330d1c59ea658239cbede02390981651c750e3e`; NumPy 2.3.5 y SciPy 1.17.0 para leer y verificar PCM, sin usar modelos.
- Cada proceso nuevo: `QT_QPA_PLATFORM=offscreen SDL_AUDIODRIVER=dummy HOME=<directorio_de_render> AppRun render <proyecto> -a -s 44100 -x 1 -o <salida.wav>`. No reescribir WAV original. Comparar matriz PCM f32le completa por canal y SHA independiente del contenedor.
- Bypass causal: en copia XML de MMPZ, deshabilitar todos los 26 elementos `fxchain`, retirar sus nodos de efecto y dejar el resto intacto. Luego, sobre esa copia, mutear solo los cuatro instrumentos LB302 con `shape=7`, localizados en índices cero-basados 2/3/5/8 del grupo de ritmos. Los hashes de las seis salidas y contenedores están en [manifiesto](XCALIBUR-LB302-RENDER-119.json).
- **Abstención**: no hubo reserva nativa aceptada, ni cambio retrospectivo a tolerancia, ni selección del render “mejor”. Para un estudio posterior de una pista tonal aislada o de robustez a ruido aleatorio, prerregistrar esa condición antes de inferir y preservar correspondencia audio/referencias. No reportar como exactitud de la mezcla del autor, rendimiento de Dettato o evidencia de generalización comercial.
