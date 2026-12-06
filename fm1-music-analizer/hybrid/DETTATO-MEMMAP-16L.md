# Dettato: buffers mapeados — fase 16L

Fecha UTC: 2026-12-06. Referencia `643065e`; RC2 congelada. Experimento CPU optativo, sin modificar ni activar el motor stock. `confidence:null`, `BLOCKED_FOR_SELECTION`. El resultado MALLOC_ARENA_MAX=1 de 16J permanece rechazado y no se repitió.

## Diseño

En Dettato 2.0.1, el transcriptor conserva tres tensores globales float16 `(T, 88, C)`, con 50 frames/s: hidden para la reparación y hidden/stem para agrupación; el código del paquete estima unos 10 MB por segundo para los tres. Se acumulan ventanas de 8 s cada 2 s, y el agrupador usa la submuestra de ventanas cada 4 s; todos se dividen por la suma de pesos antes de reparar o agrupar. No se trocea el audio ni se modifican operaciones, precisión, pesos o ventanas.

`dettato_mmap_experiment.py` sustituye únicamente, dentro de un proceso experimental, la reserva inicial de cada tap por un archivo privado preasignado y mapeado a un tensor CPU. Reutiliza el método original de acumulación y normalización de Dettato. Rechaza versiones cuyo SHA del transcriptor no sea `7ee9242cfbfec0a016848826239883969091c0f194a17e36c2342a88d6b7cf0a`, GPUs y reservas que fallen. Los archivos se crean en un directorio temporal privado; se limpian al finalizar, ante excepción y ante SIGTERM manejable. SIGKILL o caída de máquina no permiten ejecutar limpieza: comprobar el directorio aislado y la ausencia del proceso antes de retirarlo. El parche global es exclusivo de este proceso experimental, no admite uso concurrente en el mismo intérprete.

## Validación corta

Control sintético local de 3 s, WAV SHA-256 `422ab4b0e470e58eaeafd5b03db50c2abca6da65bf4159a2307f00bc495e3490`, 22.050 Hz mono, Dettato stock con pesos y manifiesto verificados. Tres emisiones y ninguna cuarentena en ambos modos. `events.json`, `events.csv`, `events.mid`, `midi-provenance.json`, `rejected-events.json` y `consensus.json` coinciden byte a byte; los ZIP completos difieren por metadatos de ejecución. La ruta de batería no se ejecuta en este WAV por su frecuencia. No es prueba de exactitud musical ni de paridad en canción larga.

Cuatro controles optativos ejecutados con Dettato/PyTorch locales: acumulación y división idénticas a stock; limpieza normal; limpieza ante excepción o fallo de preasignación; cancelación SIGTERM con buffer real. Cuatro PASS. El primer intento de temporización falló porque `/usr/bin/time` no existe; no se presenta como medición.

## Caesium y recursos

Caesium dura 228,159 s: si los tres taps tienen 368 canales, el espacio lógico estimado es 2.216.620.032 B, sin contar modelos, mapas ni margen. `/tmp` solo dispone de unos 462 MB en este entorno; no se borran trabajos existentes. `/dev/shm` es tmpfs y sus datos consumen memoria y cuentan como shmem/caché; ejecutarlo allí solo puede contrastar paridad y no demuestra ahorro efectivo frente a archivos en almacenamiento físico. El cgroup es compartido y no escribible: no es posible fijar un cgroup independiente ni atribuir su pico exclusivamente al motor. Caesium: pendiente de ejecutar con registro explícito del soporte temporal; Trilithon y Resonance: pendientes hasta una reducción efectiva verificada. No se activa el prototipo ni se publica RC3.

### Punto intermedio: ejecución de Caesium

Ante la falta de espacio en `/tmp`, se inició una sola inferencia experimental con los tres archivos en `/dev/shm/fm1-16l-caesium` (tmpfs), salida y mediciones en `/tmp/fm1-mmap-16l/caesium-mapped*`. Se aplica límite preventivo de 6,5 GiB a `memory.current` del cgroup compartido mediante SIGTERM; no se modifican límites globales. El supervisor `/tmp/fm1-mmap-16l/run_caesium.py` registra RSS/PSS/virtual de árbol, RSS anónimo del proceso, `memory.current`, anónimo, file, shmem y tamaños temporales cada segundo. Si se interrumpe, comprobar procesos, informe JSON, ZIP y directorios antes de repetir: no sobrescribir resultados. El supervisor y `/tmp` son efímeros y pueden desaparecer.

En una muestra intermedia a 65,7 s se registraron RSS del árbol 1.254.486.016 B, memoria anónima del proceso 967.888.896 B, `memory.current` 4.058.992.640 B, `memory.stat:file` 2.785.832.960 B y `shmem` 2.216.824.832 B; archivos lógicos 2.216.620.032 B. El cgroup es compartido y `file` incluye `shmem`: no sumar esas dos cantidades ni atribuir todo el cgroup a Dettato. La diferencia entre RSS y el almacenamiento tmpfs no es ahorro efectivo; no se dispone todavía del resultado final ni de paridad de la canción completa.
