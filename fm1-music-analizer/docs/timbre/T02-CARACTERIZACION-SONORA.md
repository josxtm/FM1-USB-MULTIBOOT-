# T02 · Qué mide el PCM y cuándo abstenerse

Fecha UTC: 2026-12-06. Rama `docs/fm1-music-analizer`, base `4d2a9346d1b32d19354c0c4db106e4f74cfe86d7`. Protocolo [T01](T01-INTELIGENCIA-EXTERNA.md), congelado en `7aa8c47a82e54cc2ce467b0911d8591d5dc07653` antes de correr T02. **PASS como diagnóstico reproducible. BLOCKED como clasificador, identificación de preset o recomendador de firmware.** `confidence:null` / `BLOCKED_FOR_SELECTION`. No es el prototipo T04.

## Ejecución y resultados

Se calculó un perfil por segundo directamente sobre el PCM: bandas relativas, centroide, persistencia grave y rango operativo de RMS. Es una vista de toda la ventana, no una caracterización de cada evento. No entraron notas, MIDI, etiquetas, stems ocultos ni etapas de separación. Los WAV aislados son **brazos explícitos de evaluación**, no entradas auxiliares de su mezcla. Ocho WAV históricos verificados antes y después; 56/56 segundos completos descritos. Las ocho colas de menos de un segundo quedan fuera por diseño. No son 56 productores ni 56 observaciones independientes.

| Condición histórica (2 WAV / 14 ventanas cada una) | Energía grave mediana 20–160 Hz | Persistencia grave mediana | Centroide mediano |
|---|---:|---:|---:|
| Bajo procesado aislado | 68,79 % | 95,18 % | 142,46 Hz |
| Bombo aislado en la realización histórica | 98,98 % | 8,43 % | 69,88 Hz |
| Suma con comienzos de archivo alineados | 75,37 % | 53,01 % | 125,99 Hz |
| Suma con bombo desplazado 120 ms | 76,49 % | 48,19 % | 124,66 Hz |

**Conclusión acotada:** «más energía grave» habría favorecido al bombo en este contraste. Medir su persistencia añade una dimensión que separó los **dos brazos aislados** en este banco, pero al combinarse las fuentes cambió la medida del conjunto. No hay un valor que siquiera se pueda atribuir individualmente al bajo de las mezclas. No se propone umbral para etiquetar ni eliminar emisiones.

| Control propio de 1 s | Observación |
|---|---|
| Bajo fijo / bombo descendente corto | Ambos ≈100 % de energía grave; persistencia 82,14 % frente a 7,14 %. |
| Percusión tonal con cola | Persistencia 60,71 %: también puede ser alta sin ser bajo. |
| Bajo + bombo | Misma persistencia que bajo solo (82,14 %): el rasgo tampoco prueba que no haya percusión. |
| Pluck / pad | Centroide 462,00 / 275,64 Hz; la persistencia grave no es medible. No se extrapola que todo pluck sea más brillante que todo pad. |
| AM / suma aditiva | Mismo PCM y mismos rasgos. Una portadora con AM sinusoidal también se representa como tres componentes sumados; no se puede identificar el mecanismo solo desde ese PCM. |
| Mitad de ganancia / silencio | Bandas, centroide y persistencia invariantes para el par probado. El silencio se abstiene. El rango de RMS **no** es invariante con suelo absoluto: cambió 6,02 dB. El primer test que exigía invarianza de ese rango falló; se separó su expectativa y se conservó el cálculo congelado. |

## Taxonomía para futuros experimentos, no etiquetas de salida

| Pregunta | Dato observable que puede orientar una comparación | Qué se deja desconocido |
|---|---|---|
| Bajo, subgrave o bombo | Proporción y persistencia grave; pendiente y concentración espectral; contraste tonal/transitorio a escalas separadas si se valida después. | Rol de bajo, suboscilador y fuente percusiva no salen de un pico de energía. Los roles pueden coexistir. |
| Acid bass | Concentración resonante móvil, variación de brillo y dinámica si la fuente es atribuible; comparar más adelante con bajos resonantes no acid, kick afinado y controles de modulación. | No afirmar TB-303, circuito, cutoff, Accent, Slide, ni autor. El género y el registro no son etiquetas de fuente. |
| Lead, pluck, pad | Dinámica de entrada, caída relativa y brillo a lo largo de una región con soporte. Pluck describe articulación; lead/pad pueden ser roles diferentes con un timbre similar. | Un acorde sostenido no es automáticamente pad; sin contexto no se afirma función de lead. |
| Arpegio | Es organización sucesiva de notas, no firma tímbrica. Solo consumir en el futuro evidencia de DotJav, preservando desconocido si no consta. | No se realiza detección aquí. |
| Percusión y texturas ambientales | Transitoriedad, inarmonicidad o dispersión espectral; continuidad y colas. | Percusión afinada, saturación, mezcla y reverb son confusores. Textura no demuestra un efecto o instrumento concreto. |
| FM y sustractiva | Las bandas laterales y los cambios de envolvente espectral sirven para comparar una **hipótesis** bajo pares controlados; cotejar en el futuro síntesis de referencia a alturas e intensidades retenidas. | FM, AM, aditiva, filtrado y capas pueden compartir espectro. No se infieren topología, preset ni tipo de síntesis sin contraste y evidencia adicional. |
| ADSR, filtro, resonancia, LFO | Envolvente acústica relativa, ancho/desplazamiento de picos y periodicidad de cambios de amplitud o espectro. | Sin excitar/controlar el sistema no se separan envolvente, compresor, filtro, amplitud del oscilador y efectos. Final audible no es Note Off ni release del sinte. |

Para una futura recomendación al FM-1: emitir primero el rasgo, unidad, región, tipo de entrada (mezcla/aislado), dominio y motivo de abstención; mantener separados rol, fuente, hipótesis de síntesis y capacidad del firmware. El siguiente paso, si se autoriza T03, es vincular **rasgo a control documentado por versión** y no a un preset supuesto. Antes de T04, fijar un caso de uso y una reserva por productor/cadena, con controles de bajo resonante, percusión tonal y voces superpuestas; medir cobertura, precisión, errores y abstenciones por separado. Sin extrapolar a Acid, Minimal, High-Tech Minimal, Techno melódico o grabaciones de Boris Brejcha: ninguno de ellos queda certificado por este banco.

## Reproducción, recursos y límites

- [Script standalone con pruebas](t02_observables.py), SHA-256 `30606a1eecd6cc0811538f2da2f5d13e41c77e2a8a50962bce07379711a8db6b`. [Agregado](T02-EVIDENCE.json), SHA-256 `5221232ce3b30346423ca911cef2f09007195b4dbad9804499969d34dd90aae3`. Huellas de los controles y WAV por condición en el JSON. No se incluye audio ni transcripciones individuales.
- `python t02_observables.py --pruebas` · **7 PASS**, incluidas escala, alias, silencio, antífase estéreo, cobertura y no finitos. `python t02_observables.py > controles.json` no requiere archivos externos. Con el manifiesto histórico ya congelado: `python t02_observables.py --historico /ruta/local/mix-manifest.json > T02-EVIDENCE.json`. Dos repeticiones del informe completo en el mismo entorno fueron idénticas byte a byte; no se exige identidad binaria entre plataformas FFT.
- Linux x86-64 CPU, Python 3.12.16, NumPy 2.3.5 y SciPy 1.17.0, ambos BSD-3-Clause; `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1`. No hay pesos, GPU ni llamadas de red en el script. 0,13–0,16 s para unos 69,1 s de entradas (66 s de ventanas completas), sin importación de dependencias en el cronómetro interno; 59.124 KiB RSS máximo del proceso hijo. Windows, MSI físico, VRAM y CUDA: **SKIPPED**, sin acceso ni necesidad para este diagnóstico. Sin CI de producto ejecutado por este ensayo.
- Bajo: [MINOEVE Disco House Bass preview, revisión fijada](https://huggingface.co/datasets/MINOEVE/human-mixing-decisions-disco-house-bass/tree/70307ea2b2d70c086d9c0217ca4d56310625aec4), CC BY-NC 4.0 según el manifiesto histórico. Bombo: demos *kick-only* [LarsNet](https://polimi-ispl.github.io/larsnet/) de [StemGMD](https://zenodo.org/records/7860223), Mezza et al., CC BY 4.0 para el dataset. Son derivados congelados en el corte 62, no se redistribuyen; fin de evaluación no comercial. Controles de síntesis propios, generados en memoria. [Procedencia del banco anterior](../SCIENTIFIC-TRANSFER-CONTRACTS.md).
- Cobertura de descriptores no equivale a cobertura clasificadora. No hay clasificador, TP/FP/FN de instrumento ni precisión de atribución que medir; todos esos campos quedan **no evaluados**. No se usa GM como referencia. Las pruebas negativas se conservan.
- Rollback: no ejecutar el script de diagnóstico. No se modificaron motores, DotJav, CodexJav, PRACTICE, firmware ni maestro privado. T03 y T04 pendientes de auditoría central.
