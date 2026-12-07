# Dettato memmap en almacenamiento físico — fase 16N

Fecha UTC: 2026-12-06. Referencia `92845b2`; RC2 congelada. El resultado `tmpfs` de 16L no acredita reducción efectiva y no se reutiliza como prueba de ahorro. No se modifican pesos, ventanas, resolución ni la salida operativa.

## Diseño y controles

El entorno local tiene ~440 MiB libres y `/sys/fs/cgroup` no es escribible: **BLOCKED** para almacenar los 2.216.620.032 B temporales y crear un cgroup aislado. Se prepara el workflow `fm1-dettato-memory-16n.yml` en Linux x86-64 nativo con dos contenedores CPU secuenciales y cgroups v2 nuevos de 6 GiB. La prevalidación exige sistema de archivos ext4/xfs/btrfs, espacio libre, preasignación física y comprobación de `memory.max`/`memory.peak` en un cgroup privado; falla antes de inferir si no se cumplen. El límite de 6 GiB evita que la memoria se trunque artificialmente a 2,5 GiB y permite medir el pico; la puerta de aceptación es **2,5 GiB**, no el límite de ejecución.

Se descarga el Caesium CC0 publicado desde revisión fijada; se comprueba SHA del archivo, geometría y SHA del PCM congelado antes de cualquier motor. Los mismos WAV y manifiesto de pesos con SHA fijado se usan en ambas ejecuciones, sin red durante inferencia. Las salidas individuales, audio y modelos quedan en directorio temporal privado; se publican exclusivamente metadatos y SHA agregados. El validador reimporta MIDI y contrasta ZIP, JSON, CSV y cuarentenas. Se comparan por SHA los seis miembros que conservan notas y exportaciones; una discrepancia o entrada distinta produce FAIL.

Cada proceso registra RSS/PSS/espacio virtual agregado del árbol, anónimo del proceso, `memory.current`, pico `memory.peak`, `anon`, `file`, `shmem`, eventos de cgroup, tamaño temporal y tiempo. `file` incluye `shmem`; no sumar ambos ni confundir RSS con consumo cgroup. Los máximos de componentes no tienen por qué coincidir en el tiempo. Una pareja de ejecuciones es una observación, no prueba estadística; si falta paridad o si el pico total no mejora o supera el objetivo, no se promueve ni se amplía a otras canciones.

## Estado

Workflow físico: **PENDING** al guardar este hito; los valores no se anticipan. Si el runner falla en prevalidación, dependencias, licencia, hashes o inferencia se documentará como BLOCKED/FAIL, no como prueba superada. El código experimental permanece aislado, selección manual, `confidence:null` y `BLOCKED_FOR_SELECTION`; PR #119 permanece en borrador. Sin audio, pesos ni transcripciones individuales en artefactos.

## Primer intento: comprobación de entrada FAIL

[Workflow 47642738920](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47642738920): prevalidaciones de almacenamiento físico, cgroup privado y preasignación PASS. El archivo comprimido coincide con el SHA congelado, pero FFmpeg del contenedor Debian Bookworm produjo PCM `9bad6245e243e209fc1a9bed6e9fa464d617074f3eb5edfac93786849bfc238d` en lugar de `9d510229dcbb016a009ee3402fbdb243b4c0df2765ab10d2e041d01ea4cb81f7`. La guarda detuvo la prueba antes de cargar pesos o inferir: **FAIL de identidad, no resultado musical ni de memoria**. Se cambia la imagen a Debian Trixie, para usar la familia FFmpeg 7 que generó el PCM histórico, conservando el mismo control SHA. La segunda ejecución deberá verificarlo; no se modifica la referencia para favorecer el resultado.

## Ejecución física iniciada

[Workflow 47642931040](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47642931040), commit `7af8ca0`: validación del sistema de archivos, espacio, preasignación de 2.216.620.032 B y cgroup v2 privado PASS; el WAV y sus pesos se prepararon con los hashes exigidos. Las inferencias stock y mapeada están **en curso** al registrar este punto; no hay resultado de memoria ni paridad todavía. Los temporales del runner son efímeros y solo se publicará el informe sanitizado. Para reanudar, consultar ese workflow y su artefacto `FM1-16N-metricas-47642931040`; si falla, inspeccionar la etapa concreta sin interpretar archivos incompletos como éxito.
