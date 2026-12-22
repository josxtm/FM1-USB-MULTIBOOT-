# EMU-ADA-CX-001 · USB-MIDI reactivo v1

Candidato independiente para auditoría de DIRECCIÓN. [Contrato para DOT](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/264#issuecomment-7965751472) · [diagnóstico](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/264#issuecomment-7965598934) · [perfiles #233](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/233) · [auditoría #273](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/273).

## Reproducir en Linux x86-64

El [parche](candidate.patch) contiene todo el cambio Rust, incluidas las pruebas. [Licencia MIT](LICENSE). Partir de un checkout limpio de [fm1-emu v0.6.0](https://github.com/joakimeriksson/fm1-emu/tree/6aa022580b3f264b58ff60a73896436c0775c5e8). Usar Cargo, pkg-config y bibliotecas de desarrollo ALSA y de ventana indicadas por upstream. D es la ruta absoluta a esta carpeta. No instalar sobre el motor aprobado.

```sh
test "$(git rev-parse HEAD)" = 6aa022580b3f264b58ff60a73896436c0775c5e8
git apply --check "$D/candidate.patch" && git apply "$D/candidate.patch"
cargo build --locked --release -p fm1-live
cargo test --locked --release -p fm1-live -p fm1-soc
```

Para la prueba, usar Python con websocket-client 1.9.0, util-linux e iproute2. Mantener [Adafruit GPL-3.0-only](https://github.com/adafruit/Adafruit_Learning_System_Guides/tree/988cbb98eb45afeaedda7fa6bf9e1b63a2196a4f/FM-1_Flasher) fuera del árbol MIT. ADA apunta al directorio FM-1_Flasher original. V15 apunta al archivo FM-1_015.fwsc de [M-VAVE](https://github.com/m-vave/fm1_open/tree/b108106635303cba1303393f4bb7e387c41e5ded/sdk/firmware). El script verifica su huella, copia con modo 0444 y usa un namespace de red con solo loopback. Limita el motor a 1 GiB de espacio virtual, 128 descriptores y 20 s de CPU. Plazo exterior de 25 s más 2 s para terminación. Usar un entorno limpio sin variables FM1_* ni dispositivos físicos.

```sh
PYTHONPATH="$ADA/FM-1_Flasher_Code/lib" "$D/check.sh" target/release/fm1-live "$V15"
```

## Integración DOT

Dentro de la misma red aislada, arrancar el candidato con `--fwsc COPIA --headless --midi none --usb --remote 18137`. Omitir --flash. Usar [transport.py](transport.py) en el cliente Python. Pasar `finder` como primer argumento de fm1update.Updater. Para una consulta independiente con las dos carpetas en PYTHONPATH:

```python
import fm1proto, fm1update
from transport import Transport

link = fm1update.Link(Transport(), fm1update.Clock())
try:
    print(fm1proto.identity(link.query(fm1proto.CMD_IDENTITY)))
finally:
    link.close()
```

Transport.send acepta un SysEx completo. recv(timeout_ms) filtra otros mensajes, devuelve bytes o None y divide esperas largas. lost consulta estado y queda activo tras desconexión, cambio de generación o incremento de dropped. close cierra el socket. finder devuelve una lista vacía al expirar la espera de enumeración. Los errores RPC y de red se propagan como OSError. Un cierre de socket no reinicia el motor ni vacía la sesión USB. Tras pérdida ambigua, detener el ensayo y reiniciar con copia limpia. Nunca reintentar un envío de resultado incierto.

### JSON-RPC 2.0 por WebSocket

Un consumidor secuencial por proceso, sin multiplexación de instalaciones. URL `ws://127.0.0.1:18137/`. Petición de ejemplo:

```json
{"jsonrpc":"2.0","id":1,"method":"FM1.getUsbMidiState","params":{}}
```

| Método | params | result |
|---|---|---|
| FM1.getUsbMidiState | {} | state, generation, product (texto o null), pendingPackets, queued, dropped |
| FM1.sendUsbMidi | generation, data (array de enteros 0…255) | accepted en bytes encolados. No implica recepción por el firmware |
| FM1.recvUsbMidi | generation, timeoutMs entero 0…5000 | data con un mensaje completo o null al vencer. Cero hace un sondeo |

Estados disabled, detached, enumerating, failed, no_midi y ready. Solo ready admite tráfico y exige ambos endpoints. Leer generation al abrir y conservarla hasta perder la sesión. Cambia en conexión, configuración, fallo, retirada o reinicio. Un salto puede cubrir varias transiciones. Se descartan colas y fragmentos al desconectar. dropped cuenta descartes por saturación o reconstrucción inválida, puede contar varios fragmentos por trama. Abortar ante un incremento.

Cable 0. Un mensaje por petición con estado explícito, sin running status. SysEx F0…F7 con interior de 7 bits, hasta 8192 bytes totales. FIFO IN de 64 mensajes, descarta el nuevo al llenarse. OUT de 4096 paquetes de cuatro bytes, admisión íntegra. El host agrupa hasta 16 paquetes por transferencia y conserva las fronteras mediante CIN. Ocho clientes y ocho trabajos RPC como máximo, 64 KiB por petición. Espera fuera de la CPU emulada con sondeo cada 2 ms como máximo entre consultas. El plazo del mensaje no incluye sobrecarga RPC. Cada trabajo USB tiene un límite adicional de 1 s. Errores -32602 por parámetros, -32001 por estado, generación, saturación o plazo del trabajo, -32000 si se detiene el motor. El socket del adaptador limita cada operación a 2 s más el plazo solicitado.

## Auditoría y límites

En crates/fm1-soc/src/usb.rs, Usb::frame decide presencia con cable, pull-up y CON0. Espera 100 tramas, reinicia el bus y espera otras 20 antes de enumerar. midi_frame usa dev_out y dev_in. El parche reutiliza usb_midi_packets y midi_from_packet, conserva fragmentos entre transferencias y desvía IN al buzón acotado solo en headless remoto. En crates/fm1-live/src/main.rs, UsbPorts::service consumía las respuestas y abría puertos del sistema. El bucle headless ahora deja la lectura a los trabajos de remote.rs. FM1.sendMidi conserva DIN. Se rechaza cualquier bind fuera de loopback. --shot mantiene su ruta original. No se modifica el dispatcher ni se registra un perfil nuevo.

En crates/fm1-soc/src/lib.rs, Soc::chip_reset requiere la instantánea de take_boot. Reconstruye Usb, reconecta el cable, restaura boot.cpu, SFR y configuración SFC, y relee flash. En ausencia de instantánea omite el reset. La ruta restaura el estado que dejó el loader al entregar el control. No ejecuta por sí misma la selección de una nueva imagen por el loader. La reenumeración depende de que el dispositivo vuelva a presentar pull-up, descriptores y endpoints. El fallo de enumeración espera una retirada y nueva conexión. No se sintetizan identidades, respuestas ni resets. El cambio de generación exige volver a verificar la identidad del dispositivo.

La prueba acotada [smoke.py](smoke.py) usa Link de Adafruit sin copiar sus fuentes. Se detiene en la primera solicitud de lectura tras KICK. Las operaciones de flash emulada quedan en memoria y se descartan al salir. No se envían bloques, no hay persistencia, hardware ni validación OTA. La prueba de retirar y reconectar usa el dispositivo de prueba Rust de upstream. Quedan para validación independiente la transición real a loader, instalación completa, perfiles integrados de #233 y plataformas distintas de Linux.

## Acta del 22 de diciembre de 2026 UTC

Base de práctica 1d223e8bb5eb4e98ee8b938ed7a095254d0cc055. Inventario main 4723660deea399a58a010f844fc499abb5aceaad. Estado candidato, pendiente de auditoría. [Compilación](build.log) Linux x86-64. Parche aplicado a un segundo checkout limpio y cinco fuentes cotejadas byte a byte. El [manifiesto](SHA256SUMS) cubre los archivos públicos de esta carpeta. El ZIP privado añade el ejecutable separado y su suma.

- [Prueba del candidato final](smoke.log). Dos identidades FM-1_015 con un timeout de CAPABILITY entre ambas, coherente con fm1update.connect para V15. KICK recibió CMD_READ (0, 0, 512). El contador de flash indica 103 operaciones en memoria, también observadas en --shot. Copia V15 intacta al salir. Los primeros ensayos esperaban una respuesta CAPABILITY y fallaron al no recibirla. El ensayo final registra ese resultado y exige que la sesión siga funcionando.
- [Regresión](legacy.log). Se rechazó el bind abierto antes de escuchar. En modo --shot 1600 con FM1_USB_SEND=1200:f0003245000000407ff7 llegó una respuesta a los 1202 ms. [Desconexión](disconnect.log). Tras terminar el proceso en ready, lost y closed dieron true.
- [Cargo](rust.log). En la primera ejecución pasaron 171 pruebas de fm1-soc y 3 de vectores, incluidas las comprobaciones del buzón y reconexión USB. En el endurecimiento final de RPC se limitó la cola de trabajos y se añadió la caducidad. [Repetición concurrente](concurrent.log) con la batería anterior en curso, 43/44 en fm1-live. La prueba temporal jobs_without_end midió 48 trabajos en 200 ms y exige más de 50. [Repetición final en serie](serial.log) con cargo test --locked --release -p fm1-live -- --test-threads=1, 44/44 sin cambiar el umbral. Las cuatro pruebas remote_e2e retornan sin ejecutar al faltar Felucca, aunque Cargo las marque ok. No se contabilizan como evidencia funcional.
- No se ejecutó el banco de DOT ni se modificaron firmware, binario aprobado, permisos, automatizaciones o destinos CHO. La custodia y la aprobación se informan por separado en el PR. La entrega a DIRECCIÓN solicita revisión y no implica acuse.
