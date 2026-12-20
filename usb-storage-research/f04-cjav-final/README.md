# USB-STORAGE-CJAV-F04-FINAL-004

20 de diciembre de 2026 UTC · [Coordinación #263](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/263) · Validación del productor CODEXJAV, pendiente de aceptación por coordinación.

**GO técnico para revisión formal de F04 nativa en el perímetro sintético A.** El cierre experimental se mantiene. La aceptación formal y la puerta de custodia se evalúan por separado. Sin autorización de despliegue, F05, firmware original ni hardware.

[Compilación](evidence/f04-build.log) · [Ejecución](evidence/f04-execution.log) · [Resultados por proceso](evidence/results.json) · [Manifiesto](SHA256SUMS)

## Procedencia y alcance

- Arquitectura y procedimiento de almacenamiento de main en `4723660deea399a58a010f844fc499abb5aceaad`. Esta línea de investigación se identifica por su issue y ramas verificadas. Se respetan el [cierre experimental](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/263#issuecomment-7888741680), la [entrega DOTJOS](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/263#issuecomment-7889437134) y la [aceptación](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/263#issuecomment-7889516213).
- Rama independiente desde `4b0efbf03b5bae05321b1fd55c845122f2e25b77`. Del [borrador](../f04-native-delta/README.md) se conservan el puente de staging, el supervisor y los escenarios 6/7/8. Se reemplaza la conducción externa del bus y la decisión tardía basada únicamente en el modo.
- [Candidato CODEXJOS](../f04-close/README.md) `e80177d429d1603c25ebf9c042db905a30ffc81c` y [R11 consolidada](../f04-final/DICTAMEN.md) `3fd58eef93d11df4a919a6675c4d22d48847c09b`. La preparación comprueba el manifiesto de entrada y utiliza guarded.py, bot_write.py, write_adapter.py y fat_read.c. Se conservan los originales. Las pruebas históricas no forman parte del recuento.
- F03-R9 `fbb45f94d0ae3a9be296960f3bb2ecc844fec517`, [fm1-emu MIT](../f04-close/LICENSE.fm1-emu) `6aa022580b3f264b58ff60a73896436c0775c5e8`, AUD-005 `894667a708445e75de607362f60abe85d48a2036`. Imagen A de 34.603.008 bytes, SHA-256 `830a69797ca8929187e444267821e115ba38144e046a0a70321789c7759ce707`, montada RO y cotejada tras cada intento.

## Ruta de ejecución y garantías

1. [Preparación](setup.sh) y [compilación](build.sh) aplican las dependencias de F03, el parche MSC de CODEXJOS y la [barrera](gate.patch) en un checkout desechable. Cargo 1.100.1 ubica los rlib en directorios distintos de los supuestos por el script anterior. Se compila el puente como ejemplo cdylib de Cargo con el lock original. El [parche del lector C](fat-a.patch) fija el BPB de A, sus dos FAT de 520 sectores, 67.584 sectores totales, raíz en 1072 y atributo 0x21. El lector R11 original esperaba otra geometría.
2. [Invitado pi32v2](writer.py) generado con el ensamblador fijado de F03. CPU0 selecciona el puerto mediante K1, configura el host, enumera por EP0 y escribe CBW y 16 paquetes de 64 B en RAM para DMA EP1. La CPU recoge y valida por EP2 firma USBS, tag 73, residuo y estado cero. [Observador Rust](bridge.rs) registra PC, paso, MMIO y contenido de DMA. El arranque, la entrega de IRQ y la inyección de eventos son funciones del laboratorio. El observador no emite las órdenes de almacenamiento.
3. Solo WRITE10 de 1024 B en LBA 1089 y 1090. TONEA.WAV conserva 44 B de cabecera y 466 B de relleno. Cambian los 514 B PCM con XOR FF y luego XOR 55 respecto de A. La segunda escritura utiliza otro identificador. R11 vuelve a validar los paquetes y conserva los sectores preparados en memoria. **STAGED** indica preparación. **CSW** indica que el invitado recibió el estado BOT. Ninguno genera recibo persistente.
4. El host liga la preparación a la generación USB y al resumen de sesión aleatoria, perfil, SHA de A, secuencia previa, transacción, plan y vista aprobados. Exige entrega de CSW por EP2, conexión vigente y permiso de un uso. La cancelación revoca. El reset del invitado y la desconexión invalidan la generación. La reconexión al mismo medio tampoco restaura el permiso. El [worker](worker.py) valida de nuevo la identidad y el plan en la sesión R11 activa y rechaza publish directo sin permiso. Modelo síncrono de escritor único con bloqueo exclusivo y callbacks de confianza. El punto de decisión es el consumo del permiso. No se modelan eventos concurrentes durante fsync.
5. Rust escribe el slot inactivo en orden inverso de páginas, sincroniza, publica el selector sellado y sincroniza de nuevo. **DURABLE** registra el retorno exitoso con recibo. Si falta ese retorno se exige reapertura y consulta del recibo. La recuperación coteja selector, cuerpo, cadena R11, transacciones y vistas autorizadas. Otro proceso ejecuta READ10 mediante invitado RO. El [verificador externo al worker](verify.py) reconstruye paquetes y hashes por una vía independiente del backend. El lector C compara el WAV con el DMA recuperado.

## Matriz de aceptación del productor

Una ejecución limpia con **41 intentos supervisados**, incluidos los fallos deliberados, **7 pruebas Rust** seleccionadas y **4 regresiones RO**. Las filas comparten evidencias. Los números corresponden a los prefijos en [evidence](evidence). El control de trazas posterior no se suma.

| Caso | Dictamen | Prueba y resultado |
|---|---|---|
| 1. Publicar y leer | PASS | 22–33, OLD/NEW × sondeo/IRQ. Cuatro recibos de ensayos aislados idénticos. [Escritura](evidence/32-NEW-irq-commit.log) y [lectura](evidence/33-NEW-irq-recover.log) en procesos distintos. |
| 2. Cancelar tras CSW | PASS | 10 y 34, sin publicación desde vacío y con generación 1. Se conserva el recibo previo. |
| 3. Desconectar tras CSW | PASS | 08, generación USB 0→1, denegada. |
| 4. Reset tras CSW | PASS | 09, instrucción del invitado, 0→1, denegado. |
| 5. Reconectar | PASS | 11, mismo medio 0→2, sin reactivar la preparación. |
| 6. Autorización obsoleta | PASS | 07, 11–15. Antes de recibir CSW, enlace cambiado, resumen incorrecto, época errónea, plan o vista incorrectos. Reutilización del permiso denegada. |
| 7. Repetir transacción | PASS | 21, 24, 27, 30, 33, 36. R11 rechaza begin de cada TX publicada. Historial y recibos únicos. |
| 8. Escritura RO | PASS | 03, CBW rechazado antes de datos, NOR intacta. |
| 9. CDB y transferencia | PASS | 04–06, longitud incoherente, LBA 1091 y reset tras siete paquetes. Sin staging ni recibo. |
| 10. Interrumpir antes | PASS | 16–19. Salida 70 antes de guardar. Salida 71 tras sincronizar slot inactivo, selector intacto. [Reapertura](evidence/19-OLD-poll-empty.log) descarta la cola sin publicar y recupera exactamente los 4.284 B iniciales. |
| 11. Interrumpir después | PASS | 20–21. Salida 72 tras segunda sincronización, recuperación de generación 1 y mismo recibo que el flujo normal. |
| 12. ENOSPC nativo | PASS | [37](evidence/37-NEW-irq-enospc.log), tmpfs privado de cuatro páginas, generación 1 publicada. Rust recibe errno 28 al extender el slot en offset 4096. SHA del archivo completo idéntico tras el fallo, sin recibo 2. |
| 13. Reintentar | PASS | 37, se retira la página de presión, nueva sesión de la misma TX, generación 2 y dos recibos. Reapertura en el mismo worker del tmpfs. 35–36 verifican los dos recibos idénticos entre procesos en archivo persistente separado. |
| Integridad y regresiones | PASS | 38–39 rechazan selector y slot alterados. F03 RO, 4/4 trazas nuevas coincidentes al descomprimir, 17 CBW y 17 CSW por recorrido. Rust 7/7 incluye USB Device, MIDI, audio, IRQ y host. |
| Límites | PASS | 00–01, 40 y control tras cada proceso. AS 1 GiB con MemoryError, CPU 20 s con estado 137, pared 30 s ensayada con plazo reducido a 1 s, NOFILE 64, CORE 0. Denegados fork, socket, preasignación, entradas escribibles y archivo adicional. Subreaper hasta ECHILD incluso tras SIGKILL. |

Para 03–17 y 34 se contrasta el SHA completo antes y después. En 18 hay modificación temporal del archivo inactivo, sin cambio de selector. La primera iteración dejaba esa cola al reabrir. Se corrigió para la primera publicación y se verificó igualdad binaria en 19. Los registros 01 y 40 son vacíos porque se detuvo el proceso sin salida. Los estados esperados y tiempos están en results.json. Los dos tracebacks Invalid son rechazos esperados. El log de compilación normaliza la ruta y la línea vacía final.

| Generación | SHA-256 de los dos sectores por READ10 | SHA-256 del WAV por FAT |
|---|---|---|
| 1 | `d6532ee8995fc97f68ccd6335a8ef95c666591da36ac3aff13fbc4f82c56d498` | `3da54a0214cc5f5deadc0165428b094f2dec845685b1dd6099cc3bd760b669ab` |
| 2 | `390189ae0054973bdd508ec36cbccf83f075a2f42bba79b64483717e7029d397` | `2fdda3efaf1f1c68878a48dc885accc629e68bba0888bb59cf5e17e88b30fbc2` |

## Reproducción

Linux x86-64, páginas de 4096 B, Python 3, libseccomp, Bubblewrap con namespaces, Git, patch, compilador C y Rust/Cargo compatibles. Ejecutar desde la raíz de la rama en un entorno autorizado y dedicado. Sin permisos adicionales. El preflight es obligatorio. El directorio de trabajo debe ser nuevo.

```bash
set -euo pipefail
D="$PWD/usb-storage-research/f04-cjav-final"
(cd "$D" && sha256sum -c SHA256SUMS)
git fetch --depth=1 origin fbb45f94d0ae3a9be296960f3bb2ecc844fec517 894667a708445e75de607362f60abe85d48a2036
work=$(mktemp -d)
git clone --depth=1 --branch v0.6.0 https://github.com/joakimeriksson/fm1-emu.git "$work/emu"
cd "$work/emu"
bash "$D/reproduce.sh"
python3 -B "$D/check_evidence.py" "$D/evidence"
python3 -B "$D/check_evidence.py" "$PWD/evidence"
```

[Ejecutor](reproduce.sh) · [Supervisor](run.py) · [Comprobación de capturas](check_evidence.py). Las recompilaciones pueden cambiar los hashes de binarios por rutas y toolchain. Comparar recibos, contenido y trazas descomprimidas. Los tiempos dependen del anfitrión.

## Límites y decisiones

Un único archivo privado de hasta 1 MiB lógico, dos slots de 520.192 B útiles, RLIMIT_FSIZE y montaje específico. El caso ENOSPC utiliza un tmpfs efímero independiente de 16 KiB y una página de presión en el mismo archivo. Los registros del supervisor y la compilación quedan fuera del presupuesto del worker. CPU0 tiene un máximo de 50.000 instrucciones por arranque, CPU1 bloqueada. Los límites de la máquina observados se registran en la compilación. Sin certificación de cuota global, RSS agregado, ejecución arbitraria, apagón físico, selector parcialmente escrito, almacenamiento adversario ni uso multiusuario.

El motor y la E/S de persistencia son Rust, con coordinación BOT, aprobación y replay de R11 en Python y lector C adaptado. Alcance limitado a dos transacciones sintéticas fijas, sin escritura FAT general, reasignación, migración de estados ni ejecución de originales. Ningún cambio a main, otros módulos, permisos, automatizaciones o infraestructura. No se atribuye una auditoría independiente ni ejecución de CI.
