# NIFTYSARDINE-RENDER-ADMISSION-147 — bajo ZynAddSubFX con y sin compresor

**Fase 14. PASS de repetibilidad PCM para el bajo aislado; mezcla original BLOCKED.** Nueva procedencia: [NiftySardine, Klyschiga kromatiska klockor](https://lmms.io/lsp/24734), ambient producido en LMMS. La página indica Creative Commons (by), sin identificar versión. Sin redistribución del proyecto, audio ni eventos. No es una grabación comercial ni una simulación del FM-1.

## Receta y controles congelados

- MMPZ original con SHA-256 `efb3d8c158d329400b55590eb266bb55c6da1335ad7a49b88edb518ef1ec8b83`. [LMMS 1.2.2 oficial](https://github.com/LMMS/lmms/releases/tag/v1.2.2) en Linux, commit `94363be152f526edba4e884264d891f1361cf54b`, AppImage SHA-256 `6cdc45a0699b8cd85295c49bcac03fcce6f3d8ffd7da23d646d0cb4258869b76`. Extraer AppImage y conservar la ruta `squashfs-root/AppRun` sin resolver su enlace; el arranque depende de esa ruta. Ejecutar `AppRun render <proyecto> -a -s 44100 -x 1 -o <archivo.wav>` con Qt offscreen, SDL dummy y HOME inicial vacío por proceso.
- F conserva el original. Para B y D, descomprimir zlib de MMPZ después de los cuatro bytes de longitud, aislar la pista activa 3 (índice base cero, Dark Bass 1, ZynAddSubFX), conservando el resto de parámetros de audio y los 22 objetos de nota de su patrón activo. No hay arpegiador ni generador de acordes en esa pista. B conserva su compresor LADSPA Calf; D solo pone `instrumenttrack/fxchain.enabled=0`. La secuencia de objetos programados tiene el mismo SHA en ambos; sin tocar duraciones ni normalizar WAV. D es «sin ese inserto», no garantía de ausencia de colas internas.
- Dos procesos por caso; ambos deben terminar correctamente, con f32 estéreo a 44,1 kHz, sin activo o plugin necesario ausente, datos finitos, pico ≤1 FS, forma y bytes de `data` iguales. Avisos de detección de Carla, lsmod y prioridad de tiempo real no pertenecen a los plugins ni al PCM del proyecto. Contrastar SHA del WAV y de PCM por separado: PEAK incluye metadatos que pueden variar.

## Resultado

| Caso | Frames por render | Diferencia máxima dentro del par | Estado |
|---|---:|---:|---|
| F, original | 6.562.048 | 0,926925 FS | **BLOCKED** |
| B, bajo con compresor de pista | 3.598.336 | 0 FS | **PASS de render** |
| D, bajo sin compresor de pista | 3.598.336 | 0 FS | **PASS de render** |

Entre B y D cambian 6.781.436 muestras escalares, máximo 0,297652 FS en el contraste con forma idéntica. Es un cambio causal del inserto en esos renders, no solo una normalización ensayada ni una mejora de notas. F tiene arpegiador aleatorio activo en otra pista según el autor y el proyecto; no se atribuye toda la diferencia a ese factor sin aislarlo. No se escoge una de las mezclas ni se interpretan las notas padre como salidas del arpegiador.

## Uso posterior y límites

B/D quedan congelados como pareja candidata para evaluar finales de una fuente nueva bajo procesado dinámico, con referencias acústicas todavía por corroborar. No se ejecutó ningún transcriptor ni se abrió la reserva para elegir parámetros. Los 22 objetos son **comandos**, no 22 finales audibles verificados. Precisión, sensibilidad, F1 e identidades: **SKIPPED**, sin valores imputados. No promover restauraciones ni usar la mezcla original como control reproducible. `confidence:null` / `BLOCKED_FOR_SELECTION`.

[Manifiesto de admisión con SHA-256 de ambos WAV, PCM, notas y receta](NIFTYSARDINE-RENDER-ADMISSION-EVIDENCE-147.json) · SHA-256: b053736ec1edb73f8fb57904210459349861955c88623545cf6395bf75396996.
