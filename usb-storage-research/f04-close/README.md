# USB-STORAGE-CJOS-F04-CLOSE-001

20-12-2026 UTC · [Coordinación y auditoría DOTJOS](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/263). Candidato de laboratorio reproducible, pendiente de auditoría. Sin promoción, F05, dispositivo físico ni ejecución de firmware original.

## Alcance y fuentes

- Arquitectura main 4723660deea399a58a010f844fc499abb5aceaad, FM1 UNIVERSE 1.8.0. Rama basada en 825a57275bc63212cc0f7ec5a8a315abbad0078b. [R11](../f04-r11/MANIFEST.md) solo aporta manifiesto y resultado histórico de 17/17. No se repitió ni se suma. ZIP e1a93274c9aae6253a36c67574aacd60a17da81e6b954954a99943218aa98e99 no recuperado en este entorno. [Solicitud a DOTJOS](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/263#issuecomment-7888265268). Biblioteca privada sin acceso directo, búsquedas en almacenes disponibles sin coincidencia exacta. Sin nuevo ZIP de distribución.
- [Coordinador R9](../f04-r9-coord/VALIDATION.md) 9370e1a3ebc0fbbcc1c61ea8a427bea556c0fa38. BOT y adaptador coinciden con dos hashes de R11. [Delta de replay](replay.patch) extrae la validación del snapshot para el backend de archivo único. No se atribuyen aquí las optimizaciones ni la batería FAT32/C de R10–R11.
- F03-R9 fbb45f94d0ae3a9be296960f3bb2ecc844fec517 sobre [fm1-emu](https://github.com/joakimeriksson/fm1-emu/tree/6aa022580b3f264b58ff60a73896436c0775c5e8) con sus cinco parches y el invitado sintético. Se conserva la [licencia MIT](LICENSE.fm1-emu). El parche se aplica exclusivamente en un checkout desechable. AUD-005 A fijado en 894667a708445e75de607362f60abe85d48a2036.
- [Código Rust](bridge.rs) y [delta SoC](native.patch). Solo una máquina nueva sin perfil RO puede optar por attach_f04_lab. El controlador de laboratorio conduce el bus por MMIO, enumera por EP0 y entrega CBW y 16 paquetes de 64 B por DMA EP1. El host valida dirección, LBA, longitud y CDB antes de llamar sincrónicamente a R9. El callback reproduce los paquetes en BOT. Se exige CSW con tag correcto, éxito y residuo cero por EP2. WRITE(10) es una prueba conducida por el host de laboratorio, no instrucciones de un invitado escritor. Los cuatro recorridos RO sí ejecutan el invitado sintético CPU0.
- [Worker](worker.py) transforma únicamente los 514 bytes PCM de TONEA.WAV en LBA 1089 y 1090. CSW solo confirma preparación. La publicación externa valida los hashes del plan y vista, escribe el slot inactivo, fsync, selector sellado y fsync. El siguiente proceso valida la identidad base, selector, SHA y cadena R9 antes de montar la vista y comprobar READ(10) por DMA contra los 1024 bytes esperados. La base queda ligada en solo lectura y se vuelve a verificar después de cada intento.

## Reproducción Linux x86-64

Requiere Bash, git, patch, Python del supervisor y /usr/bin/python3, libseccomp, Bubblewrap con namespaces disponibles, Rust compatible con if-let guards y Cargo con dependencias resueltas. [Versiones y artefactos](evidence/runtime.txt). Se usaron herramientas Debian extraídas fuera del repositorio. Usar directorios nuevos, sin secretos, en un proceso dedicado. Los ejemplos no cambian permisos. Si faltan namespaces o filtros, detener la prueba.

```bash
set -euo pipefail
# Desde la raíz de esta rama
D="$PWD/usb-storage-research/f04-close"
(cd "$D" && sha256sum -c SHA256SUMS)
git fetch origin fbb45f94d0ae3a9be296960f3bb2ecc844fec517 894667a708445e75de607362f60abe85d48a2036 9370e1a3ebc0fbbcc1c61ea8a427bea556c0fa38
work=$(mktemp -d)
git clone https://github.com/joakimeriksson/fm1-emu.git "$work/emu"
cd "$work/emu"
git checkout --detach 6aa022580b3f264b58ff60a73896436c0775c5e8
bash "$D/setup.sh"
bash "$D/build.sh"
python3 -B "$D/run.py"
```

[Preparación](setup.sh) comprueba HEAD y limpieza. [Compilación](build.sh) usa el lock original. [Supervisor](run.py) requiere aserciones habilitadas. Los SHA de los binarios locales incluyen dependencias de compilador y rutas. Se contrasta el comportamiento con trazas exactas de F03, sin reemplazar el pin del binario aprobado ni emitir tickets de admisión del servicio central.

## Resultados y límites

- [Registro de integración](evidence/integration.log). Publicación normal y recuperación tras salida 72 dan el mismo recibo, vista y generación 1. Salida 71 antes del selector conserva la generación previa. Rechazados duplicado, CDB incoherente, escritura RO, selector y cuerpo alterados. Reset y desconexión a siete paquetes no preparan cambios. Los dos tracebacks Invalid son rechazos esperados. ENOSPC real en tmpfs de 8192 B durante escritura del segundo slot, reapertura del primero intacta. No se llenó el disco del anfitrión.
- Límite agregado del worker persistente de 2 MiB de longitud lógica. Único archivo escribible precreado en directorio privado, raíz remontada RO, RLIMIT_FSIZE de 2097152, slots de 1044480 B, bloqueo exclusivo y filtro adicional contra preasignación y atributos extendidos. Se verificaron última posición válida, EFBIG a continuación y rechazo de otro archivo. El ensayo ENOSPC usa su propio tmpfs en vez del archivo persistente. El límite cubre datos del worker, excluye metadatos físicos del FS, compilación, logs del supervisor y archivos externos. No es una cuota de máquina.
- RLIMIT_AS 1 GiB con MemoryError, CPU 20 s con terminación 137 de bwrap, NOFILE 64, CORE 0. Pared 30 s por intento, probada con temporizador reducido a 1 s. Seccomp deniega fork y creación de hilos, supervisor subreaper espera ECHILD incluso tras SIGKILL. No se afirma límite de RSS por cgroup ni aislamiento de código arbitrario. Supervisor y callback FFI de confianza, una sesión a la vez.
- [Regresión Rust](evidence/rust.log) 18/18 seleccionadas. OLD y NEW, IRQ y sondeo, cuatro trazas descomprimidas idénticas a F03-R9, cada una con 17 CBW/CSW, 153 paquetes y dos WAV. CPU1 inactiva. Sin extrapolar a las 158 pruebas filtradas.
- [Negativos previos](evidence/negative.log). Rust 1.85 no admite las guardas del motor, se usó 1.96. El primer control CPU esperaba -9 en vez del 137 transmitido por bwrap. La comprobación inicial de descendientes confundió un proceso muerto adoptado con uno vivo. Ahora recoge hasta ECHILD con plazo. En la preparación inicial, git archive desde un subdirectorio produjo una referencia vacía y un ensayo parcial no exportó D. El script final usa la raíz y se contrastaron fuentes y medio en un segundo checkout. Logs con rutas locales y espacios finales normalizados.
- Sin garantía ante apagado físico, selector parcialmente escrito (rechazo), restauración íntegra de una copia antigua o manipulación con recálculo de hashes. Sin escritura FAT general, reasignación en Rust ni auditoría de la versión privada R11. Formato de slots experimental separado, sin migración. El cierre integral requiere resolver la procedencia pendiente y el dictamen independiente.
