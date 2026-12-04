# FM1 LINK !!
Unreleased — revisión 13: instalador para SD dedicada.

Router MIDI autónomo para Raspberry Pi Zero W original (ARMv6, 512 MB), dos M-VAVE FM-1 y Arturia MiniLab 3. No modifica firmware, bootloader ni hardware. Audio independiente del MIDI.

## Requisitos e inicio rápido (prototipo)
Raspberry Pi OS Lite 32 bits compatible ARMv6; hub USB alimentado sin retroalimentación, adaptador OTG y tres cables de datos. Conectar alimentación de la Pi por PWR IN. Arrancar los FM-1 en firmware musical, no en DOWNLOAD MODE.
Instalar desde una conexión temporal: `sudo apt install alsa-utils python3`.
Desde este directorio:
```sh
python3 router.py list
python3 router.py check routes.example.json
python3 router.py apply routes.json
python3 -m unittest discover -s tests -v
```
Copiar routes.example.json a routes.json y sustituir todos los endpoints por los observados en aconnect. Comprobar manualmente los puertos de entrada/salida y que no exista ningún retorno MIDI. Los identificadores ALSA son temporales; no reutilizar tras desconexión. apply verifica capacidades y añade rutas explícitas; no elimina rutas existentes. No ejecutar como root salvo necesidad justificada. No se instala servicio automático todavía.
## Arquitectura
MiniLab -> ALSA -> FM-1 A/B; opcionalmente reloj A -> B (solo con firmware y filtro comprobados). No habilitar esa ruta sin filtrar si también transporta notas. El supervisor USB configura fanout unidireccional del MiniLab a los dos FM-1; el núcleo lógico de filtrado y reloj está implementado; el adaptador ALSA experimental está disponible; su validación sobre el kernel ALSA y ARMv6 sigue pendiente, así como la interfaz web. Un único reloj maestro; prohibidos bucles. Sin audio USB ni flasheo.
## Guion y aceptación
1. Prototipo de inventario y rutas explícitas, pruebas de fixtures.
2. Identidad por topología USB/serial, hotplug y reconciliación; no asumir que dos FM-1 iguales tienen serial distinto.
3. Filtrado por clase/canal, clock 24 PPQN y transporte; reloj planificado, medición de jitter.
4. Web local autenticada, perfiles, AP Wi-Fi, persistencia y arranque.
5. Mapas por firmware y MiniLab; firmware y versión en cada ensayo.
6. Imagen SD reproducible y prueba física de 8 h; cero pérdidas en corpus definido, latencia P95 <3 ms, jitter P95 <1 ms, CPU <30%, RAM <200 MB (objetivos, no mediciones).
## Referencias de investigación pendientes de auditoría de código/licencias
- https://github.com/wamdam/raspimidihub — referencia web y gestión de dispositivos, no certificada para ARMv6.
- https://github.com/roge-rm/otto — host portátil.
- https://github.com/matemaciek/miropi — referencia Pi Zero.
- https://www.alsa-project.org/alsa-doc/alsa-lib/seq.html — API ALSA.
No se incorpora código de terceros en esta revisión; verificar SHA, licencia y dependencias antes de reutilizar.
## Cambios / historial
2026-12-03: rama inicial; inventario y validación de rutas unidireccionales explícitas. CI #1: PASS, 8/8 pruebas unitarias con fixtures/mocks, validación de JSON y compileall. Checkout b42f134f09d4bc2c26e010544b4f446920c33785; [run 47206987568](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47206987568), job 144613774057; 2026-12-03 21:28 UTC. ARMv6 y hardware físico: SKIPPED (sin acceso). [PR de inventario #120](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/120) fusionada en main, commit 6bb3bbc64a978c88a179eba3f5f0157e1745a383. No hay release, imagen SD ni validación física.
## Incidencias conocidas
- Identidad ALSA cambia al reconectar: supervisor experimental por topología USB disponible; pruebas físicas pendientes.
- Las conexiones externas pueden formar bucles: aplicar solo con topología controlada, revisar aconnect -l; el prototipo comprueba ciclos en el conjunto solicitado, no en conexiones externas.
- Si falla una conexión, pueden quedar las anteriores activas; inspeccionar aconnect -l y desconectar manualmente con aconnect -d origen destino.
- Compatibilidad Clock/CC/USB y temporización de cada firmware: no acreditadas físicamente.
- El supervisor USB directo no filtra eventos; el núcleo lógico cuenta con adaptador experimental ALSA/RtMidi (solo probado con mocks). No se garantiza ejecución en tiempo real.
## Mantenimiento y seguridad
Aplicar [FM1 DOCUMENTATION STANDARD v1.0](../FM1-DOCUMENTATION-STANDARD.md), AGENTS.md y CONTRACT v2. No publicar secretos, imágenes privadas ni pruebas ficticias. Mantener historial, referencias, pruebas PASS/FAIL/SKIPPED y compartir únicamente hallazgos nuevos validados mediante PR documental. Sin AUTO-RESOLVED ni automatización nueva autorizada. Mantener rama de producto fuera de main; registro central por PR documental separada.

## Identificación y reconexión USB — revisión 2
En una instalación dedicada, sin otros programas MIDI activos:
1. Conectar los instrumentos en posiciones fijas del hub alimentado. Identificar uno por uno mediante `python3 usb_router.py scan`; guardar slot, vid, pid y nombre exacto de puerto lógico. Seleccionar el puerto musical del MiniLab, no el DAW.
2. Copiar `bindings.example.json` a `bindings.json` y sustituir TODOS los datos de ejemplo (son ficticios, no VID/PID comprobados). No compartir bindings privados.
3. `python3 usb_router.py plan bindings.json` muestra los roles y conexiones pendientes sin escribir en ALSA.
4. `python3 usb_router.py apply bindings.json` crea solo las conexiones ausentes. `python3 usb_router.py watch bindings.json` repite cada dos segundos; detener con Ctrl+C. Tras detener, las suscripciones del kernel pueden persistir; comprobar `aconnect -l` y desconectar selectivamente con `aconnect -d origen destino`. Nunca utilizar aconnect -x.
La identificación sigue la posición física, VID/PID y puerto lógico, no el instrumento individual si se intercambian dos equipos idénticos. No mover el hub ni sus cables; si cambia la enumeración USB o el firmware, revisar bindings. Rechaza duplicados, coincidencias ambiguas, conexiones ajenas en los slots gestionados y direcciones inválidas. Relee la topología y devnum antes de escribir; no elimina totalmente la carrera entre consulta y conexión. No modifica ni retira rutas de terceros; si aparece una ruta inesperada se detiene la creación, no se garantiza que desaparezca una conexión existente. Sin persistencia automática de notas ni recuperación de notas sostenidas: pulsar Stop/Panic del firmware si corresponde. No usar simultáneamente router.py apply y watch. Aún no se instala como servicio.
Fuentes: https://manpages.debian.org/testing/alsa-utils/aconnect.1.en.html (fanout ALSA); https://github.com/torvalds/linux/blob/master/Documentation/ABI/testing/sysfs-bus-usb (identificación sysfs). Las pruebas usan salidas simuladas y un árbol sysfs temporal; falta verificar el formato de aconnect, tiempos y enumeración en ARMv6.
### Evidencia de revisión 2
- PR #120: fusionada, solo inventario.
- 13 pruebas nuevas de identificación, parser, reconexión, idempotencia, conflicto y carrera; CI #5 PASS, 21/21 totales (13 nuevas + 8 previas), run 47222851385, job 144669362932, checkout 05bed0cd13468f9ca3333266e55ff023582b5276, 2026-12-03 22:58 UTC. [Logs](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47222851385). ARMv6 y pruebas físicas SKIPPED: sin acceso. No hay medición física.
- Siguiente: validar parser ALSA real y desarrollar filtro por canal/clase y motor de reloj; mantener un único maestro.

## Revisión 3 — motor musical y reloj (núcleo sin I/O)
- `midi_engine.py`: mensajes MIDI completos, canales 1–16, remapeo, Note On/Off (incluye velocidad cero), pitch bend, lista positiva de CC por ruta, bloqueo de SysEx/SPP y mensajes no habilitados; rutas musicales unidireccionales MiniLab -> FM-1. Evita solapamiento de canales de salida y duplicación. Panic explícito (sustain off + All Notes Off); eficacia depende del firmware.
- `profile.example.json`: ejemplo de perfil validado por `load_profile`, 125 BPM, canal 1 hacia A, canal 2 hacia B, CC bloqueados por defecto. Los canales y los CC son configurables; no representan mapas confirmados del firmware.
- Reloj: una fuente (internal, minilab, fm1_a, fm1_b), mensajes F8/FA/FB/FC, sin retorno al emisor. El reloj interno usa plazos absolutos racionales a 24 PPQN y 40–240 BPM; tras un retraso omite los pulsos vencidos y contabiliza pérdidas, en vez de enviarlos en ráfaga. No es un PLL, no repone fase de un esclavo ni garantiza continuidad tras un retraso. La prueba de una hora virtual a 137 BPM comprueba redondeo, no jitter, latencia ni carga CPU.
- **No desplegar como reloj real todavía:** este núcleo recibe mensajes completos y devuelve eventos destinados a roles; falta adaptador ALSA con suscripciones exclusivas, decodificación, temporización monotónica real, selección segura de destino, hotplug y transición de maestro. El supervisor USB directo sigue siendo un modo independiente y debe detenerse antes de activar el futuro modo filtrado; nunca crear ambos caminos en paralelo. No hay GUI ni imagen SD.
- Pruebas: `python3 -m unittest discover -s tests -v` desde fm1-link. CI #10 PASS 44 pruebas; CI #12 PASS 48/48 (27 nuevas respecto de revisión 2), run [47223415520](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47223415520), job 144671309818, checkout 09db4a3f788d0b13c0fcb56f565a00bf0592d4a8, 2026-12-03 23:01 UTC. Comprobados logs de tests y éxito de validación JSON inicial y compileall. ARMv6, ALSA físico, jitter, latencia y MiniLab/FM-1: SKIPPED por falta de hardware.
- Siguiente: adaptador ALSA y supervisor exclusivo, validación de integración por transporte virtual, build ARMv6, prueba de pérdida de reloj y hotplug. Después interfaz web.

## Revisión 4 — integración de sesión y adaptador ALSA
`alsa_bridge.py` conecta el núcleo mediante puertos virtuales RtMidi y suscripciones ALSA. El programa exige los tres dispositivos, comprueba los puertos físicos y rechaza rutas previas en los slots gestionados. Verifica cada suscripción y revalida identidad y rutas aproximadamente cada 500 ms. Al detectar pérdida de reloj externo durante reproducción (>1 s sin Clock/Start/Continue) o cambio de topología, finaliza. No reanuda automáticamente: exige revisión y nuevo arranque. Stop, sustain off y All Notes Off son best effort; si la identidad o rutas no son verificables, se bloquea el envío para no alcanzar otro instrumento. Puede ser necesario detener manualmente los FM-1.
### Ensayo local, no instalación de producción
- Raspberry Pi OS Lite 32 bits oficial compatible Zero W, comprobar primero `uname -m`, `apt-cache policy python3-rtmidi` y la disponibilidad ARMv6 del paquete en sus repositorios (no instalar binarios Debian armhf genéricos sin comprobar ISA).
- Instalar `alsa-utils python3-rtmidi` solo desde repositorios compatibles. Comprobar `python3 -c 'import rtmidi; print(rtmidi.get_compiled_api())'` y que ALSA esté incluido.
- Detener cualquier supervisor directo y retirar exclusivamente sus rutas verificadas mediante aconnect -d. No ejecutar dos caminos simultáneos. Configurar bindings y perfil con datos reales.
- `python3 alsa_bridge.py bindings.json profile.json` solo comprueba; no transmite. Con volumen bajo y los instrumentos preparados, `python3 alsa_bridge.py bindings.json profile.json --run --control-dir "$XDG_RUNTIME_DIR/fm1-link"` inicia sesión detenida con maestro interno. La opción --autostart habilita explícitamente el comportamiento inmediato anterior. Ctrl+C solicita parada. No es un modo de escucha pasiva.
- Plantilla `systemd/fm1-link.service`: para instalación manual bajo ~/fm1-link y ~/.config/systemd/user/, sin enable, sin reinicio automático. No ejecutar como root. Todavía no se ha probado systemd en la Pi.
### Límites
El control de rutas es cooperativo, no exclusividad impuesta por el kernel; existe una ventana entre comprobaciones y escrituras. En revisión 4 la consulta síncrona a aconnect podía bloquear la planificación de Clock (separada en revisión 5); el poll de 1 ms y la cola RtMidi no garantizan jitter o ausencia de pérdida. No se contabiliza aún el overflow de entrada RtMidi. Debe separarse la supervisión del bucle temporal y medir después. No hay recuperación de notas sostenidas garantizada, ni cambio dinámico de maestro, ni reconexión del modo filtrado.
Referencias: https://spotlightkid.github.io/python-rtmidi/rtmidi.html y https://packages.debian.org/trixie/python3-rtmidi (disponibilidad Debian no implica ARMv6).
### Evidencia
CI #16 PASS 58/58 pruebas (10 nuevas); [run 47224026002](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47224026002), job 144673428422, checkout 5d1c23cea5374ffa4980822c9c7b90a27d290a82, 2026-12-03 23:05 UTC. Integración con adaptador simulado, sesión, watchdog y guardas. Sintaxis de todos los módulos validada. ARMv6, kernel ALSA, servicio systemd, USB real, jitter y latencia: SKIPPED. Plantilla systemd posterior al checkout verificado. Siguiente: ensayo ALSA real con puertos virtuales, supervisión asíncrona y controles de sesión antes de AP/GUI.

## Revisión 5 — supervisión y control local
- `control.py`: vigilancia en hilo separado, consulta cada 250 ms tras completar la anterior, latido máximo de 1 s, fallo enclavado hasta reiniciar sesión. El bucle MIDI no ejecuta aconnect durante reproducción; la verificación final al cerrar sigue siendo síncrona. No se garantiza jitter, ni exclusividad kernel, ni ausencia de carrera entre comprobaciones.
- Socket Unix datagrama, directorio privado del usuario, permisos sin acceso de grupo/otros, rechaza symlinks y segundo listener en el mismo directorio. No se expone red ni HTTP. Requests JSON de máximo 1024 bytes, cuatro por iteración, acciones permitidas explícitamente; fallos de transporte no se ocultan como éxito. El socket no es un mecanismo de aislamiento frente a procesos del mismo UID.
- Arranque detenido para maestro interno salvo --autostart. El modo externo sigue los mensajes de su maestro. Comandos locales:
```sh
python3 control.py "$XDG_RUNTIME_DIR/fm1-link" status
python3 control.py "$XDG_RUNTIME_DIR/fm1-link" bpm 125
python3 control.py "$XDG_RUNTIME_DIR/fm1-link" start
python3 control.py "$XDG_RUNTIME_DIR/fm1-link" stop
python3 control.py "$XDG_RUNTIME_DIR/fm1-link" continue
python3 control.py "$XDG_RUNTIME_DIR/fm1-link" panic
```
Start/Continue requieren estar detenido; Stop detiene el reloj interno y solicita Panic; con maestro externo se rechazan comandos de transporte/BPM y el estado BPM se muestra nulo. Panic no detiene la reproducción. Continue emite FB sin SPP y depende de la posición retenida por los esclavos; no garantiza recuperación de fase. El contador de pulsos omitidos se reinicia al arrancar/continuar. Un timeout de cliente no demuestra que la acción no se ejecutó: consultar status antes de repetir. No se modifica el perfil persistente al cambiar BPM.
- Plantilla systemd usa RuntimeDirectory=fm1-link, modo 0700, socket privado y arranque detenido. No habilitar al boot todavía. Ante fallo o desconexión de la sesión filtrada se requiere rearme manual; pendiente reconciliación segura de notas. No borrar sockets de procesos activos. Si queda socket tras caída, verificar que no exista proceso antes de retirarlo.
- Pruebas CI #22 PASS 71/71 (13 nuevas), [run 47224619236](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47224619236), job 144675529923, checkout 142a8ab5641a0338b37496edd8a21102e1797611, 2026-12-03 23:09 UTC. Prueba real de socket Unix local en runner, resto fixtures/mocks. Cambios posteriores de unidad systemd y compileall pendientes de verificación del checkout correspondiente. Hardware ARMv6, ALSA real, systemd y latencia/jitter: SKIPPED.
- Siguiente: validar ALSA real (o registrar impedimento), implementar backend HTTP local con autenticación y UI separada, gestionar reconexión del modo filtrado sin rearranque musical automático.

## Revisión 6 — GUI web aprobada
Preferencias del propietario: diseño combinado (consola, nodos y matriz), negro/mint, responsive móvil/tablet, nodos movibles con posiciones guardadas, cables de colores, monitor MIDI, perfiles musicales, tema claro/oscuro y pantalla completa. No se incluye teclado ni secuenciador virtual en este alcance. Archivos: web/index.html, web/style.css, web/app.js y web_gateway.py.

### Inicio experimental
Con el bridge de revisión 5 activo bajo el mismo usuario y directorio de control, crear la clave fuera del repositorio:
```sh
umask 077
python3 -c 'import secrets; print(secrets.token_urlsafe(32))' > "$HOME/.fm1-link-token"
python3 web_gateway.py "$XDG_RUNTIME_DIR/fm1-link" "$HOME/.fm1-link-token"
```
Abrir http://127.0.0.1:8080 en el equipo local o mediante túnel SSH a loopback. Introducir la clave en Ajustes; no almacenarla en el repositorio ni en el navegador. El gateway se enlaza por defecto a loopback. Para pruebas en una red privada aislada y de confianza se admite --bind con una dirección IPv4 RFC1918 concreta y --allow-private-http explícito; no usar 0.0.0.0, ni exponer a Internet. HTTP no cifra la clave; configuración AP y transporte protegido quedan pendientes. No habilitar servicios al arrancar hasta validar operación. El navegador no se conecta directamente a USB.

### Funciones y límites
- Consola: consulta del estado confirmado, Start/Stop/Continue/Panic/BPM con maestro interno; con maestro externo controles de transporte y tempo desactivados. Panic no detiene la reproducción. Desconectar el navegador no detiene el motor. Un fallo de comunicación invalida el estado mostrado; antes de repetir comandos consultar status.
- Conexiones: posiciones arrastrables (también flechas de teclado), colores guardados localmente por navegador; líneas representan rutas musicales de sesión, no certificación física ni actividad eléctrica del cable. No permite crear rutas nuevas todavía.
- Matriz: lectura de rutas, canales y filtros activos. Edición y aplicación de perfiles completos requieren rearme seguro futuro.
- Perfiles: cuatro presets de BPM orientativos, no configuraciones de timbre ni asignaciones verificadas de firmware; exportación de perfil activo JSON para maestro interno.
- Monitor: contadores de mensajes recibidos y enviados por Session (no acuse de recepción física ni contador completo de mensajes durante cierre), pulsos omitidos y 16 eventos recientes no Clock, sin payload SysEx. Consulta aproximadamente cada segundo.
- Ajustes: token solo en memoria de pestaña; tema, posiciones y colores guardados localmente; pantalla completa cuando la API del navegador lo permite. Wi-Fi autónomo, cambio de maestro y configuración avanzada aún pendientes.
- Seguridad: HTTP con token aleatorio de archivo privado, comprobación Host/Origin, lista cerrada de acciones, cuerpo máximo de 1024 bytes, recursos estáticos permitidos explícitamente, CSP y sin CORS. No equivale a TLS ni aislamiento de otros procesos del mismo UID. No se ha realizado auditoría de seguridad externa.

### Evidencia y seguimiento
CI #33 PASS 86/86 (15 nuevas respecto a 71), [run 47228014948](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47228014948), job 144687343573, checkout 688f8f6316cc812a6a7449013a67c2cdf87d3ec3, 2026-12-03 23:30 UTC. HTTP real loopback contra backend simulado; autenticación, Host/Origin, errores, recursos, límites y telemetría verificados; sintaxis JS y Python PASS. Renderizado y eventos de navegador, Android/iPad, ARMv6, ALSA real y Wi-Fi: SKIPPED (sin ensayo en este ciclo). No hay release ni imagen SD. Siguiente: pruebas de navegador y ajuste táctil, reconexión filtrada, editor de perfiles con rearme controlado y preparación de AP.

## Revisión 7 — editor de conexiones y biblioteca de perfiles
- Matriz activa de solo lectura y editor independiente: maestro, BPM, hasta 32 rutas MiniLab -> FM-1, canales 1–16, tipos MIDI, CC permitidos. Validación de Note On/Off conjuntamente, colisiones de canales, CC 0–119, tipos duplicados y límite de 16 KiB. No cambia la sesión al editar.
- Biblioteca de hasta 40 perfiles con nombre en almacenamiento local del navegador (no sincronizado entre dispositivos); importación/exportación JSON, copia de configuración activa cuando BPM conocido, confirmación de sustitución/borrado. Los presets anteriores solo cambian BPM; no equivalen a mapas de firmware.
- Borrador persistente opcional en Zero W: crear directorio privado y ejecutar gateway con `--draft-dir "$HOME/.fm1-link-drafts"`. El endpoint autenticado GET/POST /api/draft solo consulta/escribe profile.pending.json con validación y sustitución atómica; no invoca el puente MIDI ni toca profile.json.
```sh
mkdir -m 700 "$HOME/.fm1-link-drafts"
python3 web_gateway.py "$XDG_RUNTIME_DIR/fm1-link" "$HOME/.fm1-link-token" --draft-dir "$HOME/.fm1-link-drafts"
```
Si el directorio existe, comprobar propietario y permisos 0700. Para ensayar un borrador: detener reproducción desde el maestro y soltar teclas/pedal, detener el bridge previo (systemctl --user stop fm1-link si se usa esa unidad), comprobar que no haya rutas directas ni sesión activa; realizar preflight `python3 alsa_bridge.py bindings.json "$HOME/.fm1-link-drafts/profile.pending.json"`. Solo si es correcto, arrancar manualmente con ese archivo, --run y --control-dir "$XDG_RUNTIME_DIR/fm1-link". No usar --autostart. No reemplazar profile.json sin copia y validación. Para maestro externo el bridge seguirá sus mensajes; detener el maestro antes de arrancar. La activación desde GUI/rearme automatizado y recuperación de notas se mantienen pendientes.
- Ajustes táctiles en CSS y compatibilidad JS (AbortController con timeout explícito, clonación JSON y comprobación de propiedades compatible). No se declara certificación Safari ni Android físico.
### Evidencia
CI #40 PASS 98/98 (12 nuevas), [run 47228854248](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47228854248), job 144690254006, checkout 0a603d6a7caa89a82c965a57c00c76883b3e4122. Pruebas de almacenamiento, autenticación, entradas inválidas, permisos, enlaces simbólicos y aislamiento de configuración activa; Node syntax PASS.
CI #42 FAIL infraestructura de navegador, [run 47228951645](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47228951645), checkout 5313034d1176c507de44213283e43dd0adeae23e; fixtures PASS, instalación Playwright FAIL (Ubuntu 26.04 no soportado por versión 1.51), smoke test SKIPPED. Corrección: runner browser fijado a ubuntu-24.04 en 7a73c5e6c0d168a17d9598bca0d33c67ed0e09c3, sin desactivar pruebas. Consultar nueva ejecución antes de declarar navegador PASS. ARMv6, ALSA real, AP, latencia, iPad/Android físico: SKIPPED.

## Revisión 8 — activación controlada desde la GUI
- CI #43 y #44: PASS en fixtures y Chromium 1280x800 y 390x844 (emulación táctil); logs de los jobs 144690930257 y 144691209357. [CI #44](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47229124521). No es prueba en tablet física.
- Botón Aplicar a sesión detenida: validación de perfil completo, confirmación explícita, revisión de configuración activa para rechazar solicitudes obsoletas, solo maestro interno sin reproducción, sin teclas/pedales registrados y 300 ms sin mensajes musicales MiniLab. Envía Panic a los canales anteriores antes de sustituir motor lógico y reloj; no crea ni elimina suscripciones ALSA, no emite Start/Continue, no escribe profile.json ni cambia maestro. El borrador puede guardarse de forma independiente. La revisión de perfil se reinicia al arrancar otra sesión; no garantiza detección de revisiones entre procesos.
- Los mensajes de entrada se procesan antes de las órdenes locales en cada vuelta. El registro de teclas/pedales se basa en los mensajes recibidos, no confirma estado físico ni detecta toda pérdida/overflow; no tocar instrumentos durante el cambio, detener arpegiador y secuenciadores y liberar pedales. No garantiza ausencia de carreras de entrada/USB; cambio de maestro y reconexión del modo filtrado siguen requiriendo rearme manual. Si falla el envío Panic, no se sustituye el perfil y la sesión termina; algunas órdenes Panic anteriores pueden haberse enviado. No utilizar esta operación durante actuación.
- API autenticada apply_profile: perfil limitado y expected_revision. Comandos ordinarios conservan límite 1024 bytes; solo activación admite hasta 17408 bytes en canal local/HTTP, con perfil normalizado máximo 16 KiB.
- CI #50: fixtures PASS 108 pruebas, 10 nuevas (guardas, teclas y pedales, revisión, fallo de envío, canales y validación HTTP). [run 47229999843](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47229999843), job 144694262578, checkout 17be91d7dfdedf15a70930b619acc4691319ac30. CI #51 añade ensayo de activación en navegador, en ejecución al documentar; no declarar PASS hasta consultar logs. ARMv6/USB físico, Wi-Fi, latencia y recuperación filtrada siguen sin certificar.

## Revisión 9 — supervisor de recuperación USB experimental
- CI #51 y #52: navegador PASS en ambas resoluciones con activación de perfil incluida; CI #51 fixtures PASS 108/108, [run 47230024249](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47230024249).
- recovery.py es un modo alternativo, **solo maestro interno**, no sustituye al bridge existente. Mantiene el perfil activo y BPM en memoria durante la pérdida de USB, cierra las suscripciones propias, reintenta cada 2 s tras un fallo y exige las tres identidades y direcciones verificadas. No elimina rutas ajenas. Si una consulta bloquea, la reconexión puede tardar más y el control local puede agotar timeout.
- Estados: waiting (sin salida, espera USB), disarmed (USB verificado, registra teclas/pedales pero no reenvía mensajes), ready (rearme explícito; reloj sigue detenido). El botón Rearmar MIDI exige revisión vigente, sin teclas/pedales registrados y 300 ms de inactividad. Al rearmar envía Stop y Panic de los canales del perfil, nunca Start. El operador debe detener físicamente secuenciadores y liberar teclas/pedales antes de rearmar; no hay certeza de estado físico ni de que el firmware implemente Panic. El estado de revisión se conserva en el proceso, no entre reinicios. No se ofrece rearme automático ni recuperación de fase musical.
- Si se pierde una identidad no se envía Stop/Panic a puertos no verificados; puede ser necesario detener FM-1 manualmente. El supervisor recupera la sesión completa, no garantiza continuidad del otro FM-1. El perfil en RAM se pierde si se reinicia el proceso o la Pi; guardar borrador/exportar para conservarlo. Con maestro externo, usar el bridge previo y rearme manual.
- Para ensayar, detener el bridge existente y comprobar que no haya rutas directas ni servicio activo. Ejecutar:
```sh
python3 recovery.py bindings.json profile.json --run --control-dir "$XDG_RUNTIME_DIR/fm1-link"
```
El gateway de revisión 9 admite arm autenticado y muestra espera/rearme en consola; el usuario debe confirmar y después pulsar Start por separado. Plantilla optativa systemd/fm1-link-recovery.service; no habilitar al arranque. No ejecutar ambos servicios ni router.py watch a la vez. Aún no verificado sobre systemd real.
### Evidencia
CI #60 fixtures PASS 115/115 (7 nuevas), [run 47231317015](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47231317015), job 144698850909, checkout 72ca9d28f38cdeaba707abd3b41208b5e6c6d0fc. CI #61 fixtures PASS 115/115, job 144698909614, run 47231333636. Pruebas simulan USB ausente, pérdida, espera, bloqueo previo a rearme, cambios de perfil y errores de envío. Nueva prueba Chromium de recuperación publicada; pendiente resultado del workflow actualizado. ARMv6, ALSA real, conexión física, tiempo de recuperación, jitter, AP Wi-Fi: SKIPPED. Siguiente: validar CI navegador, preparar AP aislado y empaquetado reproducible, luego ensayo real.

## Revisión 10 — SHRUB 1.63 y preparación Wi-Fi autónoma
### Conocimiento compartido
[PR #121](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/121) propone integrar el lote SHRUB en la base central y solicitudes CHO para PRACTICE, ANALIZER, SCREEN y Knowledge Radar. Referencia primaria: https://shrub.audio/guide/ (V1.63, GLOBAL/PORTS, MIDI and USB y Appendix C); vídeo aportado por el usuario: https://youtu.be/WcG9iUkLq30 (captura vista, reproducción completa no disponible). Para LINK mantener ambos FM-1 en DEVICE; no conectar HOST a otro host. El manual documenta HOST para periféricos autoalimentados o hub alimentado, y BLE MIDI LEAD/SYNC/ALL; no implica que LINK implemente BLE. Comparar conexión directa con LINK en pruebas futuras. El audio se gestiona por separado.
- `profiles/shrub-163-dual.example.json`: ejemplo importable por la GUI, reloj interno 125 BPM, CH1 -> A, CH2 -> B, notas y pitch bend, CC 16–19 macros, 64 sustain, 71 resonancia y 74 cutoff según mapa de fábrica. Revisar mapa configurado en cada unidad y canal de recepción; los valores no se detectan automáticamente. No habilita salida de firmware a firmware, SPP/NRPN/MPE, ni certifica hardware. No instalar firmware ni modificar bootloader.
### AP experimental, solo preparación
Raspberry Pi OS Lite de 32 bits compatible con Zero W original, con NetworkManager (Bookworm o posterior compatible). `ap_config.py` genera archivos privados en un directorio nuevo, no ejecuta comandos de sistema ni activa red. SSID FM1-LINK, IPv4 10.42.17.1/24, canal 6 por defecto (1/6/11), WPA2-PSK con clave aleatoria independiente del token web. No guardar claves en el repositorio ni publicarlas. Ejemplo:
```sh
python3 ap_config.py "$HOME/.fm1-link-ap"
```
Ensayo manual únicamente en una SD dedicada y desde consola local (no desde SSH por wlan0). Configurar país WLAN conforme a ubicación; verificar NetworkManager activo, wlan0 con soporte AP, red sin solapamiento y ausencia de uplinks. Comprobar que no hay conexión llamada FM1-LINK ni archivo destino previo; si existe, detenerse y revisar. Instalar el perfil generado como root:root modo 0600 en /etc/NetworkManager/system-connections/FM1-LINK.nmconnection, recargar únicamente con nmcli connection load de ese archivo y activar explícitamente con nmcli connection up id FM1-LINK. Verificar con nmcli device status e ip -4 addr show wlan0. Si falla, bajar la conexión y eliminar únicamente el perfil creado mediante nmcli connection delete id FM1-LINK. No habilitar autoconnect hasta pruebas físicas. No ejecutar sobre la SD del programador ZERO W.
```sh
python3 web_gateway.py "$XDG_RUNTIME_DIR/fm1-link" "$HOME/.fm1-link-ap/web-token" --bind 10.42.17.1 --port 8080 --allow-private-http
```
Conectar tablet al SSID usando la clave del archivo privado; abrir http://10.42.17.1:8080 e introducir el token web. El AP usa IPv4 shared (DHCP y capacidad de NAT/forwarding): funciona sin Internet pero **no constituye aislamiento de red si existe otro uplink**. No usar con interfaces de subida activas, ni en redes ajenas. HTTP no cifra el token; WPA2 no sustituye TLS ni protege de todos los miembros de la red. Pendiente política explícita de firewall, arranque autónomo y pruebas DHCP/reconexión. El acceso web no transporta audio ni MIDI directo.
Fuentes: https://www.raspberrypi.com/documentation/computers/configuration.html ; https://networkmanager.dev/docs/api/latest/nm-settings-keyfile.html ; https://networkmanager.dev/docs/api/latest/settings-ipv4.html ; https://networkmanager.dev/docs/api/latest/settings-802-11-wireless.html
### Evidencia
CI #64 PASS 115/115 + navegador 1280x800 y 390x844 + ensayo recuperación USB (simulado), run 47231504463, jobs 144699500460 y 144699500982, checkout 7f06ef910de62a995110e0962ad83e50d58daf79. CI #67 fixtures PASS 119/119 (4 nuevas), run 47233110764, job 144705083646, checkout 548c3ef6d13d3a18e655c28607f4e1b68dcc82cc. Pruebas de generación/configuración/permisos y perfil SHRUB; no carga real de NetworkManager, ni AP, ni Zero W físico. Browser pendiente de consulta en este checkout. Siguiente: validar AP y firewall en sistema compatible, preparar paquete y pruebas físicas sin activar arranque automático prematuramente.

## Revisión 11 — aislamiento del AP (plantilla experimental)
SAMPLA queda como EXTRA aplazado por decisión del propietario: PR #123 cerrada sin fusionar, issue #122 cerrado como no planificado; PR #124 solo archivo documental. No cambia el alcance de LINK.
- network/fm1-link.nft: tabla propia inet fm1_link_guard para wlan0 dedicado a FM1-LINK, DHCPv4 y HTTP 8080 local; bloquea otro tráfico IP entrante/saliente por wlan0 y forwarding desde/hacia wlan0, incluidos otros uplinks. No modifica tablas de terceros ni ejecuta flush ruleset. No garantiza aislamiento L2 entre clientes, no sustituye TLS ni otras políticas de seguridad. No usar wlan0 para gestión SSH mientras esté aplicada.
- Antes de activar el AP, desde consola local de una SD dedicada: comprobar que no exista la tabla inet fm1_link_guard, revisar reglas existentes y ejecutar sudo nft -c -f network/fm1-link.nft. Solo si correcto y wlan0 reservado, sudo nft -f network/fm1-link.nft. Verificar sudo nft list table inet fm1_link_guard. Activar AP según revisión 10. Tras ensayo, desactivar primero AP y retirar solo la tabla propia con sudo nft delete table inet fm1_link_guard. No habilitar persistencia ni modificar firewall global todavía. Si otro servicio elimina reglas, detener AP; no se ha implementado vigilancia de integridad. La política DHCP/HTTP puede verse bloqueada por otras cadenas del sistema.
- systemd/fm1-link-web.service: plantilla de usuario, requiere recovery, bind explícito a IP AP, sin Install ni restart automático. Instalar y arrancar manualmente únicamente tras verificar AP, firewall, token privado y servicio recovery. No iniciar automáticamente reproducción. No es aún arranque autónomo definitivo.
- CI añade pruebas estructurales y job de carga nftables dentro de namespace desechable; comprobar resultados antes de considerar validada la sintaxis/instalación. Pendiente tráfico real DHCP, HTTP, bloqueo de forwarding, WLAN, systemd y ARMv6; no hay imagen SD final. Fuente: https://manpages.debian.org/testing/nftables/nft.8.en.html .

## Revisión 12 — arranque autónomo experimental
Integrado el suplemento local R12 sobre 63ee2f1f1bc41e9f85a4c93401ca4f7142d3cffb (CI #73 success). El supervisor network/ap_lifecycle.py verifica perfil NetworkManager por UUID, wlan0 libre, tabla propia y dirección; carga firewall antes de activar AP, y en parada desactiva AP antes de retirar tabla. Ante rollback no verificable conserva firewall. Se añade bloqueo cooperativo flock no bloqueante para evitar dos ejecuciones simultáneas del script; no impide que terceros modifiquen NetworkManager/nftables. Solo root. No hay vigilancia continua de reglas.
- systemd/system contiene plantillas de sistema (no confundir con unidades de usuario anteriores): AP, MIDI recovery, HTTP y target fm1-link-appliance.target. No instaladas ni habilitadas. El target inicia servicio MIDI en modo desarmado y GUI tras AP; el usuario debe rearmar y pulsar Start por separado. 
- Instalación futura solo SD dedicada con Pi OS Lite 32-bit ARMv6; código y reglas root-owned sin escritura por fm1link en /opt/fm1-link. Crear usuario/grupo sin privilegios fm1link con acceso ALSA (audio si procede), datos privados /var/lib/fm1-link (0700), bindings.json, profile.json interno, web-token 0600 y drafts/ 0700. /etc/fm1-link/ap.uuid root-owned y perfil NM generado e instalado, sin autoconexión. No crear credenciales ni modificar red en CI. No habilitar target al arranque antes de ensayo físico desde consola local.
- Pruebas originales R12: 10/10 PASS local en mocks, verificadas de nuevo 04/12/2026. Dos adicionales de bloqueo y symlink publicadas en 8781752673b4a095241c18d2e1e35c68416c57e1; CI pendiente. systemd-analyze verify local no completado por ausencia de NetworkManager.service. Pendientes: DHCP/HTTP/forwarding reales, pérdida de firewall, systemd, permisos ALSA, ARMv6, latencia y jitter. No se ha generado imagen microSD. SAMPLA permanece EXTRA, fuera del alcance.

### Empaquetado reproducible (preparación de la SD)
package_source.py construye un ZIP de código desde un SHA Git exacto, ejecutado desde la raíz del repositorio. Usa lista cerrada de archivos de ejecución, documentación y ejemplos públicos (incluido SHRUB previo); rechaza archivos ausentes o enlaces simbólicos. No lee el árbol de trabajo, bindings privados, tokens ni credenciales. MANIFEST.json registra SHA-256 por archivo, commit y estado no certificado; el ZIP se genera con metadatos deterministas y checksum externo. No contiene imagen de sistema operativo, no instala ni habilita servicios. El nuevo job package requiere fixtures, browser y network en verde; publica un artefacto de código, no una release ni imagen microSD. Cinco pruebas nuevas de reproducibilidad, integridad, allowlist y validación de SHA/tipo de archivo publicadas; CI pendiente. El ZIP R12 local original se reextrajo y volvió a ejecutar 10/10 PASS; SHA256 f75c85e88919eed410e94b9810f7fff6e118553ff837128ede9729997d42f0e4. La revisión de sistema y red física sigue pendiente.

## Revisión 13 — instalación inicial supervisada

CI #80 verificado: 138/138 pruebas (job 144736710568), browser, network y package PASS. [Ejecución](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47242553098), checkout 5201648367b9c67938957bee648d16bd17903e0c.

El nuevo install_appliance.py prepara una instalación desde el ZIP generado por CI, no desde un checkout sin manifiesto. Se verifica el SHA-256 de cada archivo y la lista cerrada de fuentes, el modelo Zero W original/armv6l, ALSA/RtMidi, dependencias, cuenta sin login, perfil interno y bindings explícitos. El manifiesto comprueba integridad, no autenticidad criptográfica: descargar únicamente artefactos del repositorio de confianza y verificar checksum del ZIP antes de extraerlo en un directorio de confianza sin escritura de terceros. Nunca ejecutar código descargado no revisado como root.

### Procedimiento experimental (consola local, SD nueva y dedicada)
1. Grabar Raspberry Pi OS Lite de 32 bits compatible con Zero W; seleccionar la versión exacta y comprobar checksum desde https://www.raspberrypi.com/software/operating-systems/ . No utilizar la SD de FM1 ZERO W ni modificar sus archivos. La grabación de la imagen base no la realiza el instalador.
2. Configurar país WLAN, instalar dependencias desde repositorios oficiales compatibles con ARMv6; comprobar disponibilidad de python3-rtmidi y su API ALSA antes de instalar. Se requieren NetworkManager, nftables, iproute2, alsa-utils y Python 3 compatible. La instalación inicial de paquetes puede requerir Internet; LINK funcionará offline una vez preparado. Crear cuenta/grupo de sistema fm1link sin login, con shell nologin, y comprobar grupo audio. No instalar paquetes genéricos armhf sin confirmar ARMv6.
3. Extraer el paquete de código R13 verificado. Conectar MiniLab y FM-1 mediante hub alimentado, ejecutar python3 usb_router.py scan y preparar bindings.json con valores reales (no ejemplos), y profile.json con maestro internal. Detener cualquier otro router MIDI.
4. Desde el directorio extraído fm1-link ejecutar primero:
```sh
python3 install_appliance.py --bindings /ruta/bindings.json --profile /ruta/profile.json
```
Solo tras preflight correcto y revisión de destinos, desde consola local:
```sh
sudo python3 install_appliance.py --bindings /ruta/bindings.json --profile /ruta/profile.json --install --dedicated-sd
```
Instala exclusivamente archivos previstos, nuevos, en /opt/fm1-link, /etc/fm1-link, /var/lib/fm1-link, perfil NM y cuatro unidades de sistema. Genera credenciales independientes privadas. Rechaza destinos existentes; en fallo ordinario intenta retirar solo archivos/directorios creados. No modifica cuentas, no instala paquetes, no formatea, no inicia NM ni servicios. No es actualización de instalaciones existentes ni recuperación garantizada ante corte de corriente. Ejecutar en sistema dedicado sin procesos concurrentes que manipulen los destinos.
5. Con wlan0 libre, desde consola local, revisar el perfil y las reglas, cargar el perfil instalado con sudo nmcli connection load /etc/NetworkManager/system-connections/FM1-LINK.nmconnection (no activar manualmente antes del firewall). Revisar unidades con systemd-analyze verify; sudo systemctl daemon-reload. Iniciar manualmente sudo systemctl start fm1-link-appliance.target y comprobar los tres servicios, reglas, IP, DHCP, GUI y estado desarmado. Consultar las credenciales localmente con privilegios apropiados; no copiarlas a registros ni al repositorio. Antes de ensayar rearme, detener los secuenciadores y liberar teclas/pedales. No habilitar el target automáticamente en esta revisión.
6. Detener con sudo systemctl stop fm1-link-appliance.target; comprobar estado real del AP, firewall y MIDI. Si falla el cierre, conservar el firewall y revisar desde consola local. No eliminar archivos ni tablas ajenos.

### Evidencia y límites
11 nuevas pruebas de instalador (fixture de árbol temporal, manifiesto, permisos, rollback, no sobrescritura, perfiles y credenciales). CI del checkout R13 pendiente de consulta. No hay imagen .img/.img.xz ni instalación física. No se garantiza disponibilidad/compatibilidad del paquete RtMidi en la imagen exacta seleccionada. No activar arranque en boot hasta pruebas sobre la SD real. SAMPLA permanece EXTRA sin cambios.

## Revisión 14 — primera imagen de puesta en servicio (candidata)

CI #90 R13: 149/149, fixtures, navegador, red y empaquetado PASS, checkout bc3d60f1efd58f2e0a736412bf4ac811308bb4ab; [run 47255950613](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47255950613), artefacto 15802969953. Firewall cargado en namespace desechable, no ensayo físico de DHCP/forwarding. 

image/prepare_pi_gen.py prepara una copia nueva del constructor oficial https://github.com/RPi-Distro/pi-gen fijado a 4be6bbd0933c900517cb309d4f4f44267d2c2cac (tag 2026-06-18-raspios-bookworm-armhf), Raspberry Pi OS Lite 32-bit, etapas 0–2. Instala por repositorios de la distribución Python, RtMidi, ALSA, NetworkManager, nftables e iproute2. Comprueba import de RtMidi y API ALSA durante construcción emulada, crea cuenta de servicio sin login y deposita el paquete de código comprobable en /usr/local/share/fm1-link/fm1-link. Registra versiones de dependencias en packages.tsv y procedencia en build-info.json. Bookworm elegido como base compatible de referencia; las dependencias se resuelven al construir, por lo que fijar pi-gen y código no implica reproducibilidad bit a bit del sistema completo. Fuente: https://www.raspberrypi.com/documentation/computers/os.html .

El nuevo job image se activa solo bajo workflow_dispatch o marcador explícito [image-build] del commit, tras fixtures/browser/network/package correctos. Construye en runner desechable con Docker y QEMU, verifica xz y SHA-256, publica artefacto candidato y logs si disponibles. No graba discos del usuario. No contiene credenciales comunes, enlaces a dispositivos inventados, ni activa SSH, AP o servicios FM1 LINK. País WLAN ES como configuración inicial. El primer arranque requiere alta del usuario de administración y puesta en servicio local R13 (bindings físicos, perfil, instalación, AP y rearme explícitos); el asistente headless desde tablet es un hito pendiente, no una función de esta imagen. No declarar certificación ARMv6 física por una compilación armhf ni por QEMU genérico.

Cinco pruebas nuevas verifican receta, versión fijada, manifiesto, ausencia de autoactivación y sintaxis shell. Primera ejecución real del job image solicitada por este commit; resultado pendiente. No incluir SAMPLA. No habilitar arranque automático hasta verificar la puesta en servicio real.

## Revisión 15 — enrolamiento USB desde navegador

R14: CI #94 completo PASS (5/5), checkout 4e586896ffbafd20882dc9931fb92e74e63367db, 154 pruebas. [Imagen candidata](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47260751319/artifacts/15809565270), ZIP exterior 584119324 bytes, SHA-256 e90c2cf9f29c61889e98b04ebd5bb39b216fed680befceba4a74793cd90360bc; [logs](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47260751319/artifacts/15809145861). El job image 144799633601 instaló python3-rtmidi 1.4.7-1+b2 armhf y completó stage2/99-fm1-link, exportación y comprobación xz. No se verificó el arranque en ARM1176 físico.

enroll_usb.py y enrollment/ proporcionan un asistente mint responsive, independiente del motor MIDI. GET /api/scan obtiene los puertos USB y sus direcciones ALSA; POST /api/enroll vuelve a consultar dispositivos, compara huella del snapshot (incluido devnum y conexiones), exige tres slots distintos, direcciones correctas, identidad no ambigua y ausencia de suscripciones en los slots seleccionados. Devuelve únicamente bindings.json para descargar: no escribe archivos en la Raspberry, no crea conexiones, no envía MIDI. Selección de instrumentos por puerto físico, no certifica identidad comercial por VID/PID. Un cambio posterior al exportado requiere nueva inspección durante puesta en servicio.

Arranque manual como usuario no privilegiado con acceso ALSA y token privado ya creado:
```sh
python3 enroll_usb.py /ruta/privada/web-token
```
Por defecto escucha 127.0.0.1:8080. Para acceder desde tablet se puede ejecutar con --bind 10.42.17.1 --allow-private-http únicamente en AP dedicado ya configurado y protegido por el firewall propio; detener previamente el gateway principal y otros routers que utilicen estos puertos. No compartir token, no exponer a redes ajenas, HTTP sin TLS. No utilizar esta herramienta como sustituto de la puesta en servicio local R13. El asistente exporta el JSON pero no instala ni habilita servicios. La imagen R14 publicada no contiene todavía R15. Queda pendiente preparar AP de comisionamiento inicial sin teclado, con credenciales únicas, y transición explícita al modo operativo; también evaluación ARMv6 física y pruebas de red. SAMPLA sigue aplazado.

Siete nuevas pruebas de enrolamiento (incluido HTTP real en loopback), comprobación JS y prueba Chromium móvil de descarga y rechazo de snapshot obsoleto; resultados pendientes. No se solicita nueva construcción de imagen en este commit para evitar generar imágenes antes del siguiente hito de comisionamiento.

## Revisión 16 — credenciales de puesta en servicio desde tablet

R15 verificada: CI #105, commit 1dafc336c4a98b0c0b4f63d4734812e74baf5373, [run 47361216842](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47361216842), 161/161 (job 145138935491), navegador 145138935510 PASS incluido enrolamiento móvil y rechazo de snapshot obsoleto; network y package PASS. Imagen omitida por diseño.

enrollment/prepare_sd.html es HTML único que funciona offline, genera claves independientes con crypto.getRandomValues (24 bytes Wi-Fi, 32 bytes token, codificación hexadecimal), elige canal 1/6/11 y descarga FM1-LINK-SETUP.json (schema 1). Sin red, librerías externas ni persistencia en localStorage. No hay clave por defecto; no equivale a verificar entropía de cualquier JSON aportado manualmente. El archivo contiene secretos en claro: guardarlo en lugar privado, sin nube compartida, sin subirlo al repositorio ni incluirlo en artefactos. No se ha habilitado importación al arrancar. La eventual copia temporal a FAT no proporcionará permisos Unix ni borrado seguro; será necesario retirar el archivo tras importación confirmada y considerar rotación si se expone.

commission_seed.py valida archivo acotado a 1024 bytes, esquema y campos exactos, claves duplicadas, formato de credenciales, canal, symlinks y tipos no regulares. Sin --stage solo valida y emite metadatos sin secretos. Con --stage crea un directorio nuevo 0700, archivos 0600 para perfil NetworkManager sin autoconexión, UUID y token web, sin modificar red ni ejecutar servicios; exige padre de confianza y rechaza sobrescritura. Ejemplo local de desarrollo:
```sh
python3 commission_seed.py /ruta/privada/FM1-LINK-SETUP.json
python3 commission_seed.py /ruta/privada/FM1-LINK-SETUP.json --stage "$HOME/.fm1-link-seed"
```
Incluido en lista cerrada de paquete e instalador. Nueve pruebas nuevas y una prueba Chromium offline (generación, descarga, dos conjuntos distintos, formato y viewport móvil); CI pendiente de consulta. No se ha construido nueva imagen. Pendiente: servicio de importación desde partición de arranque y AP temporal de enrolamiento con separación de privilegios, transición explícita al modo operativo, recuperación ante fallos y ensayo físico. No presentar esta revisión como headless completo. SAMPLA permanece EXTRA, sin cambios de alcance ni bootloader.

## Revisión 17 — primer arranque headless, modo enrolamiento

R16 verificada: CI #113 completo (fixtures, browser, network y package), checkout 6e17bbbb98ab4704d98f9b37860129772d55caa4, [run 47405342786](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47405342786); imagen omitida por diseño. 

R17 añade setup_boot.py y dos unidades separadas del router operativo. En la nueva imagen candidata, únicamente se enlaza la unidad setup-http a multi-user.target; esta depende del AP de puesta en servicio. Sin semilla ni estado anterior no se debe iniciar el AP. Si existen /opt/fm1-link, /etc/fm1-link o /var/lib/fm1-link, se rechaza la puesta en servicio de esta modalidad. No se habilita el motor MIDI, gateway operativo ni target appliance.

Procedimiento de prueba de la futura candidata R17: grabar una SD exclusiva, abrir enrollment/prepare_sd.html desde el paquete de código en tablet, crear credenciales privadas, copiar FM1-LINK-SETUP.json a la raíz FAT de arranque (montada como /boot/firmware en Bookworm). No configurar otra conexión WLAN para wlan0 durante esta prueba. El servicio valida modelo original Zero W y montaje, importa en estado privado /var/lib/fm1-link-setup (root:fm1link 0750, perfil y UUID root 0600, token fm1link 0600), sincroniza los datos y retira el JSON. Retirar el archivo FAT no garantiza borrado seguro. Si se repite la misma semilla tras interrupción se acepta; si difiere se conserva y se rechaza el reemplazo. No se genera clave por defecto. Conservar copia privada de claves y comprobar su custodia. El perfil independiente /etc/NetworkManager/system-connections/FM1-LINK-setup.nmconnection no sobrescribe perfiles existentes. Reutiliza supervisor de AP con reglas de firewall del código empaquetado. Rechaza wlan0 ocupado y tabla previa. El servicio HTTP de enrolamiento no privilegiado escucha 10.42.17.1:8080; el usuario se conecta a FM1-LINK, abre dicha dirección, introduce token y exporta bindings.json. No escribe bindings en el router operativo ni transmite MIDI.

La receta instala exclusivamente las unidades de preparación en la imagen. Se solicita nueva construcción candidata [image-build], tras CI de software en verde. Once pruebas adicionales de importación persistente, reinicio, semilla diferente, error parcial, symlink y protección de perfiles. No se ha certificado aún el comportamiento de systemd/NetworkManager en Zero W ni interacción con la configuración de usuario del primer boot de Pi OS. No garantizar acceso headless hasta ensayo. Transición al modo operativo desde navegador, enrolamiento persistente y recuperación remota pendientes: detener primero ambos servicios de setup antes de instalar modo operativo; no utilizar R13 sobre este AP activo. La imagen R14 anterior no incluye estas novedades. SAMPLA permanece aplazado.
