# EMU-SVC-001 · E04: aprovisionamiento y custodia

**Dictamen: PARTIAL.** Custodia y recuperación documental verificadas; despliegue **BLOCKED_HOST**. [Mandato y separación E02–E06](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/235). No se instaló un servicio ni se ejecutó firmware en E04.

## Evidencia contrastada

| Ámbito | Resultado medido |
|---|---|
| Seis originales de EMU-DJOS-004 | 6/6 recuperados de Biblioteca y 6/6 de Dropbox en raíces nuevas desde el entorno de DOTJOS, distinto del trabajador que produjo la integración #233. 7.777.492 bytes en cada almacén; igualdad byte a byte, tamaño y SHA-256 de los seis. 4 ZIP y 1 GZIP con CRC válido; FWSC no es ZIP. 105 entradas de los manifiestos ZIP verificadas. Los dos binarios oficiales y el binario PCM24 fueron cotejados con pines independientes. No se repitió la prueba del motor ni se certificó acceso desde otra cuenta. |
| Candidato [#233](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/233) | 16/16 miembros de su manifiesto fijado en `ec7ea14f3c18e4c8ec4b75cd1da2f06454b3bbee`. Git recuperó además el árbol `59435bb8386d5d7b875e3d58182c86745a48b849` del directorio headless a ese commit. El ZIP de custodia contiene los 16 miembros más su manifiesto: **no es** una distribución autónoma. Dependencias heredadas como `netguard.py`, `fm1_lab.py` y `requirements.txt` se recuperan del árbol fijado. |
| [FWI-PILOT-001](https://github.com/josxtm/FM1-USB-MULTIBOOT-/tree/4db2dae6759d62a360117ac09f2c60350c49d080/fm1-practice/knowledge-base/emulator/headless/evidence/FWI-PILOT-001) | 9/9 miembros del manifiesto fijado y 3/3 vínculos solicitud–recibo de piloto y dos controles. Se recalcularon hashes de solicitud canónica y recibo original, identidad y conjunto de capacidades. El ZIP contiene los nueve miembros más su manifiesto. No hay relectura independiente de LCD, PCM, logs ni otros brutos del intento original: el informe fuente los sitúa en el worker privado de ejecución, no en el conjunto publicado. La recepción por el consumidor no se certifica. |
| Dos ZIP de evidencia | Biblioteca y Dropbox: recuperados tras el depósito, comparados entre sí y con el ZIP de origen, CRC y manifiestos internos correctos. Son instantáneas nuevas de miembros exactos ya publicados, no motores, firmware ni una ejecución regenerada. |

| Instantánea | Bytes | SHA-256 |
|---|---:|---|
| EMU-E04-CANDIDATE-EC7EA14-SNAPSHOT.zip | 51.200 | `d41dd1ebc64b9ce09d3bab3407e94f1ce81477fe0908df78e28f49c426d65bc1` |
| EMU-E04-FWI-4DB2DAE-EVIDENCE.zip | 11.698 | `3e67e6a70d78cfb1531860bf5685c8169493d3d79c6d97922380d5169fb82f1a` |

Los originales y las instantáneas están en custodias ya autorizadas. El índice privado del propietario permite resolver las ubicaciones; no crear enlaces públicos, no enviar credenciales ni resolver un binario por nombre sin verificar el pin. El registro de seis originales no cubre por sí solo todos los insumos de los nueve perfiles: coincide con las rutas nativas Felucca oficial y PCM24, pero no acredita depósito privado del FWSC V15, FWSC Tether ni de los cuatro motores WASM fijados. No promover esos perfiles a disponibilidad permanente hasta verificar procedencia, licencia y recuperación de cada entrada. No reconstruir un binario padre ni usar otro perfil como sustituto.

## Preflight del host

- Observado en Linux x86-64 de DOTJOS: Python 3.12.16; Node.js 24.24.0 admite las opciones requeridas por el carril WASM; Bubblewrap 0.12.0, `ip` y `prlimit` presentes. Python base sin módulo `websocket` (`websocket-client==1.9.0` en la revisión fijada). No se instaló nada.
- Sonda de red `bwrap --unshare-net --ro-bind / / /bin/true`: salida 1, `NETLINK_ROUTE: Operation not permitted`. No se ejecutó con red compartida ni se intentó ampliar privilegios. `systemctl is-system-running`: `offline`. El espacio de trabajo reanuda archivos dentro de este entorno, pero eso no prueba disponibilidad permanente, reinicio autónomo ni una autorización para un servicio. No se encontró un host persistente autorizado y apto en el inventario accesible. El worker de #233 acreditó ejecución de laboratorio, no servicio persistente disponible.
- Observado: 9 CPU accesibles, 9.967 MiB totales y unos 14,88 GB libres en ext4 durante el ensayo. No se acreditaron cuotas sostenidas o dedicadas. Los dos depósitos añaden 62.898 bytes por almacén; 7.840.390 bytes por réplica de este conjunto (sin ejecución ni temporales).
- Límites ya presentes en el candidato, no mediciones de capacidad: nativo, 1 GiB de espacio de direcciones, CPU 40 s, 64 MiB **por archivo**, aislamiento Bubblewrap; WASM, 8 GiB de espacio de direcciones, CPU 30 s, 4 MiB por archivo, timeout 40 s. Espacio de direcciones no es RSS; límite por archivo no es cuota de disco. Para la aceptación futura medir RSS/cgroup y bytes por intento; exigir volumen privado durable, política de retención con reserva de espacio y parada limpia antes de activar. No dar por cubiertos límites de ocupación agregada con el valor por archivo.
- Opción preferida: un Linux privado ya autorizado con volumen durable, dependencia fijada, namespace de red y filesystem verificados y carril de custodia separado. Coste incremental no verificado; gasto nuevo de E04 **0**. Alternativa VM privada no contratada ni cotizada, fuera del encargo. GitHub Actions histórico no es host de servicio; el modo manual delegado queda explícito mientras no haya host. No exponer RPC, instalar daemon, asociar runner privado a PR, activar cron/automatización ni cambiar permisos.

## Reproducción y regresión

Preparar raíces de solo lectura independientes desde ambos almacenes autorizados y extraer en directorios privados solamente las instantáneas verificadas. Usar ambos pines de manifiesto fijados aquí y el commit Git indicado; SHA del ZIP no sustituye los hashes de sus miembros.

```bash
python3 -B e04_preflight.py CENTRAL DROPBOX CANDIDATE FWI \
  --candidate-manifest-sha 9340d61031282c2480884fd4f7b6f02be6ef1a0e1650c5e37f0760e68576d573 \
  --fwi-manifest-sha c817acaec9af6815af0a4dc324f499c390dd38daa9a31f0a04c6fbc66311d2ee
python3 -B -m unittest -v test_e04_preflight.py
python3 -O -B -m unittest -v test_e04_preflight.py
```

**7/7 normal, 7/7 `-O`, más una relectura real PASS.** Negativos: réplica del mismo tamaño alterada, faltante, truncada, CRC ZIP y GZIP, manifiesto no fijado, miembro extra, rutas fuera de raíz y enlace. Salida JSON [e04-results.json](e04-results.json), sin ubicaciones privadas. La herramienta es solo de lectura: no descarga, extrae, inicia motores, inspecciona el servicio ni acepta recibos nuevos. Su resultado no autoriza un despacho.

**Puerta para Dirección/E05:** aportar host persistente existente autorizado y comprobar aislamiento real y límites; localizar y cotejar los insumos que falten antes de habilitar los perfiles afectados; recuperar los brutos FWI en el entorno privado de origen si aún existen, sin repetir la captura para reemplazarlos. E06 sigue bloqueada. Reversión: retirar solo esta rama documental/herramienta si se rechaza; no hay servicio que parar ni fuentes de custodia que borrar. Ninguna reconstrucción, fusión, permiso, automatización ni contratación.
