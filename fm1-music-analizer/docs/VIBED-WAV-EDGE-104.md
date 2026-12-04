# VIBED-WAV-EDGE-104: separar el borde físico, la señal final y el decodificador

**Estado: PASS (diagnóstico y control de admisión); FAIL (relleno de silencio como reparación); BLOCKED (selección automática).** Fase 12 científica, 04/12/2026. No modifica PR #119, maestro privado ni referencias de otras pruebas.

## Hipótesis y protocolo congelado

¿Cambia una detección porque se ha perdido sonido, porque el archivo declara un límite distinto, o porque REPAIR mueve una detección ya existente? Se usó un arreglo humano nuevo, *Armageddon* de Thaledric, **VibedStrings** de cuerda pulsada, no Zyn ni grabación comercial. La fuente es la demo de [LMMS 1.2.2, revisión 94363be](https://github.com/LMMS/lmms/releases/tag/v1.2.2), licencia CC BY-NC-SA según LICENSES.TXT de la distribución; no indica versión. Pista XML 12, patrón con posición 0, primeras 22 notas, a 190 BPM con 48 ticks por negra. Render solo de la pista, sin cadena FX, arpegiador ni generador de acordes; sin cambios de nivel. Las 22 alturas de comando, mapeadas como key+12 **solo para esta pista**, cuadran con el máximo espectral de cada nota dentro de 25 cents; no se infieren instrumentos de GM. Comparación cada vez con el mismo prefijo PCM f32 estéreo a 44,1 kHz. Dos renders del mismo arreglo **no** coinciden bit a bit; se congelaron ambos antes de inferir. No se agrupan como dos productores.

- **X**: recorte en muestra 149.754, aproximadamente 80 ms tras el último Note On, con señal tonal aún presente en el original; final de la nota **censurado**, no se scorea como fallo de duración.
- **Z**: X seguido solo de ceros hasta muestra 180.977, sin traer el tramo musical perdido.
- **N**: Z con un fundido coseno de 12 ms *antes* del recorte, control del transitorio de corte.
- **Q**: original hasta muestra 154.517, ya en silencio tras la nota.
- **R**: Q seguido de 26.460 muestras de silencio **que ya estaban en el render original**. Diez entradas contadas por condición y realización, no como diez composiciones. En las dos realizaciones la última muestra no nula es la 153.087 (índice base cero), límite de soporte de muestra 3,471383 s; comando final 3,473684 s. Entre X y Q/R sí hay sonido original; entre Q y R no.

Se admitieron eventos solo con `0 <= inicio < final <= muestras/fs`, en tiempo del WAV nativo. Los rechazados se conservan para diagnóstico. TP/FP/FN por asignación uno a uno (altura exacta, inicio ≤50 ms, fin de comando ≤máx. de 50 ms o 20 % del gate). Conteos cruzados con mir_eval 0.8.2 en los 50 pares etapa/condición; en X/Z/N se scorean solo las primeras 21 notas y se separa todo evento con ataque dentro de ±50 ms del último comando. También se reporta el conjunto completo de 22 solo en Q/R. Los límites de soporte físico, el fin de comando y el fin estimado no son intercambiables.

## Resultados

| WAV | Motor final | Inicio primeras 21 | Completa primeras 21 | Completa las 22 | Observaciones ataque final | Fuera de soporte, total |
|---|---|---|---|---|---:|---:|
| 1N | Dettato GROUPED | 20/0/1 | 20/0/1 | censurada | 1 | 0 |
| 1N | Basic Pitch | 20/0/1 | 20/0/1 | censurada | 0 | 0 |
| 1N | v2.77 | 4/24/17 | 4/24/17 | censurada | 2 | 0 |
| 1Q | Dettato GROUPED | 20/0/1 | 20/0/1 | 21/0/1 | 1 | 0 |
| 1Q | Basic Pitch | 20/0/1 | 20/0/1 | 21/0/1 | 1 | 0 |
| 1Q | v2.77 | 4/24/17 | 4/24/17 | 4/26/18 | 2 | 0 |
| 1R | Dettato GROUPED | 20/0/1 | 20/0/1 | 21/0/1 | 1 | 0 |
| 1R | Basic Pitch | 20/0/1 | 20/0/1 | 20/1/2 | 1 | 0 |
| 1R | v2.77 | 4/24/17 | 4/24/17 | 4/26/18 | 2 | 0 |
| 1X | Dettato GROUPED | 20/0/1 | 20/0/1 | censurada | 1 | 0 |
| 1X | Basic Pitch | 20/0/1 | 20/0/1 | censurada | 0 | 0 |
| 1X | v2.77 | 4/24/17 | 4/24/17 | censurada | 2 | 2 |
| 1Z | Dettato GROUPED | 20/0/1 | 20/0/1 | censurada | 1 | 0 |
| 1Z | Basic Pitch | 20/0/1 | 20/0/1 | censurada | 0 | 0 |
| 1Z | v2.77 | 4/24/17 | 4/24/17 | censurada | 2 | 0 |
| 2N | Dettato GROUPED | 20/0/1 | 20/0/1 | censurada | 1 | 0 |
| 2N | Basic Pitch | 20/0/1 | 20/0/1 | censurada | 0 | 0 |
| 2N | v2.77 | 4/26/17 | 4/26/17 | censurada | 2 | 0 |
| 2Q | Dettato GROUPED | 20/0/1 | 20/0/1 | 21/0/1 | 1 | 0 |
| 2Q | Basic Pitch | 20/0/1 | 20/0/1 | 21/0/1 | 1 | 0 |
| 2Q | v2.77 | 4/26/17 | 4/26/17 | 4/28/18 | 2 | 0 |
| 2R | Dettato GROUPED | 20/0/1 | 20/0/1 | 21/0/1 | 1 | 0 |
| 2R | Basic Pitch | 20/0/1 | 20/0/1 | 20/1/2 | 1 | 0 |
| 2R | v2.77 | 4/26/17 | 4/26/17 | 4/28/18 | 2 | 0 |
| 2X | Dettato GROUPED | 20/0/1 | 20/0/1 | censurada | 1 | 0 |
| 2X | Basic Pitch | 20/0/1 | 20/0/1 | censurada | 0 | 0 |
| 2X | v2.77 | 4/26/17 | 4/26/17 | censurada | 2 | 2 |
| 2Z | Dettato GROUPED | 20/0/1 | 20/0/1 | censurada | 1 | 0 |
| 2Z | Basic Pitch | 20/0/1 | 20/0/1 | censurada | 0 | 0 |
| 2Z | v2.77 | 4/26/17 | 4/26/17 | censurada | 2 | 0 |

### Dettato: trazabilidad de la última nota

| WAV | RAW (s) | REPAIR (s) | GROUPED (s) | Score interno keep (no probabilidad) | Último evento inválido en GROUPED |
|---|---|---|---|---|---:|
| 1N | 3.303839–3.378757 | 3.298800–3.373800 | 3.298800–3.373800 | 0.988435 | 0 |
| 1Q | 3.306686–3.462327 | 3.306700–3.462300 | 3.306700–3.462300 | 0.990409 | 0 |
| 1R | 3.306686–3.462327 | 3.306700–3.462300 | 3.306700–3.462300 | 0.990409 | 0 |
| 1X | 3.301877–3.390000 | 3.301900–3.385700 | 3.301900–3.385700 | 0.993961 | 0 |
| 1Z | 3.301835–3.387736 | 3.301800–3.383500 | 3.301800–3.383500 | 0.992205 | 0 |
| 2N | 3.303983–3.378860 | 3.299000–3.373900 | 3.299000–3.373900 | 0.988029 | 0 |
| 2Q | 3.306671–3.462370 | 3.306700–3.462400 | 3.306700–3.462400 | 0.969514 | 0 |
| 2R | 3.306671–3.462370 | 3.306700–3.462400 | 3.306700–3.462400 | 0.969520 | 0 |
| 2X | 3.301971–3.390000 | 3.302000–3.385700 | 3.302000–3.385700 | 0.993938 | 0 |
| 2Z | 3.301955–3.387774 | 3.302000–3.383600 | 3.302000–3.383600 | 0.992165 | 0 |

Resultado agrupado: realización 1, Q/R: 21/0/1/21/0/1 (cada triple es TP/FP/FN); conjuntos de identidad previa de ataque y duración Q/R idénticos; borde X/Z 3.301900–3.385700/3.301800–3.383500 s; realización 2, Q/R: 21/0/1/21/0/1 (cada triple es TP/FP/FN); conjuntos de identidad previa de ataque y duración Q/R idénticos; borde X/Z 3.302000–3.385700/3.302000–3.383600 s. Además, 2Q y 2R tienen un FP RAW temprano que `REPAIR` descarta (score interno ≈0,0688 frente a keep 0,40; no es veto de ventana). Cada uno cambia **21 TP / 1 FP / 1 FN → 21 / 0 / 1**, tanto en ataque como en nota completa, con las 21 identidades conservadas y sin pérdida adicional en `GROUPED`. Es un control positivo de reparación legítima en la misma cadena: no sustituir GROUPED por RAW ni saltar la reparación como respuesta a regresiones de otros bancos. En las diez entradas, RAW produjo además un inicio a −10 ms en la primera nota; no es evidencia exportable ni se rescata desplazando el audio. El manifiesto conserva los conteos de las tres etapas; no son votos independientes. Las notas previas sirven de control de regresión por identidad y el diagnóstico de ataque final no sustituye un evento completo.

### Basic Pitch: causa del final desplazado

Q/R tienen las **mismas ventanas de entrada ONNX y tensores de salida bit a bit** antes de recortar por longitud. Las tres matrices visibles coinciden en el prefijo (301 filas Q y 352 R). Decodificar las primeras 301 filas de R reproduce **todos** los eventos de Q exactamente, no solo el último, en ambos renders. En Q el ataque válido (fila 286) termina en 300 por límite de entrada; resulta a 3,472667 s. En R, el avance del decodificador conserva activaciones hasta 314 y reporta 3,635207 s en ambos, **162,54 ms más tarde**, sin audio no nulo nuevo. En el segundo render además la cresta de fila 289 pasa de 11 (rechazada) a 25 frames (aceptada) y enmascara la de fila 286; ataque +34,83 ms. No es Melodia, reverberación ni aumento de señal, y no obliga a suprimir releases generales. En X/Z/N la nota de borde no aparece: añadir ceros o suavizar el corte no recupera señal acústica ausente. El decodificador original se conserva, con umbrales .50/.30, mínimo 11 frames e inventario de salida intacto. [Código original v0.4.0, trayectoria de energía](https://github.com/spotify/basic-pitch/blob/v0.4.0/basic_pitch/note_creation.py#L396-L433).

### Motor original y control transferible al exportador

En X, v2.77 produce dos eventos por realización con final 3,3958125 s, **30,187 µs** mayor que las 149.754/44.100 s del archivo. Coincide con el límite de `ceil(149754*160/441)/16000` de la representación interna de 16 kHz, no con el WAV. La comprobación de solo lectura ejecutó el cuerpo íntegro de `filter_audio_support` y la clase Event de [Codex 247cb06](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/247cb06aaa65b27a505d17a495dfd1670e1df215/fm1-music-analizer/hybrid/pipeline.py). Rechazó los dos en ambos renders y conservó los 28/30 eventos dentro de soporte; un vector sintético con final exactamente en el borde pasó, sin fabricar Note Off. Esto no es una nueva ejecución de extremo a extremo de la PR ni resuelve la cuantización MIDI. El *score* de pitch no justifica tolerar el redondeo fuera de soporte.

## Reproducción y límites

1. Extraer la demo del AppImage Linux de LMMS 1.2.2 (SHA-256 `6cdc45a0699b8cd85295c49bcac03fcce6f3d8ffd7da23d646d0cb4258869b76`). La fuente comprimida tiene cabecera qCompress de 4 bytes seguida de zlib. Conservar el preset Vibed y sus parámetros; retirar otras pistas, FX, arpegiador y generador de acordes. Render dos veces mediante `QT_QPA_PLATFORM=offscreen SDL_AUDIODRIVER=dummy AppRun render dry.mmp -a -s 44100 -x 1 -o dry.wav`. Separar PCM de RIFF. No forzar coincidencia entre renders distintos.
2. Congelar cada captura y sus derivados X/Z/N/Q/R con los cortes en muestras del [manifiesto](VIBED-WAV-EDGE-104.json). Validar `R[:len(Q)] == Q` y `R[len(Q):] == 0` exactamente; misma evidencia inicial en X/Z. Los scripts privados están fijados por SHA-256; el informe no redistribuye PCM, partitura, código privado, pesos ni presets.
3. Ejecutar CPU, Python 3.12 y NumPy 2.2.6. Dettato 2.0.1/Torch 2.7.1, Basic Pitch 0.4.0/ORT 1.20.1 (modelo Apache 2.0), v2.77 privado congelado. Dettato: mono promedio, resample16k stock; BP: mono, 22.050 Hz, ONNX CPU; v2.77: canales sin mezclar, 16 kHz y BPM de referencia. Los pesos públicos de transcripción/evidencia/grupos fijados en `a0d1e354d282c4ed458b83b287065587979b053e`/`5633f28ee330a48bc31bdd3f9f98bb1a71206141`/`5a94cea2329f53228d7bcf1fd6a9f8d9778cc75b` (fichas Apache 2.0). Archivos nominales en caché, inferencia sin conexiones de red mediante auditoría Python, no aislamiento de sistema completo. Dettato: mediana 39.63 s, RSS pico de proceso 1619 MiB; Basic Pitch: mediana 0.08 s, RSS pico de proceso 215 MiB; v2.77: mediana 3.72 s, RSS pico de proceso 360 MiB. RSS acumulado de proceso por lote.
4. Escorar controles y cotejar identidades. Para BP guardar matrices antes de que el decodificador edite sus máscaras; decodificar una copia de R[:301] con parámetros congelados. Para Dettato observar la salida de `edits` sin alterar resultados, registrar estado tras cada etapa, no usar marcas de referencia como entradas de los motores.
5. Contrato de abstención: separar información diagnóstica de admisión. Si hay censura o redondeo fuera de soporte, no reconstruir el final ni asumir Note Off por añadir ceros; sin causalidad adicional, `confidence:null` y `BLOCKED_FOR_SELECTION`. No adoptar un final por mera proximidad al borde. Las dos realizaciones comparten instrumento/partitura; no establecen generalización a mezclas, géneros o hardware.

SHA-256 del manifiesto sanitizado: `4ae58a2a75dd2e6c295ce5b14afaf1224724554cf19ce94d22d1e030f885f8dd`.
