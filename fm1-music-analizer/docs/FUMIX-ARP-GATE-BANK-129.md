# FUMIX-ARP-GATE-BANK-129 | Arpegiadores SID y OPL2 en modo FM

**PASS para reproducir el PCM nativo de T2 y conservar sus salidas stock durante la observación. BLOCKED como reserva musical**: no hay referencias verificadas de eventos hijos o de finales y el tramo con gate corto SID no cumple repetibilidad. No activar SHORT-PHASE-SLOPE ni aprobar cambios en umbrales, reparador o duración. `confidence:null` / `BLOCKED_FOR_SELECTION`.

## Banco trazable y decisión de entrada

[MPXVM - FUMIX 313 (Original Mix)](https://lmms.io/lsp/24078), autor mpxvm, ficha CC BY sin variante declarada. Audio generado desde el proyecto original de electrónica, no grabación comercial ni FM-1 físico. MMPZ SHA-256 `239cabfa222cd40443bc75c3e9a1e38754cd9e4727e9469a3d9841df34811296`. LMMS 1.2.2, binario verificado `7a4b1f6b892025e82ec47b364330d1c59ea658239cbede02390981651c750e3e`. Elegir índices 1 y 2 (base cero) antes de inferir; aislar cada pista, conservar automatización, sintetizador y arpegiador originales, conectar al master seco y quitar inserts. Renderizar dos veces en procesos nuevos con `QT_QPA_PLATFORM=offscreen SDL_AUDIODRIVER=dummy AppRun render <stem.mmp> -a -s 44100 -x 1 -o <stem.wav>`. Ventana bloqueada antes de inferir: primer bloque activo de 10 ms a ≥0,001 RMS FS, retroceso a rejilla 400 ms, cortar 14 s a 44,1 kHz estéreo float32; posición 0 para ambas pistas. No juzgar onsets por esa rejilla. Guardas: repetir PCM total exacto, ventana completa sin superar 1 FS y muestras finitas; sin corrección de amplitud.

| Entrada | Cadena y parámetros | Comprobación |
|---|---|---|
| T1 | SID, arpegiador 134 ms, gate 49%, nominal ~65,66 ms | 490/617.400 frames de ventana distintos, pico de diferencia en ventana 0,02956 FS; 5.730 distintos globales. **No inferir sobre T1.** |
| T2 | OPL2, selector FM activo (`fm=1`), arpegiador 134 ms, gate 100% | Cero frames distintos en 5.099.520 frames. Pico ventana 0,068848 FS. Entrada mecánica verificable, no proporción de FM en el timbre, ni referencia de ataque o final. |

T2 PCM congelado `1787b1f667caca0319eb9ae2c502af023210c5fa867f689810129f8750bc4982`, WAV `5aa94b015d215afe9e2e6dd2a12420e67e946bc08a3fd48d478da57c1e2be46f`. No usar raíces del piano roll como hijos generados. En [InstrumentFunctions.cpp de LMMS v1.2.2](https://github.com/LMMS/lmms/blob/v1.2.2/src/core/InstrumentFunctions.cpp), el arpegiador construye una nota hija según rango/índice, raíz, dirección y estado del procesador. El gate es `floor(percent * floor(arp_ms/1000*processingSampleRate)/100)` frames; esa duración de despacho no es el final audible ni un MIDI Note Off registrado. Código LMMS GPL-2.0-or-later; no se redistribuye código de terceros.

## Censo ciego en PCM admisible T2

- **Basic Pitch 0.4.0**, ONNX Runtime 1.20.1 CPU, entrada mono 22,05 kHz polifásica SHA-256 `3ab50260b384cee2820c7b9faea38c143c939afa48d4f054d053b8028f5a93fe`; 64 eventos stock idénticos y 37 rechazos primarios de duración. Gate 128 intacto: 32 fuera de dominio, 3 en conflicto con stock, 2 sin fundamental estable, 0 propuestas. 0,371 s, pico 262,7 MiB, con sesión cargada; gate diagnóstico ~1,06 ms.
- **Dettato 2.0.1**, Torch 2.7.1 CPU, observador fijado en [Codex 9de9b21 y sucesores sin cambio de observador](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/63d46b96340cac6da9db14f4bf016b712531224d/fm1-music-analizer/hybrid/dettato_observer.py). 68 RAW, 68 REPAIR y 68 GROUPED, 68 vínculos RAW conservados, 0 descartes, inserciones u out-of-support. Cambios de inicio −5,05 a +14,97 ms y de final −8,40 a +15,00 ms RAW→REPAIR; agrupación cambia solo precisión submicrosegundo en este control. 74,96 s, pico 1.561,2 MiB. GM80 en todas las emisiones de un grupo: etiqueta, no identificación de instrumento.
- Sin TP/FP/FN/F1 musical ni ranking. Maestro propio no ejecutado en este banco de referencias no observadas. No se usa un control conocido por fallar como mecanismo de selección.

## Contraste causal posterior, sin cambiar el banco

Cambiar **solo** gate de T2 de 100 a 49 y a 25. Ambos brazos se ejecutaron dos veces, pero los renders no fueron exactos: 49% difiere en 7.830 frames globales / 2.021 en ventana, hasta 0,062256 FS en ventana; 25% en 9.632 / 925, hasta 0,0625 FS. El evaluador estricto se detuvo; la auditoría de solo diferencias conserva ambos hashes y no calcula un desplazamiento causal de finales. **BLOCKED**; no elegir el render que beneficie a un motor. Alternativa para el siguiente banco: un único evento por ejecución y capturar el despacho del arpegiador, sin alterar el camino del PCM; antes de citar un resultado musical, comprobar la paridad del observer y referencias acústicas aparte.

## Huellas y límites

| Artefacto | SHA-256 |
|---|---|
| Plan de banco | `ccb8ca2fc9a6564cd838e21f1cd95ddf84611b96367554804c550d056c41b8d1` |
| Congelación | `ec4571652440c36838e12098c0f046822b70db351b97b98d75ce4bed0cee55e5` |
| Plan causal de gate | `34890af721e6cb15d83b46d3c0f50454a941b1f7d3c3ab513bcb557dae178455` |
| Auditoría de repetición | `fe4300c6d9aab6e65fbd6ad9850876da99eb3369208f0438d9c93c4f82dafb51` |
| Salida BP / gate diagnóstico | `57ee7b669801ef73a22ef56c6ac9e1c268b8e856f03886f8940c964b044ee354` / `9368aee4b65561c31415eaef94ab7da71fa24592117ae2a02b559cbf2d93d5bc` |
| Traza Dettato | `02855db37f7c426ff79b288a0cb92a0c23d9ef7a7e477595ca5dd521a4daa827` |
| Revisión LMMS del arpegiador | `0835abd002d05a932185065c7a83cbcc193ccf8ec8a6627093508fda05fe5588` |

No se publican renders, MMP, notas, pesos ni resultados por evento. Auditoría de Codex: PR #119 permanece en borrador, head `63d46b96340cac6da9db14f4bf016b712531224d` y CI `47420372258` SUCCESS sin cambios publicados en esta comprobación, no se recontaron pruebas anteriores.
