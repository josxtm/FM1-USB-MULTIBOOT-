# Fase 15 · cortes 213–215 · caso exacto de cuatro ataques, Jersey y YourMT3+

Auditoría 024 · 05/12/2026 · `confidence:null` / `BLOCKED_FOR_SELECTION`. Diagnóstico y transferencia técnica, **no** mejora aprobada ni certificación de canciones reales. El mismo WAV sintético alimenta los cuatro motores; cada uno conserva su preprocesamiento nativo, de modo que no se presume igualdad del tensor entre motores. No se toca el maestro ni la rama/PR de Codex.

## 213 · Primer punto de pérdida de Basic Pitch

[Control original Codex, commit 421f4c2](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/421f4c2071e0488a91f587d25e33e2bc730ccc48/fm1-music-analizer/hybrid/qa_e2e_synthetic.py). Regeneramos el WAV exacto, SHA `62b81901291307d9dcd3dc54a2255d9d82f5ce595eda214555a34436959fde0f`, PCM16 SHA `8c75acb269e9a830110de73083764c126f68da2bdc88902f12904e4e38d2f7e1`. Es un primer ataque y tres reataques (cuatro tramos), no cuatro reataques posteriores al primero. La portadora de 330 Hz, nominal MIDI 64, es audible en los cuatro tramos: en los 10 ms inmediatamente anteriores a cada inicio el PCM es exactamente cero, y en cada tramo el ajuste seno/coseno deja un residual máximo de 3,06×10⁻⁵ FS. Son bordes de señal conocidos del generador, no comandos MIDI observados de una canción.

```python
import numpy as np
import soundfile as sf
t = np.arange(22050*3)/22050
gate = lambda a,b: ((t>=a)&(t<b)).astype(float)
x = .15*np.sin(2*np.pi*330*t)*(gate(.3,.35)+gate(.5,.55)+gate(.7,.75)+gate(.9,1.05))
sf.write("short_reattacks.wav", x, 22050, subtype="PCM_16")
```

Basic Pitch 0.4.0, ONNX Runtime 1.20.1 CPU, librosa 0.10.2.post1, soundfile 0.13.1. Ya a 22.050 Hz: **sin remuestreo**, SHA float32 de entrada igual al del PCM decodificado. Paridad de eventos entre `predict` stock, observador de decodificador y adaptador de Codex; también pasa WAV→ZIP y reimportación, sin cuarentena ni abstención MIDI. SHA de modelo `2c3c1d144bfa61ad236e92e169c13535c880469a12a047d4e73451f2c059a0ec`; plan congelado `cd995e76bb46db42373e1fd4f4bc65089deaf0e8fc7b9b08a1fa3aa641dd6090`. Umbrales stock 0,5 de ataque y 0,3 de fotograma, mínimo de longitud 11 cuadros (requiere longitud >11).

| Inicio nominal | Pico original que pasa puerta de ataque | Máximo de activación tonal ±50 ms | Extensión sin máscara | Resultado |
|---|---:|---:|---:|---|
| 0,30 s | 0,6781 | 0,2495 | 1 cuadro | Descartado por duración |
| 0,50 s | 0,5436 | 0,2339 | 1 cuadro | Descartado por duración |
| 0,70 s | 0,6488 | 0,2200 | 1 cuadro | Descartado por duración |
| 0,90 s | 0,7802 | 0,7103 | 12 cuadros | Emitido |

Los tres ataques existen en los picos crudos y sobreviven a la inferencia de ataques; no tienen dueño de máscara ni sostén tonal suficiente a 0,3. **La primera eliminación formal es la puerta de duración**, precedida por soporte de nota insuficiente. No es fallo de remuestreo, ni falta de pico de ataque, ni consumo por máscara, ni agrupación. Melodia no genera reemplazos para los tres. Reducir solo `min_note_len` no crearía el tramo tonal que falta. No se cambió ningún umbral.

## Comparación sobre el mismo WAV de 3 segundos

Altura exacta, inicio ±50 ms, fin ±máx.(50 ms, 20 % del gate), emparejamiento uno a uno. Contando todas las emisiones (ninguna de percusión en este control). Los desfases se puntúan respecto al borde operativo definido por el generador.

| Motor | Inicio TP/FP/FN · F1 | Completa TP/FP/FN · F1 |
|---|---|---|
| Basic Pitch 0.4.0 | 1/0/3 · 40 % | 1/0/3 · 40 % |
| Dettato 2.0.1 | 4/0/0 · 100 % | 4/0/0 · 100 % |
| v2.77 stock, BPM fijo 128 | 1/0/3 · 40 % | 1/0/3 · 40 % |
| YourMT3+ | 4/0/0 · 100 % | 0/4/4 · 0 % |

Dettato conserva los cuatro de RAW a REPAIR y GROUPED; la salida stock independiente es idéntica con y sin observador. Aproximadamente 33,3 s para ejecución observada y 1.560 MiB de pico; las dos ejecuciones suman 65,2 s. Basic Pitch ~13,8 s y 385 MiB **para todo el diagnóstico**, incluida su triple predicción y exportación: no es una comparación equiparable de latencia. La réplica privada de v2.77 no se modificó, solo exportó CSV local. Son **cuatro referencias sintéticas** sin un negativo simultáneo, no evidencia de que se deba aplicar una unión o reemplazar el motor. Ganancias/pérdidas de un corrector y cobertura de abstención no aplican porque no se aplicó ninguno.

## 214 · Jersey

[Receta y huellas verificadas de seis brazos 179–181](JERSEY-REPRODUCTION-KIT-214.md). Reproducción del PCM, no del procedimiento de aprobación de ediciones.

## 215 · Primer candidato neuronal alternativo, probado localmente

YourMT3+ ofrece un camino diferente para los ataques: [transformador multifuente y decodificación por tokens](https://arxiv.org/abs/2407.04822), con aumento cruzado de pistas y decodificación multicanal. Se usó el checkpoint oficial fijado (HF revisión `e45ebd70398682d54b7bb1901a5216e18f3b1824`; [repositorio oficial de pesos con Apache-2.0](https://huggingface.co/mimbres/YourMT3/tree/e45ebd70398682d54b7bb1901a5216e18f3b1824), código [YourMT3](https://github.com/mimbres/YourMT3) Apache-2.0), versión `ymt3plus` con los mismos tensores previamente saneados, cargados estrictamente sin deserializar objetos de entrenamiento; sin accesos de red durante inferencia Python. Modelo oficial SHA `76673d4289aae1a66984b3fee59157d484cda8fdf9b56279251b137321d448e6`; SHA de tensores en el manifiesto; SHA del adaptador local `9c6e8de43a5dafe0d2b4fd7e7ef53d08df80138f76c2059ffdde5ba30b41f170`. ORT no interviene: Torch 2.7.1 CPU, Transformers 5.13.1, tokenizers 0.22.2, safetensors 0.8.0. PCM a 16 kHz polyphase 320/441; ~7,30 s de carga, ~0,51 s de inferencia, ~808 MiB en x86-64. Instalación desde cero sin red y ARM64 **no probados**.

Puso los cuatro inicios en 0,30/0,50/0,70/0,90 s, pero prolongó las primeras tres notas hasta el ataque siguiente y la última hasta **2,048 s**, cuando el PCM es nulo desde ~1,05 s. Su etiqueta GM 8 no identifica el generador sinusoidal ni un instrumento real. **Candidato solo para investigar testigos de ataque**, no de final ni instrumento; no demuestra una aportación que Dettato no cubra en este control. Su comparación local anterior de ventanas mshoxx dio 72 TP / 1.020 FP / 966 FN en nota completa tonal, con 1.053 emisiones de percusión contadas aparte; no es una reserva nueva ni se compara con el 100 % de este control.

**Siguiente ensayo con alternativa definida, no inventario:** reservar YourMT3+ para ver si sus ataques aportan información sobre reataques en mezcla y sobre controles de eco/modulación donde Dettato no acierta. [MT3 original](https://github.com/magenta/mt3) implementa desplazamientos de 10 ms por vocabulario por defecto ([código](https://raw.githubusercontent.com/magenta/mt3/main/mt3/vocabularies.py)), que no garantizan resolución acústica. [mt3-infer](https://github.com/openmirlab/mt3-infer) no envuelve el original JAX/Flax; no trasladar a los checkpoints PyTorch sus licencias ni asumir paridad. Si se prueba separación, priorizar salida **bass/drums** de un checkpoint concreto [SCNet/Music Source Separation Training](https://github.com/ZFTurbo/Music-Source-Separation-Training/blob/main/docs/pretrained_models.md) solo después de comprobar derechos de los pesos y congelar revisión, artefactos, uso de CPU y reserva. No repetir Demucs + Basic Pitch global ni comparar SDR de otro banco como si fuesen notas recuperadas. Sound2Synth, Syntheon y los demás métodos quedan para el siguiente bloque con un caso de uso y criterio de admisión concretos.

[Manifiesto reproducible de etapas y puntuaciones 213–215](FOUR-GATED-ATTACKS-EVIDENCE-213-215.json), SHA-256 `eb101c247842ddd3106d66123a8712b6bcd6ad18279d4d4008a5b03c36f08ee4`. Solo síntesis propia y métricas, sin pesos, WAV, código del maestro ni datos ajenos.
