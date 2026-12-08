# STEPPA R2 · Cierre dirigido de comprobaciones LINK

**Fecha:** 2026-12-08 UTC. **Dictamen:** `BLOCKED_AF_UNIX` y `BLOCKED_NETNS`. No se ha detectado una nueva regresión funcional: el entorno bloquea operaciones antes de las aserciones. No es un PASS. No se repitieron las 245 pruebas anteriores, Chromium, rendimiento ni empaquetado. Sin MIDI físico, servicio, imagen ni cambio de reglas del anfitrión.

- Candidato inalterado de la [PR #166](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/166): `9c3c1233cfcb701e75b41aa457442b990b21fb89` ([fuente](https://github.com/josxtm/FM1-USB-MULTIBOOT-/tree/9c3c1233cfcb701e75b41aa457442b990b21fb89/fm1-link)).
- [Extracto QA R2](STEPPA-R2-LINK-QA.txt), SHA-256 `ab76578a23c4c95bb5d52cf6bf5ede42e153eadef855a394d077f9a4a602cc98`. Rutas de traceback normalizadas, sin modificar mensaje ni resultado.
- Linux x86-64 6.18.64, Python 3.12.16. Dos tests intentados y dos errores EPERM al crear `AF_UNIX/SOCK_DGRAM`; salida 1, cero PASS. `unshare --net true`: salida 1, EPERM. La matriz de tráfico no se ejecutó. No se elevó privilegio ni se intentó sortear restricciones.
- [Chromium R1](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/13b710b8303d7eb0a40d078aeb76ec0431185591/fm1-link/docs/STEPPA-S07-R1-CHROMIUM.txt): evidencia previa 6/6, no repetida. CI histórico del baseline no certifica este candidato.

## Reproducción futura: dos sockets, sin privilegios

Usar checkout limpio del SHA exacto (no R2 documental, ni HEAD móvil), Linux con Python 3.11 como CI o versión documentada, directorio temporal local de permisos privados y AF_UNIX datagram habilitado por política. Sin hardware, sin iniciar LINK. Si el primer socket da EPERM, registrar bloqueo de entorno, no cambiar código ni aplicar mocks.

```bash
git switch --detach 9c3c1233cfcb701e75b41aa457442b990b21fb89
test "$(git rev-parse HEAD)" = 9c3c1233cfcb701e75b41aa457442b990b21fb89
test -z "$(git status --porcelain)"
cd fm1-link
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=tests:. python3 -m unittest -v \
  test_control.SocketTests.test_round_trip \
  test_control.SocketTests.test_second_listener_refused
```

**Aceptar:** dos tests OK, ninguno omitido y código 0; intercambio de estado real mediante socket local, ruta retirada al cerrar y el segundo listener rechazado sin retirar el socket del primero. No presentar el rechazo esperado del segundo listener como EPERM de entorno. Si falla con el primer socket operativo, preservar traceback y clasificar FAIL sin modificar el candidato.

## Reproducción futura: tráfico aislado

Solo en una **VM Linux desechable autorizada**, no en la Pi, MSI de producción, AP, host de red compartida o entorno que niegue namespaces. Preparar previamente Ubuntu 24.04 o Linux equivalente con Python 3, nftables, iproute2, util-linux (unshare/nsenter), procps (sysctl), veth y permisos administrativos concedidos **dentro de la VM**. Nada de interfaces físicas ni reglas en el espacio de red del anfitrión. La prueba existente exige root en el namespace nuevo; no es una indicación para elevar permisos en la sesión que falló.

Desde el mismo checkout en `fm1-link/`, comprobar que el preflight muestra **solo loopback**. Si no, parar. En una terminal autorizada de la VM:

```bash
sudo unshare --net sh -eu -c 'test "$(readlink /proc/self/ns/net)" != "$(readlink /proc/1/ns/net)"; ip -o link show'
sudo unshare --net python3 tests/firewall_traffic.py
```

Usar el [script original](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/9c3c1233cfcb701e75b41aa457442b990b21fb89/fm1-link/tests/firewall_traffic.py) sin modificarlo. Crea namespaces hijos y pares veth, comprueba la conectividad inicial, valida y carga las reglas candidatas **solo en el namespace desechable**, ejerce la matriz y limpia al salir. **Aceptar:** código 0 y `PASS isolated firewall traffic matrix`, con siete caminos TCP probados antes, durante y después; web local del AP y uplink no relacionado permitidos, accesos/proxies/forwarding no previstos bloqueados, puertos DHCPv4 UDP en ambos sentidos (no equivale a una concesión real), huella estable bajo tráfico y sensible a cambio de regla. No hay incidencia de hardware ni mide una Pi física. Ante error, conservar log y destruir la VM; no aplicar reglas fuera del namespace.

## Evidencia para el centro

Registrar SHA del commit y de archivos de prueba/reglas, sistema, Python, utilidades, comprobación de separación de namespace, hora UTC y código por comando; anexar stdout/stderr completos y SHA-256 de los logs. Reportar cada test como PASS, FAIL o BLOCKED con causa. No crear workflow ni disparar el manual que construye imagen; si es una corrida local no reportar «CI verde». El centro decide si acepta la ejecución en VM y qué CI formal queda pendiente.
