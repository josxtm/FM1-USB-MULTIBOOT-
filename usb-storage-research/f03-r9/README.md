# F03-R9 · consolidación USB-STORAGE-CJAV-006

**GO para el ensayo sintético de solo lectura y revisión del expediente. NO-GO para ejecutar el original.** [Ficha de admisión](admission.json) · [R8 y mapa de arranque](../f03-r8/README.md) · [Resultados](logs/results.txt) · [Recibos](logs/receipts.json) · [Trazas](logs) · [SHA-256](SHA256SUMS).

Referencia [SYNC-006 y coordinación #263](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/263), [requisitos de DOTJAV](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/263#issuecomment-7809551454). Arquitectura y estándar de main 33045cdf7ae3b0df4e29299bac93aec4dea35158 y documentación 1769349fe9b1656f9beb7a8b07b4cef4fa58882f. Solo investigación F03. No se toca F04, el contrato central, el hardware ni los originales.

## Resultados del candidato

| Capacidad | Estado y decisión |
|---|---|
| Entrega SPL de aplicación, USR borrado, SFC | PASS / GO para la receta de R8. Se contrastó el paquete exacto sin despachar instrucciones. |
| RDID OLD/NEW | PASS / GO en dos sondas virtuales explícitas y sin fallback. |
| Transición COMPUTER→STICK | PASS / GO por K1 en el invitado sintético desde el ajuste de puerto. |
| Protección de escritura | PASS / GO en SPI0, BOT y raíz aislada de solo lectura. |
| CPU, MMIO, IRQ, EP0, DMA EP2, BOT y WAV | PASS / GO para los cuatro recorridos de una sesión y un medio A cada uno. |
| Supervisor | PASS / GO en el entorno ensayado, un único proceso de carga y CPU0. CPU1 bloqueada. |
| LCD y audio | PASS para los contadores de observación. Cero cuadros y muestras. NO-GO para afirmar renderizado o reproducción. |
| FLUTTER original | BLOCKED / NO-GO. Sin admisión, ejecución ni selección de una variante. |

| Perfil | IRQ USB9 | Pasos CPU0 | CBW/CSW | Paquetes EP2 | WAV comprobados |
|---|---:|---:|---:|---:|---:|
| [OLD IRQ](logs/OLD-irq.trace.gz) | 171 | 18438 | 17/17 | 153 | 2 |
| [OLD sondeo](logs/OLD-poll.trace.gz) | 0 | 17241 | 17/17 | 153 | 2 |
| [NEW IRQ](logs/NEW-irq.trace.gz) | 171 | 18438 | 17/17 | 153 | 2 |
| [NEW sondeo](logs/NEW-poll.trace.gz) | 0 | 17241 | 17/17 | 153 | 2 |

Las 18 regresiones seleccionadas se ejecutaron con el delta aplicado. Cubren Host, Device, MIDI, audio, flash y FWSC. Las pruebas históricas de R6/AUD-006 y los 383 casos de R4 no se suman. No se ha detectado ningún FAIL inesperado en la batería final.

### Qué registra cada intento

[lab.rs](lab.rs) integra la CPU en intérprete y un observador de Bus. P indica número de instrucción y PC antes del paso. Los demás eventos contienen paso, PC, operación, dirección y valor o ventana de bytes. Un paso avanza 2880 ticks sintéticos. IRQ precede a la entrada en ISR. SETUP, CBW y RX_WINDOW están asociados a la solicitud MMIO. [check.py](check.py) reconstruye el registro de desplazamiento de K1, exige orden de transición y enumeración, verifica RXCOUNT, 136 paquetes de datos y 17 CSW de 13 B, tags, residuos y sectores. Compara los WAV completos de RAM con DMA y verifica SHA-256 de WAV y PCM. La marca OBS recoge cuadros, revisión LCD y contadores de audio. No se han inyectado píxeles o muestras en estos recorridos.

[supervise.py](supervise.py) toma el binario, el perfil completo, los invitados embebidos y el medio A por huellas fijadas. Registra el motor, hashes de fuentes, bibliotecas y herramientas, política, acción, perfil, medio y referencia FWSC. El trabajador sintético solo contiene los dos programas de prueba. El modo estático usa otro ejecutable que no crea CPU. La comprobación de la imagen interna y la NOR es byte a byte. El supervisor vuelve a leer el medio externo. [readback.py](readback.py) reconcilia recibos, fuentes y trazas sin lanzar el motor.

Cada intención sintética tiene UUID, caducidad de 60 s al canjearla, digest canónico y protección contra repetición en el proceso supervisor. La intención se crea en exclusiva antes del lanzamiento. La referencia FWSC del recibo no significa que se suministrase al motor. Estos registros no son firmas, permisos centrales ni un registro persistente de autorizaciones. La huella del runtime describe el entorno observado. No se certifica otro anfitrión por coincidencia de hashes.

### Aislamiento y fallos provocados

[sandbox.py](sandbox.py) arranca Bubblewrap sin privilegios, namespaces separados, sin capacidades, entorno limpio, bibliotecas mínimas y raíz RO. El ejecutable comprobado se copia a un directorio privado, se relee y se monta por descriptor RO. Los datos entran por stdin. El trabajador es PID 1 en su espacio aislado. Seccomp deniega fork, vfork, clone, clone3, sockets, montajes y cambios de namespace, entre otros. Límite de un proceso de carga, 64 descriptores, sin core dump. El supervisor y Bubblewrap quedan fuera del presupuesto del proceso de carga. El supervisor es subreaper dedicado, espera al lanzador y comprueba ECHILD tras recoger descendientes. No se comparte con otros trabajos.

| Control | Evidencia esperada y observada |
|---|---|
| Sin giro y giro inverso | COMPUTER sin SETUP ni CBW. |
| USB WRITE(10) | Código 44, cero bloques, sin datos ni CSW posterior. |
| NOR 06, 02, 20, d8 | Cuatro rechazos antes del efecto, cero operaciones y revisión cero. |
| CPU0 y CPU1 | Presupuesto CPU0 de 50000 pasos reducido a 100 en negativo, código 41. Petición de liberación de CPU1 mediante C1_CON detenida antes de su primera instrucción, código 43. |
| Memoria y procesos | RLIMIT_AS 512 MiB, reserva de 600 MiB rechazada. Creación de proceso y socket con EPERM, sin dispositivo, vecino, descriptor extra ni escritura en raíz. |
| Tiempo y salida | 8 s de CPU, 15 s reales y 2 MiB combinados. Controles reducidos a 1 s de CPU, 1 s de pared y 4096 B respectivamente. Paradas sin END y árbol vacío. |

14/14 controles de ejecución. Además, once rechazos de verificación cubren perfiles cruzados, UNKNOWN, binario y medio alterados, paquete ficticio, caducidad, alcance original, repetición, hueco de traza y byte DMA alterado. La barrera de escritura actúa durante el ensayo. La conciliación íntegra de traza y hashes ocurre al finalizar y bloquea la aceptación si hay discrepancia. El límite de memoria es espacio virtual, no una medición ni una cuota agregada de RSS de toda la máquina.

### Reproducción agrupada

Usar un checkout íntegro del candidato. Linux x86_64 con user namespaces habilitados, glibc en /usr/lib/x86_64-linux-gnu, Bubblewrap 0.12.0 con --ro-bind-fd, libseccomp.so.2, Python 3.12.14, Rust 1.100.1 y Cargo 1.100.1 según [el registro](logs/results.txt). El clon debe estar limpio, incluidos ignorados. La obtención de objetos, compilación y pruebas de biblioteca suceden fuera del aislamiento. Los procesos de carga y controles se lanzan dentro. Los hashes de binario se fijan para esta herramienta y plataforma. Si difieren, detener y revisar la compilación.

```bash
set -e
git fetch origin 894667a708445e75de607362f60abe85d48a2036
J=$PWD/usb-storage-research/f03-r9
(cd "$J/../f03-r8" && sha256sum -c SHA256SUMS)
(cd "$J" && sha256sum -c SHA256SUMS)
work=$(mktemp -d)
git clone https://github.com/joakimeriksson/fm1-emu.git "$work/emu"
cd "$work/emu"
git checkout --detach 6aa022580b3f264b58ff60a73896436c0775c5e8
bash "$J/run.sh"
python3 -B "$J/readback.py"
```

[run.sh](run.sh) reconstruye AUD-005 y las capas R3, R4, R5, R6, R8. Los hashes de parches en results.txt aparecen en ese orden. Las trazas positivas se comparan descomprimidas con la publicación. Los UUID y caducidades de nuevos recibos varían. Para repetir exclusivamente el [análisis estático](logs/static.txt) con una entrada privada ya disponible, desde ese mismo clon usar `python3 -B "$J/supervise.py" --static "$FWSC_PRIVADO"`. No se descarga ni publica firmware.

Durante la recuperación faltaba cerrar el supervisor y dos compilaciones previas terminaron tras el build por ausencia de supervise.py. El primer intento de montaje por memfd falló por resolución de ruta y la copia con --ro-bind-data chocó con el límite de fichero. Se pasó a descriptor de fichero privado con comprobación previa. Se acotó el entorno a PWD=/ tras comprobar que Bubblewrap conserva esa variable. Una reproducción limpia posterior pasó todos los controles.

## Condiciones para Dirección/EMU

1. Revisar el SHA de esta entrega con DOTJAV y designar una variante virtual única. Aceptar explícitamente el arranque a nivel aplicación, trim de referencia, MAC FF y estado inicial de USR. La presencia de dos JEDEC no selecciona hardware.
2. Para el original se exige un anfitrión autorizado, una ruta privada y un recibo externo no reutilizable ligado al intento, ejecutor real, firmware, perfil, políticas y medio A. La [puerta privada de #238](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/238#issuecomment-7820480011) es independiente de este banco. La ficha local no la habilita.
3. Definir recorrido virtual hasta USB PORT desde el arranque real, presupuesto por núcleo y actuación ante cualquier fallo. CPU1 queda prohibida en este candidato. El supervisor no ofrece modo de ejecutar originales. No activar STICK + TEST, grabación, guardado, restauración ni cambio automático de variante. Detener ante escritura, acceso desconocido, reset, exceso de presupuesto o divergencia. Requerir evidencia de pantalla y audio solo si la ruta los genera.
