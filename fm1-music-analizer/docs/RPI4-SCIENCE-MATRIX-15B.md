# Fase 15B · Matriz científica y operativa ARM64

> **Archivo histórico desde el 6 de diciembre de 2026 UTC.** Raspberry Pi 4 y ARM64 ya no son objetivos de FM1 MUSIC ANALIZER y el límite experimental de 2,5 GiB queda retirado. Consultar la [directiva MSI Windows/CUDA](PLATAFORMA-MSI-WINDOWS-CUDA.md). Las cifras y pruebas siguientes conservan su alcance original.

**Objetivo en la fase 15B: Raspberry Pi 4 Model B, 4 GB, Cortex-A72 de cuatro núcleos, sistema aarch64.** Interfaz en tablet Android por red local, análisis offline. Especificación del hardware: [Raspberry Pi Ltd](https://www.raspberrypi.com/products/raspberry-pi-4-model-b/specifications/). No extrapolar reloj, temperatura, RAM utilizable o rendimiento a partir de otra revisión. Ninguna prueba física confirmada: el entorno disponible para estos cortes es Linux x86-64. Esta matriz apoya QA y decisiones de ciencia; el backend, instalador y paquete corresponden a Codex.

Separar: **A.** validez científica por banco; **B.** viabilidad observada en esa Raspberry (ningún método aún); **C.** candidato a optimización con pruebas; **D.** laboratorio, no activar. La clasificación técnica es independiente de `confidence:null/BLOCKED_FOR_SELECTION`.

| Método | Ciencia A: qué se demostró | B/C/D: estado de plataforma | Pesos, coste y licencias |
| --- | --- | --- | --- |
| Basic Pitch 0.4.0, ONNX 1.20.1 | Línea de referencia medible; en Tectonic 61,72 % completa. Lote 1 mantiene las notas en el [231](BP-ONNX-MICROBATCH-231.md) pero no las activaciones en Neon. | **C:** primer smoke offline en Pi 4. No cambiar lotes por defecto. El paquete ONNX parcial de x86 no demuestra cierre de TensorFlow, wheelhouse o ARM64. | ONNX 230.444 B; 261 MiB y 0,44 s en Tectonic x86. Plan de preflight [225](ARM64-WHEEL-ABI-PREFLIGHT-225.md). [Código y modelo del repo](https://github.com/spotify/basic-pitch) Apache-2.0. |
| Dettato 2.0.1 | Referencia fuerte en bancos acotados, no precisión global. [230](TECTONIC-COMMON-230.md): 86,23 % completa; el proponente [232](DETTATO-DUAL-BOUNDARY-232.md) solo pasa desarrollo. | **C:** ensayo después de BP, un motor pesado a la vez. Comprobar memoria del proceso, servidor y page cache; no estimar latencia ARM64 con x86. | 112.758.556 B para 4 safetensors (transcriptor, evidencia, agrupador y percusión); 1.612,5 MiB, 2,20 s carga, 72,22 s para 13,714 s x86 en 230. [Código](https://github.com/kobimusic/dettato) Apache-2.0; los cuatro repos de pesos de kobimusic fijados en 230 declaran Apache-2.0, sin inferir derechos de datasets. Torch 2.7.1 CPU, SoXR, SoundFile. |
| Maestro v2.77 | Referencia propia y contraste por identidad. No se toca ni se redistribuye. | **C pendiente:** smoke y dependencias del propietario del maestro; ninguna certificación en Pi 4. | Stock privado, sin nuevo conjunto de pesos transferible. Ruta melódica Tectonic 402,8 MiB /13,73 s en x86. El método no es un sustituto universal ni inventa notas en casos no admitidos. |
| YourMT3+ / MT3 | YourMT3+ no aporta identidades exclusivas en Tectonic, Monodream, Paolo y Momo medidos; no extrapolar a MT3, que no se ejecutó en 230. | **D:** utilizable como comparación local x86, sin validación ARM64. No reservar memoria en perfil operativo. | YourMT3+ tensores verificados 185.054.824 B, 841,4 MiB, carga 7,40 s, inferencia 5,77 s en Tectonic. [MT3-Infer](https://github.com/openmirlab/mt3-infer/tree/2ea7d3ebbce9ea7bb65110a779e59ac357f2d7e4) MIT con avisos; [ficha de pesos](https://huggingface.co/mimbres/YourMT3/tree/e45ebd70398682d54b7bb1901a5216e18f3b1824) Apache-2.0. Torch/Transformers CPU. |
| SCNet base, Demucs, MSST | SCNet [219](SCNET-BASE-LOCAL-BASS-219.md) contamina los 12 huecos de bajo; Demucs global con BP no cubre el objetivo; no hay checkpoint de MSST evaluado para sustituirlos. | **D:** ensayos de separación selectiva, no pipeline productivo ni promesa ARM64. | SCNet 972–988 MiB y 6,41–6,55 s en un control x86 de 12 s. [Código y confirmación de pesos SCNet](https://github.com/starrytong/SCNet/issues/35) MIT según autor. Medidas/licencias no trasladables a Demucs o MSST; mantener checkpoints y licencias por separado. |
| Separación estéreo ciega, NMF | [221–222](STEREO-LAG-INDEPENDENCE-221-222.md): 8 positivos, 4/12 negativos difíciles aceptados; [216](PITCH-PRIOR-RESIDUAL-NMF-216.md) confunde eco, resonancia y AM. | **D/rechazado como testigo:** bajo coste no repara falta de validez. | Sin pesos para estos QA. No desplegar ni ajustar parámetros sobre la misma reserva. |
| FMP2/FVS1 | Paridad numérica consolidada; no certifica fidelidad física ni identificación del preset. | **C** solo para pruebas de portabilidad de transporte/reproducción; reconstrucción de timbre **D** hasta validación acústica. | No requiere un peso neuronal para leer los vectores históricos. No transferir perfiles de grabaciones privadas. |

## QA que puede usar Codex

1. **Preflight CPU:** registrar modelo de placa, `uname -m`, Python, glibc, kernel, RAM usable, swap y temperatura/frecuencia durante la prueba. El 225 es disponibilidad de wheels por etiqueta, no ejecución, y su anotación anterior de Pi 5 se sustituye por la decisión directa de Pi 4. CP312 en un entorno ARM64 separado sigue siendo una hipótesis de empaquetado. No actualizar Python u ORT sin probar paso a paso la paridad. ORT 1.32.0 aarch64 candidato estático no es equivalencia con ORT 1.20.1.
2. **Offline verificable:** instalación de prueba con hashes, manifiesto de pesos/firmas y dependencias, modelo ya local; después desactivar acceso WAN sin romper la interfaz LAN. Registrar intentos de red, `memory.peak` de todo el backend, RSS del worker, estado de swap, bytes temporales y espacio recuperado. Las pruebas 230–231 no escriben temporales desde la inferencia salvo mapas QA y salidas; el producto no debe volcar mapas por defecto. No confundir RSS del proceso con el máximo del servicio.
3. **Aislamiento y presupuesto:** ejecutar BP y Dettato en secuencia, sin duplicar modelo entre API y worker ni recalcular segmentos automáticamente; medir tanto el pico durante carga como durante inferencia y exportación. Comparar mismo PCM, versiones y parámetros. Solo considerar micro-lotes tras demostrar paridad de identidades y declarar cualquier cambio numérico en la fuente de evidencia. No tomar el ahorro medido x86 como ahorro de Pi 4.
4. **Regresión:** contrastar eventos por identidad, finales, orden, hashes JSON/CSV/MIDI y logs de cuarentena con un clip corto, canción completa, silencio y candidatos cerca de umbral. Mantener el perfil experimental desactivado; cada entrada exacta conserva su formato y su criterio de verdad. Ante RAM insuficiente, separar perfil experimental y operativo, no rebajar silenciosamente exigencia musical.
5. **Salida para PRACTICE:** futura exportación local autocontenida con secuencias/tonos/roles verificados, procedencia y abstenciones; no dependencia de conexión a la Raspberry después de exportar. No atribuir presets ni capacidades de firmware sin evidencia, ni tocar PRACTICE.

Rollback: mantener los perfiles stock, no sustituir la ruta de evaluación ni la PR. No hay prueba física, medidas térmicas, cobertura WAN real ni certificación de runtime ARM64 a la fecha.

## Fase 15C · Política de ejecución y microlotes

Objetivo: **Raspberry Pi OS Lite de 64 bits, 4 GB ARM64**, tablet Android en red local, trabajo pesado secuencial. Presupuesto inicial **2,5 GiB de procesamiento**, aparte de medir sistema, servidor y page cache; no es una medición física ni una promesa de cabida. En [241](PHASE15C-CONSENSUS-QA-239-242.md) el lote 1 fue exacto en dos montajes de nueve ventanas; lote 2 modificó activaciones (ataque máximo 1,1920929e-7) sin alterar cruces, propietarios ni eventos. No contradice el caso adverso Neon 233. Conservar lote completo y hash de entrada/modelo para testigos, además de geometría, posición, orden, hilos, runtime y proveedor. Para otro perfil exigir paridad de eventos **y** evaluar por separado activaciones y procedencia antes de usarlo en propuestas. No seleccionar retrospectivamente por F1 ni sumar RAM de ejecuciones x86 como predicción Pi 4. Medir almacenamiento temporal y caducidad de cachés en la primera instalación física sin conectividad externa.

### Fase 15D · mediciones de laboratorio

Tectonic pre-RAW 251: Dettato v2.0.1/Torch 2.7.1+cpu, 2/1 hilos, ~79 s y 1.617 MiB RSS x86-64 para 13,714 s; guarda 250 ~22 ms, descartada musicalmente. Controles 252: Dettato ~99 s / 1.588 MiB con carga; Basic Pitch 0.4.0/ORT 1.20.1 ~0,35 s de inferencia / 254 MiB RSS. Etapa percusión 254 ~1,14–1,47 s por brazo / 402 MiB RSS. Mediciones de laboratorio con pesos locales, no certificación física ni de tiempos en ARM64. Dependencias, pesos y licencias previamente fijados, sin nuevos modelos. Procesamiento Pi 4 de 4 GB sigue previsto offline y secuencial, 2,5 GiB orientativos; microlotes experimentales.


### 257 · Medición x86-64, no certificación ARM64

El [control 257](DUAL-BOUNDARY-ARCHIVED-257.md) falló como selector. Basic Pitch: 0,12–0,32 s tras carga / RSS de proceso 300,2 MiB. Dettato: 30,78 s / 1.459 MiB en Bass House, 51,53 s / 1.539 MiB en Settel E. Cruce <2 ms por realización, sin modelos adicionales. No se recomienda llevar el selector a Pi 4; el paquete experimental de Codex no prueba instalación o rendimiento físico.


### 258 · Testigo de retardo fuera del ajuste

[HELDOUT-DELAY-WITNESS-258](HELDOUT-DELAY-WITNESS-258.md). **No incorporar como corrector.** Un solo operador aprendido fuera del candidato reconoce 3/3 retardos sintéticos, pero es indistinguible de 3/3 reproducciones PCM idénticas. En Settel E ubica 237 ms exactos y solo explica 2,22 % en el candidato falso de 257. Conservar como QA de ambigüedad y no rebajar la exigencia local. Cero altas/bajas; GROUPED y confianza permanecen intactos.
Medición de los 17 brazos x86: 0,70 s y 94,1 MiB RSS, sin modelos adicionales. No es rendimiento físico ARM64.


## Fase 16 · Recuperación neuronal y precisión avanzada

[Índice de fase 16](PHASE16-SCIENCE-TRANSFER-INDEX.md). Mantener `confidence:null` / `BLOCKED_FOR_SELECTION`. [261](LOCALIZED-HARMONIC-FLUX-261.md) es **QA negativo**: la puerta de flujo multirresolución no corrobora los nueve ataques del bajo y acepta modulación y ecos en controles. No integrar ni relajar su puerta. DUAL-BOUNDARY-232 queda congelado con el fallo 257 y Tectonic 259 no sustituye el PCM histórico.

- **260 · A, diagnóstico causal acotado:** [DETTATO-NEURAL-BRANCHES-260](DETTATO-NEURAL-BRANCHES-260.md). Las seis cabezas se mantienen bit a bit con los observadores en 8/8 brazos; sustituir el contexto de la mezcla por el del bajo aislado devuelve 6/7 picos de ataque, cambiar solo el stem directo devuelve 0/7. No implica recuperar notas en inferencia real ni identifica una capa individual. Usar como QA y priorizar localización dentro del camino contextual, no desplegar donantes.
Los observadores 260 son de laboratorio: 30–33 s por brazo (dos pases del lote) y 1.654 MiB RSS x86-64, sin afirmar rendimiento del dispositivo. Puerta 261 rechazada, 2 s / 316 MiB x86 del lote analizado, no trasladar a Pi como optimización.


### 263 · ARM64 genérico verificado en CI, Raspberry Pi 4 pendiente

[Informe de auditoría](CODEX-ARM64-NATIVE-QA-263.md). Ubuntu ARM64 nativo en `87c1f58`: 110 pruebas superadas y una omitida, seis señales sintéticas con ONNX Runtime 1.32.0. Instalación con red y `--no-deps`; falta TensorFlow declarado por Basic Pitch. En el head posterior `79a00cd`, 8/8 unitarias del servidor y una generación/validación del ZIP reproducidas por Dot en x86-64/ORT 1.20.1. No hay conclusión de paridad entre proveedores/versiones ni de instalación offline, Dettato ARM64 o Pi 4 física. El artefacto 15944079837 es diagnóstico, no instalador v0.2.0.


### 262 · Contraste por tramos de Dettato

[CONTEXT-DELTA-262](CONTEXT-DELTA-262.md), **A: diagnóstico causal de laboratorio**. El primer tramo convolucional 0–4 ya cambia el resultado en ambos sentidos. También lo hacen por separado las dos atenciones finales; la GRU final sola no cambia los objetivos. Los trasplantes alteran picos fuera de los objetivos y requieren un donante aislado. No incorporar ni suprimir capas. Próxima prueba: localizar la pérdida dentro de 0–4 o ensayar un testigo conservador a partir solo del PCM original, con fuentes confundibles y reserva nueva.

Ensayo 262: ≈215 s y 2.254 MiB RSS x86-64 con caché de estados de laboratorio; no perfil operativo ni Pi física.


### 263 · Verificación técnica ARM64 de Codex

[Informe 263](CODEX-ARM64-NATIVE-QA-263.md): CI nativa Ubuntu ARM64 en `87c1f58`, 110 pruebas superadas y una omitida, Basic Pitch ONNX de verdad. Aparte, 8/8 pruebas del servidor y una exportación verificada con el head `79a00cd` en x86-64. No es instalador v0.2.0, marcha física en Pi 4 ni equivalencia entre versiones de ORT.

**Después:** [candidata v0.2.0 experimental](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47549846158/artifacts/15944962147) publicada. Dot reconstruyó el ZIP interior exacto desde `6a3d9f9` y verificó 126 entradas del manifiesto. No incluye modelos ni wheelhouse; no instalada en Pi 4. El head `26e7fb7` tiene la CI ligera en verde y absorbe 260–261.


### Fase 16B · Cierre 232 y diagnóstico por operador

[Índice de fase 16B](PHASE16B-SCIENCE-TRANSFER-INDEX.md). DUAL-BOUNDARY-232 queda **rechazado como selector automático** y congelado con el control Settel 257. [264](CONTEXT-OPERATOR-SPLIT-264.md) verifica paridad y distingue convolución temporal y mezcla de alturas en 0–4: trasladar solo la segunda rescata los picos del bajo en laboratorio, sin reproducir la pérdida inversa y con numerosos cambios colaterales; la interacción coherente D→P reproduce el contraste bidireccional. No usar donantes ni desactivar capas. CONTEXTUAL-CANDIDATE-AUDIT queda experimental, sin selección ni cambios sobre el motor. `confidence:null/BLOCKED_FOR_SELECTION`.
264: 279,5 s y 2.982 MiB RSS x86 al conservar donantes y ejecutar controles; supera el objetivo operativo de 2,5 GiB y es solo laboratorio. `2124696`: CI ligera 113 PASS y una omitida. No hay prueba nueva de Dettato ARM64/Pi física ni paquete v0.3.0.


### Auditoría 030 · Dettato nativo y Basic Pitch offline parcial en ARM64 genérico

- [Dettato ARM64 47551477760](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47551477760) en `bb75a75`: dependencias CPU y pesos fijados preparados **con red** en Ubuntu ARM64 nativo. `pip check` limpio tras corregir sympy 1.14.0/decorator 5.3.2. Inferencia y exportación reales: WAV sintético 2 s, una emisión, cero cuarentenas; 40,32 s y 1.506.580 KiB de RSS en el runner. Artefacto 15945123236 solo diagnóstico. No acredita Dettato instalado offline, paridad ni Pi física.
- [Basic Pitch offline 47551529358](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47551529358) en `75bc687`: wheelhouse preparado en línea aparte y luego instalación e inferencia sin red en contenedor Debian Bookworm ARM64. 119 pruebas superadas y una omitida, seis señales sintéticas. La ruta ONNX es **parcial**: `pip check` acusa TensorFlow ausente, no una instalación completa. En cinco WAV PCM16 idénticos coincidieron eventos, orden, tiempos, alturas y cuarentenas frente a x86; tres difieren solo en `raw_score` (máx. 1,19209×10⁻⁷). El vector float de SHA diferente quedó excluido; no inferir paridad numérica, musical o general. Artefacto 15945913028 de diagnóstico, sin wheelhouse distribuido.
- PR #119 en borrador, head verificado `379de04`, [CI ligera 47551770374](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47551770374) en verde. v0.2.0 sigue la candidata técnica publicada conocida. Las pruebas temporales de actualización/rollback declaradas para v0.3.0 no equivalen a publicar paquete ni probar systemd físico. No modificar la rama, maestro ni hardware.


### Auditoría posterior · v0.3.0 experimental publicada

[Informe independiente de v0.3.0](RPI4-V030-INDEPENDENT-QA-16B.md): [artefacto 15945643822](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47551801032/artifacts/15945643822), reconstrucción exacta desde `379de04`, SHA interior `5bd14ef1…497e`, 132 archivos verificados, 119 PASS y 1 omitida sobre la extracción x86-64. No incluye modelos ni wheelhouse y no acredita instalación en Raspberry Pi 4. En CI separado, Dettato ejecutó un sintético en Ubuntu ARM64 y Basic Pitch ONNX parcial pasó sin red en contenedor ARM64.


### Prueba posterior al snapshot v0.3.0 · Backend por loopback ARM64

[CI 47551864794](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47551864794) en `4f783dc`, posterior a `379de04`. El backend HTTP autenticado ejecutó Basic Pitch ONNX real sobre un WAV sintético de 2 s dentro del contenedor ARM64 sin red exterior; una emisión, cero cuarentenas y verificación JSON/CSV/MIDI. `RLIMIT_AS` de 2,5 GiB limita espacio virtual, no demuestra RSS agregado ni cgroup en Pi 4. Sigue la dependencia declarada de TensorFlow ausente; no se probó TLS por LAN ni Android físico. Artefacto diagnóstico `15946590375`. Head posterior `0ab0171` con [CI ligera 47552100150](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47552100150) verde: documentación, no nuevo motor ni paquete v0.3.0 distinto.


### Corte 267 · Ajuste conjunto de octava (solo laboratorio)

[OCTAVE-COMPETING-FIT-267](OCTAVE-COMPETING-FIT-267.md): ajuste NumPy/SciPy x86-64, un hilo BLAS, 0,082 s y 105,2 MiB RSS de proceso para 13,71 s de WAV, incluido remuestreo. Costes de inferencia se midieron aparte. **Rechazado como selector** por eco largo e intermodulación; el coste bajo no compensa el fallo musical. No se midió memoria del servicio ni Pi 4 física.


### Fase 16C · Aprendiz de candidatos y transferencia de contexto

[Índice 16C](PHASE16C-SCIENCE-TRANSFER-INDEX.md) y [contrato 269–270](FM1-CANDIDATE-LEARNER-DATA-CONTRACT.md). 264/266 se conservan como diagnóstico; 265 queda cerrado como selector. El aprendiz PCM (320 bytes de coeficientes+escala en float64) redujo FP en sintéticos, pero perdió positivos y aceptó copias no identificables. En Tectonic auditó 27 candidatos efectivos de Basic Pitch: nueve oportunidades retrospectivas completas, **cero altas con la logística**; la regla simple genera nuevos FP. Rechazado como selector, no reajustar en los mismos datos. La [cohorte funcional provisional de 15](FM1-PRACTICE-COHORT-16C.md) distingue importaciones y capacidades, sin modificar PRACTICE. Codex `85b0745` incorporó documentación hasta 268, CI 119 PASS+1 omitida; RC1 aún sin publicar en la revisión. Pi 4 física pendiente.


### 271–272 · Ensayos de duración y subgrave seco

[Dos relojes 271](DUAL-CLOCK-STOCK-271.md): Stanley BP obtiene 5 notas completas de comando y 0 de soporte; Dettato pierde sus 16 ataques RAW al llegar a GROUPED y emite 20 eventos de percusión sin fuente de percusión. Xcalibur exhibe finales tardíos en ambos relojes. [pYIN 272](PYIN-SUB-VOICE-272.md): 19/20 ataques correctos (1 FP), **16/20 notas completas de soporte**, frente a 0 de ambos motores en el mismo PCM. No conserva todas las identidades de comando o RAW y no separa fuentes en mezcla; solo método de diagnóstico acotado, no activar. Próximo paso: reserva de otra cadena y atribución temporal preparada antes de comparar, sin reajustar este alcance.


### Cierre de esta tanda · Reserva IDMT y RC1 publicada

[273](PYIN-IDMT-TRANSFER-273.md): pYIN fijo aporta 14 identidades completas exclusivas en cuatro líneas de bajo eléctrico, pero pierde 39 de BP y baja F1 de nota completa de 24,80 % a 23,93 %. No extender el resultado seco de 272 ni unir detectores. [Auditoría RC1](RPI4-V040RC1-INDEPENDENT-QA-16C.md): ya publicada; reconstrucción exacta de 350.059 bytes/139 entradas más manifiesto. En local 1/3 suites completas pasa sin cambios; dos repeticiones fallan solo por ESRCH en la prueba de salida del trabajador, reproducible en 4/10 aisladas y acotada al observador de prueba. Variante local del observador 10/10 y suite 122+1 omitida, sin modificar artefacto ni Codex. Dual offline ARM64 genérico con preparación online y ruta Basic Pitch ONNX parcial; Pi física pendiente.

### Fase 16D · Laboratorio y verificación física

[Índice 16D](PHASE16D-SCIENCE-TRANSFER-INDEX.md): CPU x86-64 y ARM64 genérico, prueba física pospuesta. No requiere intervención del usuario. [278](EMITTED-CANDIDATE-CENSUS-278.md), x86 secuencial: hasta 284.336 KiB Basic Pitch y 1.774.420 KiB Dettato; no sumar como pico operativo, ni extrapolar a memoria cgroup de Pi 4. [279](PYIN-EMITTED-PITCH-WITNESS-279.md), x86 473.548 KiB; no se despliega. [TD-3-MO](TD3MO-ANALOG-REFERENCE-FUTURE.md) `DEFERRED_USER_HARDWARE`, no dependencia. RC2 pendiente en el head auditado; sin cambios en PR #119.

### RC2 · Auditoría independiente posterior

[RPI4-V040RC2-INDEPENDENT-QA-16D](RPI4-V040RC2-INDEPENDENT-QA-16D.md) sustituye el estado anterior «pendiente de publicación»: [artefacto 15952660282](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47566135617/artifacts/15952660282) descargado, reconstrucción byte idéntica (snapshot `134bb50`), 127 PASS y 1 omitida, 12/12 repeticiones de terminación y control de proceso vivo, mutación negativa detectada. RC1→RC2 y rollback conservaron los datos de prueba con ZIP reales y servicio simulado. Docker ARM64 genérico alcanzó 2,5 GiB y no hubo OOM, pero no se mide margen físico. Pi 4 y Android físicos, systemd, instalación plenamente offline con ruedas redistribuibles, paridad musical y precisión ≥95 % siguen pendientes. Sin selección automática.
