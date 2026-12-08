# STEPPA-S07-JOS-DOT · implementación FM1 LINK

**Estado:** A–D implementadas y verificadas offline en el alcance accesible. CI de GitHub para el candidato **BLOCKED** por el disparador del flujo existente; validación física **NO EJECUTADA**. S08 **NO INICIADA**. Plataforma objetivo: Raspberry Pi Zero W original (ARMv6, 512 MB), no Zero 2 W. Este informe no autoriza TX físico ni certifica compatibilidad del equipo conectado.

- Baseline LINK R22: [`0f46056aa9df9de41c968295cf115b80001d48a5`](https://github.com/josxtm/FM1-USB-MULTIBOOT-/commit/0f46056aa9df9de41c968295cf115b80001d48a5). [Preflight fijado](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/b3ec9e03eb8506c1a6c10cc05678bc643422d5d5/fm1-link/docs/STEPPA-S07-JOS-DOT-PREFLIGHT.md). [Aceptación técnica S03-R1 en PR #149](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/149).
- Fuentes: [manual oficial STEPPA 1.0.1, MIDI](https://danzaimusic.com/firmware/steppa/readme/), [FAQ oficial MiniLab 3](https://support.arturia.com/hc/en-us/articles/6189475866396-MiniLab-3-General-Questions), [especificaciones oficiales Pi Zero W](https://www.raspberrypi.com/products/raspberry-pi-zero-w/). Se reutiliza LINK; no se copia código de MIDI Mapper ni se añaden binarios, firmware o dependencias.

## A. Contrato y ámbito

`fm1-link-steppa/1` es un campo opt-in del perfil existente; perfiles sin `steppa` conservan la ruta original. La versión `1.0.1` es una **declaración** que el operador debe comprobar en SYSTEM, no una detección USB del firmware. El maestro ha de ser interno. Se rechazan versiones desconocidas, campos extra, modos mezclados, rutas ambiguas y controles reservados. Los dos perfiles en `profiles/` se han probado con entradas sintéticas y no representan el preset de fábrica de MiniLab. Las pruebas no inician ALSA, no envían consultas de presencia o estado y no tocan dispositivos.

## B. Normal mínimo

| Entrada | Tratamiento |
|---|---|
| Teclas | El `Engine/Route` existente remapea canal y conserva nota, velocidad y orden. Note Off o Note On con velocidad 0 liberan. Se suprimen On repetidos sin una liberación intermedia y Off sin On admitido en esta sesión; no se deduplican por cercanía temporal. Dos pulsaciones físicamente indistinguibles sin Off no se afirman como dos notas. |
| Pads | Ruta declarativa: canal 10 de salida para batería STEPPA. Ejemplo 10→10; fixture independiente 3→10. No se asigna un papel de pista por la altura. |
| CC | No se reenvían por defecto. Única excepción configurable: CC111 en un canal tonal permitido, un botón por destino, flanco bajo→alto, salida 127. Bajo se consume, alto repetido se suprime. Se dejan fuera CC7 (semántica cambia con JAM), 15/16, pedal, Pitch Bend, PC y SysEx; no están validados para este perfil. |
| Transporte | LINK conserva `Clock` 24 PPQN y 40–240 BPM. Un conjunto opcional de hasta dos CC en canal sin rutas solicita START/STOP al maestro interno; no reenvía esos CC ni acepta un reloj competidor. Se mantienen los botones locales. Continue, SPP y MMC no se habilitan. Los pulsos vencidos se contabilizan, no se reenvían en ráfaga. |
| Recuperación | Se comprueban slot, VID/PID, puerto exacto, dirección, generación USB y suscripciones existentes. Se excluyen etiquetas conocidas MCU/HUI, ALV, DAW y DIN/Thru del controlador; las etiquetas no prueban por sí solas que el puerto sea musical. La sesión nueva queda desarmada; se vuelve a verificar al rearmar. No hay Start/Continue ni liberaciones antiguas en el destino nuevo; si se pierde la identidad no se intenta un envío de limpieza. En STOP/Panic de STEPPA se usan Note Off explícitos de las notas rastreadas, no CC de limpieza no acreditados. |

El enlace normal reutiliza `Engine/Route/Clock`, `AlsaBridge`, inventario y supervisor `Recovery`. El fanout directo no se usa conjuntamente ni debe activarse como alternativa. El monitor de suscripciones es periódico; no promete bloqueo instantáneo entre muestras ni descubrir ecos fuera del grafo USB/ALSA. No se identifica de forma permanente una unidad idéntica intercambiada por otra coincidente: tras cambiar cables, revisar asignaciones antes de rearmar. El perfil normal documenta retransmisión, no certifica el estado físico que modifica el significado musical de notas en STEPPA.

## C. JAM diagnóstico, sin salida

`jam-diagnostic` no permite rutas, reloj ni comandos MIDI; sus ramas de rearme, recepción, activación y cierre no escriben al destino. Puede describir entradas absolutas, relativas (complemento a dos) y flancos de botones y notas, con historial de 16 acciones. Ningún almacenamiento, interfaz HTTP ni ruta ALSA confirma JAM. **En operación queda bloqueado**, incluso si el usuario eligió ese perfil.

Solo el replay invoca una confirmación simulada, ligada a rol, firmware, estado `jam`, generación de sesión y ventana de 2 s. Identidad, versión, perfil o generación incorrectos, vencimiento y reinicio descartan acciones; no se envía la liberación al rol nuevo. Una confirmación simulada admite una acción a la traza, **nunca a un sinte**. No se implementa reconocimiento activo, copia del mapper, SEND/CLEAR MAP ni guardado en el FM‑1.

## Persistencia y rollback

Importar el JSON de ejemplo desde **Matriz**; comprobar modo, revisar asignaciones y usar **Guardar en Zero W** para dejar un borrador local validado y atómico. La biblioteca local conserva ambas variantes; la Zero W guarda un borrador fijo; no guarda confirmaciones o generaciones. Solo al aplicar explícitamente en sesión lista y parada (sin notas/pedales, 300 ms de inactividad y revisión vigente) cambia el runtime. Guardar no activa ni sustituye el perfil de arranque. La reasignación conserva el perfil y exige rearme manual. Para volver atrás, aplicar el perfil genérico anterior detenido o recuperar el commit base antes de desplegar; no se precisa escribir al FM‑1, firewall, bootloader o sistema. Antes de pasar de otro perfil a JAM, dejar el equipo parado y sin notas activas: entrar en diagnóstico es silencioso, no un Panic.

## D. Regresión, rendimiento y publicación

| Evidencia | Resultado |
|---|---|
| Pruebas nuevas S07 | 11/11: teclas, pads, CC, maestro único, ráfagas, identidad, reconexión, generación, JAM, persistencia y entradas inválidas. Cero MIDI físico. |
| Regresión local | 243 detectadas, 241 PASSED. Dos pruebas de sockets AF_UNIX rechazadas con EPERM (`SocketTests.test_round_trip`, `test_second_listener_refused`); el baseline local mostró los mismos dos errores. Reejecución del candidato excluyendo **solo** esos dos casos: 241/241 PASS. El [CI histórico del baseline](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47958770435) no certifica el candidato. |
| Chequeos del flujo local | `router.py check`, Bytecode Python, `node --check` de ambas apps y empaquetado reproducible con SHA-256 verificado sobre el árbol candidato local. No se ejecutó imagen, navegador, red física ni prueba ARMv6 física. |
| GitHub Actions candidato | El [flujo actual](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/0f46056aa9df9de41c968295cf115b80001d48a5/.github/workflows/fm1-link-ci.yml) en push solo escucha `feat/fm1-link`; no escucha PR. El disparo manual fuerza la construcción de imagen. No se toca el flujo, no se construye imagen y no se empuja a la rama base para inducir un CI. |
| Banco de rendimiento | [JSON medido](STEPPA-S07-PERFORMANCE.json), Linux x86-64/Python 3.12.16; 20.000 pulsos con reloj virtual, 100.000 entradas por repetición, cinco repeticiones por variante y BPM. 120.002 salidas simuladas por caso, cero ticks omitidos y ninguna salida de maestros externos. A 125 BPM: CPU mediana 308,69 → 359,00 ms (wall 308,78 → 359,02 ms). RSS pico conjunto 13.824 KiB. No son jitter ni latencia física ni estimación de CPU/servicio en la Pi. |

Reproducción desde `fm1-link/`: `PYTHONPATH=tests:. python3 -m unittest -v test_steppa_s07`; `python3 -m unittest discover -s tests -v`; `PYTHONPATH=. python3 tests/bench_steppa_s07.py`. No usar el arranque interactivo de ALSA para reproducir estas pruebas. La rama candidata se deja sin fusionar. Cualquier ensayo en Zero W, confirmación JAM real o paso S08 requiere autorización aparte.

### Huellas SHA-256

| Archivo | SHA-256 |
|---|---|
| `steppa_profile.py` | `87ca6ffa39b1383927c0908b1079aa8e64de64d3c1a33301629dc2888dd1dedf` |
| `tests/test_steppa_s07.py` | `9450c3ddd14e9c6e11b5e65b85010b3284b0c9c4a1db0d1664063751aafcd8c6` |
| `tests/bench_steppa_s07.py` | `c545ea2f791c2b69a8312596cf1e0405807bf55ea9e8e8a7b2ce77c2cf6764e2` |
| `profiles/steppa-normal.example.json` | `2f10bdade7224a8bdb8b4fe53f3acfc381fbc771bd8f4a12c5db1811eb734dfb` |
| `profiles/steppa-jam-diagnostic.example.json` | `99f59db73f8baa8f7ad30448d53bc47251abff7c5dbd9167de672a3e0bdae866` |
| `STEPPA-S07-PERFORMANCE.json` | `80a729d0544c948a74c6d58fdd1f386040ddbb50a08cf60cf07960342919b296` |
| `STEPPA-S07-LOCAL-QA.txt` | El hash se fija en Git y consta en la PR. |

No se incluyen perfiles de usuario, identidad USB real, capturas, tokens ni tráfico de terceros.
