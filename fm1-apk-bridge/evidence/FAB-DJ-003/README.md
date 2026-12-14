# FAB-DJ-003 · NetUMP, compilación y sesión UDP local

**Resultado: PASS_HOST_UDP_LOOPBACK_ONLY.** Linux x86-64, GCC/G++ 14.2.0 y GNU ar. Plataforma, ejecutables, hashes de entrada y códigos de salida en [recibo](receipt.json). Referencia de trabajo: [PR #254](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/254), commit `12e2a49dafab7d34c70668debcc8c03d1f7addee`; consultados su guion maestro y directivas FM1 de main `21d739bd62d77abd864084a11b2f8e6a7d595042`. Rama de entrega: `feat/fab-dotjos-netump`.

## Compilación

Se recuperaron los checkouts íntegros por Git HTTPS desde [NetUMP](https://github.com/bbouchez/NetUMP/tree/fdea8aacd733b69049135ed3179fd518402daca5) (`fdea8aacd733b69049135ed3179fd518402daca5`) y [BEBSDK](https://github.com/bbouchez/BEBSDK/tree/022d0f2cd8512b0227148fa253c2a4ffbfb4210f) (`022d0f2cd8512b0227148fa253c2a4ffbfb4210f`). Ambas licencias MIT verificadas y fijadas. Las 14 entradas del lock casaron en el árbol y se verificaron de nuevo por bytes al pasar por el compilador original. No fue necesario modificar los pines, las fuentes upstream ni `build_netump.py`. En este entorno no se reprodujo el bloqueo anterior de recuperación/compilación: el build base salió con código 0, sin diagnóstico del compilador. Un archivo fuente alterado se rechazó antes de crear salida, por árbol modificado y, en el build directo, por hash de blob distinto ([log negativo](negative.log)).

Tres compilaciones desde árboles de salida nuevos (una base y dos del reproductor) generaron exactamente el mismo `libfab-netump.a`: **27.972 bytes**, SHA-256 `4c33d5acb8353b6301ab2a48fae14da042d21ed2cb252026964f5e68ee282740`. Contiene seis objetos: `UMP_Transcoder.o`, `NetUMP.o`, `NetUMP_SessionProtocol.o`, `network.o`, `CThread.o` y `SystemSleep.o`. Se enlazó y ejecutó la biblioteca; no solo se comprobó que existiera el archivo. No se publica el binario ni se copian fuentes de terceros al repositorio.

## Sesión real Network MIDI 2.0

Dos instancias originales de `CNetUMPHandler` (iniciador y receptor) abrieron dos sockets UDP distintos, negociaron sesión, recibieron los UMP palabra por palabra y cerraron con BYE observado por el otro extremo. Se usó un único proceso de prueba, sin red externa, sin dispositivos físicos ni un protocolo alternativo.

| Comprobación | A → B | B → A |
|---|---:|---:|
| Note On MIDI 2.0 | 1 | 1 |
| Note Off MIDI 2.0 | 1 | 1 |
| CC MIDI 2.0 (valor de 32 bits) | 1 | 1 |
| SysEx7 UMP breve y completo | 1 | 1 |
| MIDI Clock (F8) | 1 | 1 |

**Tres repeticiones**, 10 mensajes exactos por sesión, sin duplicados observados durante la ventana posterior de la prueba; logs idénticos. Los estímulos son sintéticos; los datagramas y los callbacks de recepción son reales. [Log de referencia](loopback.log) y [sumas de evidencia](SHA256SUMS). El reloj es un pulso recibido por sentido: no mide tempo, jitter ni resincronización. SysEx8 y fragmentación no ensayados. Regresión del módulo: 58/58 Python. Sin CI lanzado en este trabajo.

### Aislamiento y límites

El entorno admite UDP loopback, pero `ip link set lo up` en la prueba de espacio de nombres devolvió `Cannot open netlink socket: Operation not permitted`. No se elevaron permisos. Aislamiento del **arnés** mediante envoltorios del enlazador: los binds del upstream se limitan a `127.0.0.1`, y envío/recepción se restringen a los dos puertos locales previstos. El negativo de destino fuera de esa dirección se rechazó antes de enviar. No equivale a un espacio de red privado o autenticación frente a otro proceso local, ni cambia el comportamiento de la biblioteca sin el arnés.

No se validó Android `TYPE_VIRTUAL`, APK original, USB, autenticación, otras implementaciones Network MIDI 2.0, admisión al emulador central ni hardware. La evidencia no debe etiquetarse como traza de APK ni usarse para abrir gates centrales. Siguiente paso: conectar un endpoint Android autorizado, comprobar enumeración y TX/RX de la APK fijada, y solo entonces evaluar la ruta al emulador.

## Reproducción

Linux con Git, Python 3, GCC/G++, GNU ar y enlazador compatible con `--wrap`. Obtener y fijar los dos checkouts arriba, sin modificar sus árboles. Ejecutar desde `fm1-apk-bridge`, con directorio de salida **nuevo**:

```sh
python adapters/transports/midi/check_netump.py /ruta/NetUMP /ruta/BEBSDK /ruta/nueva/fab-dj-003
PYTHONPATH=bridge python -m unittest discover -s tests -v
```

El ensayo posterior a la compilación no necesita Internet. El reproductor conserva logs de los dos builds, enlazado y tres sesiones con tiempo límite. Comparar el hash de biblioteca con la misma versión de compilador y arquitectura; un toolchain distinto puede producir otros bytes aun con fuentes idénticas.
