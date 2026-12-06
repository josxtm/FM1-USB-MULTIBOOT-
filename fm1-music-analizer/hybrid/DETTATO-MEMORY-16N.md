# Dettato memmap en almacenamiento físico — fase 16N

Fecha UTC: 2026-12-06. Referencia `92845b2`; RC2 congelada. El resultado `tmpfs` de 16L no acredita reducción efectiva y no se reutiliza como prueba de ahorro. No se modifican pesos, ventanas, resolución ni la salida operativa.

## Diseño y controles

El entorno local tiene ~440 MiB libres y `/sys/fs/cgroup` no es escribible: **BLOCKED** para almacenar los 2.216.620.032 B temporales y crear un cgroup aislado. Se prepara el workflow `fm1-dettato-memory-16n.yml` en Linux x86-64 nativo con dos contenedores CPU secuenciales y cgroups v2 nuevos de 6 GiB. La prevalidación exige sistema de archivos ext4/xfs/btrfs, espacio libre, preasignación física y comprobación de `memory.max`/`memory.peak` en un cgroup privado; falla antes de inferir si no se cumplen. El límite de 6 GiB evita que la memoria se trunque artificialmente a 2,5 GiB y permite medir el pico; la puerta de aceptación es **2,5 GiB**, no el límite de ejecución.

Se descarga el Caesium CC0 publicado desde revisión fijada; se comprueba SHA del archivo, geometría y SHA del PCM congelado antes de cualquier motor. Los mismos WAV y manifiesto de pesos con SHA fijado se usan en ambas ejecuciones, sin red durante inferencia. Las salidas individuales, audio y modelos quedan en directorio temporal privado; se publican exclusivamente metadatos y SHA agregados. El validador reimporta MIDI y contrasta ZIP, JSON, CSV y cuarentenas. Se comparan por SHA los seis miembros que conservan notas y exportaciones; una discrepancia o entrada distinta produce FAIL.

Cada proceso registra RSS/PSS/espacio virtual agregado del árbol, anónimo del proceso, `memory.current`, pico `memory.peak`, `anon`, `file`, `shmem`, eventos de cgroup, tamaño temporal y tiempo. `file` incluye `shmem`; no sumar ambos ni confundir RSS con consumo cgroup. Los máximos de componentes no tienen por qué coincidir en el tiempo. Una pareja de ejecuciones es una observación, no prueba estadística; si falta paridad o si el pico total no mejora o supera el objetivo, no se promueve ni se amplía a otras canciones.

## Estado

Workflow físico: **PENDING** al guardar este hito; los valores no se anticipan. Si el runner falla en prevalidación, dependencias, licencia, hashes o inferencia se documentará como BLOCKED/FAIL, no como prueba superada. El código experimental permanece aislado, selección manual, `confidence:null` y `BLOCKED_FOR_SELECTION`; PR #119 permanece en borrador. Sin audio, pesos ni transcripciones individuales en artefactos.
