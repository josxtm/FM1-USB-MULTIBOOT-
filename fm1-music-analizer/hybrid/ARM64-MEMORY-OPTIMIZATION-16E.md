# Memoria y paridad — fase 16E

2026-12-05 UTC. Estado: **diagnóstico experimental; ninguna optimización activada ni aceptada para Raspberry Pi**. El usuario no tiene acceso físico a la Pi 4; la ausencia de esa prueba no detiene la investigación en Linux.

## ARM64: qué mide el cgroup

En [CI 47565622115](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47565622115), contenedor ARM64 nativo genérico con límite 2.684.354.560 B y swap 0, `memory.current`/`memory.stat:file` tras instalar BP fueron 682.713.088 / 622.960.640 B; tras instalar Dettato 1.660.678.144 / 1.508.786.176 B. Tras inferencia directa Dettato: 893.669.376 / 761.896.960 B, con pico acumulado igual al límite, 1.309 eventos max y ningún OOM kill. Las muestras son por hitos, no capturan memoria anónima máxima durante cada etapa ni consumo exacto agregado de descendientes. El pico incluye instalación, caché y análisis; no se atribuye íntegramente a Dettato. No se manipuló caché global. Pendiente aislar en cgroups separados carga, inferencia, decodificación y exportación.

## Básico: stock frente a activaciones mapeadas sobre canción completa

Trilithon publicado completo, WAV/PCM y licencias en `FULL-TRACK-BENCHMARK-16E.md`; mismo WAV, modelo ONNX y parámetros. `benchmark_bp_opt_16e.py` ejecutó procesos separados, orden alternado stock/experimental, tres repeticiones por ruta, sin exportación MIDI/CSV. Dettato analizaba simultáneamente el mismo WAV en este x86-64: CPU y caché compartidas; **no es una comparación de rendimiento aislada**.

| Ruta | RSS máximo de proceso KiB (3 ejecuciones) | Mediana | Tiempo s (3 ejecuciones) | Mediana |
|---|---|---:|---|---:|
| Stock | 458404, 473164, 472736 | 472736 | 14,456; 15,335; 15,738 | 15,335 |
| Activaciones `global-memmap` | 450944, 451452, 451580 | 451452 | 14,427; 21,388; 15,196 | 15,196 |

Las seis ejecuciones produjeron **1.583 eventos** y el mismo SHA `2adc5248182c9031a241dc208da44f3e991558c19f6559e3a89a9994b6ee3ffb` sobre altura, inicio, final y raw_score. El RSS mediano observado fue ~4,50 % menor para la ruta experimental, con 36.776.960 B temporales estimados; la variación de tiempos y la carga concurrente impiden declararlo optimización aceptada. Tampoco se verificaron exportaciones desde la ruta experimental, ni paridad en un banco independiente, ni RSS/PSS por etapa en Pi. La alternativa continúa opt-in y no reemplaza el motor stock.

## Arquitecturas con archivos idénticos

[CI 47570603952](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47570603952): cuatro WAV sintéticos generados una vez y transferidos con SHA, usados sin regeneración en x86-64 y ARM64 genérico, Basic Pitch 0.4.0/ONNX Runtime 1.32.0. Silencio y reataques: igualdad exacta de eventos, ambos con cero notas; bajo+bombo y polifonía: mismos eventos y tiempos, diferencias raw_score máximas `5,960464477539063e-08` y `1,8358230590820312e-05`. El PCM suministrado al modelo difirió entre arquitecturas en los tres WAV no silenciosos; la igualdad del WAV no implica igualdad del remuestreo. Entradas 44,1/48 kHz, mono/estéreo, PCM16 y FLOAT. No mide precisión, no es prueba de Dettato ni canción completa, y no certifica Pi física. Las categorías exactas/diferencias se calculan sin modificar parámetros.

## Dettato completo en x86-64

Trilithon completo (242,978 s), `measure_full_run.py`: 1.106,181 s de proceso, pico RSS de hijo 3.896.216 KiB y RSS del árbol máximo muestreado 3.989.958.656 B; PSS 3.987.552.256 B. La ejecución compartió CPU durante parte del ensayo con Basic Pitch y otras tareas. El RSS observado excede el presupuesto orientativo de 2,5 GiB, lo que motiva trabajo sobre memoria, pero no establece consumo exacto en ARM64/Pi. ZIP stock verificado, con 8.536 emisiones JSON/CSV y 1.618 abstenciones MIDI por conflictos; no convertir la reducción de notas MIDI en una optimización. No se ha modificado la precisión ni activado una ruta alternativa. Faltan atribución por etapa durante el proceso, medición cgroup sin caché de instalación, repetición aislada y paridad en audio natural para cualquier optimización.

## Disponibilidad de aislamiento durante el seguimiento local

En el entorno x86-64 de seguimiento, `/sys/fs/cgroup` no es escribible y no existe un gestor systemd activo. Por ello no se pudo crear aquí un cgroup nuevo por fase ni reiniciar `memory.peak` para atribuir instalación, carga, inferencia y exportación. Las mediciones por árbol son muestras de `/proc`, no sustituyen `memory.current`, `memory.stat` ni `memory.events` por etapa. Se conserva el bloqueo de la optimización hasta repetirla con aislamiento y banco independientes; no se ha vaciado la caché global de la máquina.
