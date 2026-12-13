# EMU-DJOS-002 · Recuperación privada y aislamiento de archivos headless

**Dictamen:** PASS para transferencia/reconstrucción de dos originales y aislamiento del sistema de archivos en el laboratorio; PARTIAL para disponibilidad transversal y aislamiento integral. Sin activación, fusión, hardware, GUI, ni PCM24.

## Referencias fijadas

- [#224](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/224), `6cdad6013b69642c79e58608fccbe1c002c67357`: alta documental y alcance del ID existente `emulator-qa`; no crea servicio, destino o permisos.
- [#225](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/225), `36461a38899ccf459c6fcff23960fb90d325f989`: evidencia DOTJAV de backends WASM/sistema completo y kit privado; no se atribuyen sus pruebas a este informe.
- [#226](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/226), `0b768cfb62995175b7b762fe6b4a0fe590039303`: controlador que se reutiliza sin modificarlo. Los blobs de `fm1_lab.py`, `coldstart.py`, `managed_lab.py` y `netguard.py` coinciden con la revisión. Los archivos PCM24 heredados del padre no son parte del cambio.

## Adquisición y contrato de recuperación

Desde un hilo con acceso legítimo a Dropbox y un worker cloud autorizado, listar **EMULATOR LAB** y recuperar los originales en **01-MOTORES** y **02-FIRMWARES**. Resolver por nombre, solicitar al conector URLs temporales nuevas, y transferir directamente a una carpeta privada nueva; no guardar URLs ni credenciales en Git, logs o manifiestos y nunca publicar los binarios. La autoridad es el conector del hilo, no una copia del filesystem de otro hilo. Verificar los bytes transferidos antes de ejecutar; el digest Dropbox (hash por bloques) no sustituye al SHA-256 del archivo.

| Original | Bytes leídos | SHA-256 |
|---|---:|---|
| fm1-emu-0.6.0-linux-x86_64.tar.gz | 3.039.602 | `68ab90db2ed4aac39de8f97c48c934350a5c489c5ab50669d56b2aef26a2d5d0` |
| felucca-1.8.4.fwsc | 610.286 | `fdc33af18a8af69a5c4a490afe94e116a5b486608ebb0a17ecb6e539ee3c4ebe` |

Readback de Dropbox acreditado: tamaño, SHA-256 y hash por bloques coinciden; `gzip -t` y listado TAR PASS; se verificaron los hashes de los ejecutables permitidos y `fm1-live --version` devuelve v0.6.0, `6aa022580`. El FWSC conserva bytes y arrancó; no se atribuye al FWSC un CRC ZIP ni certificación física. Fuente publicada: [motor](https://github.com/joakimeriksson/fm1-emu/releases/tag/v0.6.0) y [firmware](https://github.com/hugelton/Felucca/releases/tag/v1.8.4). MIT del motor no extiende derechos sobre firmware. **VALIDATED_SINGLE** en Dropbox para estas dos entradas: nube de ejecución es temporal, no réplica de custodia. No se crea una segunda copia permanente ni se cambia el índice privado sin una entrada canónica comprobada. Una segunda ejecución, desde otro contexto autorizado en la misma nube, obtuvo enlaces nuevos del conector y releyó ambos originales en memoria sin reutilizar el filesystem del primero: 2/2 tamaños y SHA-256, CRC gzip PASS. No acredita acceso desde otras cuentas ni permisos que no existan. La búsqueda exacta en el índice privado consultado no devolvió entradas para estos originales ni el kit.

Runbook desde este directorio, con `A` y `F` apuntando a los archivos verificados, y `DEPS` a un directorio dedicado con `websocket-client==1.9.0`:

```sh
export PYTHONPATH="$DEPS"
python coldstart.py --root /ruta/nueva/cold-01 --archive "$A" --firmware "$F"
python netguard.py --probe
# Solo laboratorio de filesystem en host de confianza; no equivale a netguard.
python isolation_djos.py --root /ruta/nueva/fs-01 --archive "$A" --firmware "$F" --deps "$DEPS"
python isolation_djos.py --root /ruta/nueva/fs-02 --archive "$A" --firmware "$F" --deps "$DEPS" --treatment 0
```

Cold start validado en dos raíces nuevas, sin descargar desde el motor: mismo hash RGB565 derivado `8acaad2f85660a016f49010c5b433050cd881181360e373b0538b38fca6022c1`; evidencia SysEx/USB **emulados** y 324.060 bytes en el control preexistente. Ocho pruebas de adquisición PASS; variante FWSC de igual tamaño con un byte distinto rechazada antes de iniciar sesiones. No confundir reinicio en raíz nueva con reanudar estado de usuario. Para fallos, conservar el original intacto, descargar de nuevo en carpeta nueva y repetir validación; nunca reemplazar silenciosamente el cache dañado.

## Aislamiento

`isolation_djos.py` reutiliza `Session` y `prepare`. Ejecuta cuatro procesos bajo montajes separados de bubblewrap, PID separado, `/tmp` propio, sin home ni USB/audio físico montados. Monta código, dependencias e inputs solo lectura y solo el directorio de trabajo correspondiente en escritura. Falla si las pruebas o el montaje no se completan; no degrada a proceso plano. La prueba intenta abrir tres marcadores ajenos y los dos originales desde cada worker, comprueba los montajes de solo lectura y exige cuatro flash de 1 MiB con inodos distintos. No se exige que hashes de una flash inicial vacía sean distintos. Mediante barrera, todas las sesiones se solapan y se rota la única intervención GLO entre dos cohortes. Dos cohortes 4/4 PASS, 40 accesos ajenos denegados, 16 aperturas de escritura rechazadas y dos cambios LCD limitados a la instancia intervenida, sin cambios en los originales. Las flash finales iguales no prueban persistencia de un preset. Véase [evidencia agregada](EMU-DJOS-002-EVIDENCE.json).

**Red:** `netguard.py --probe` no pudo configurar loopback en su namespace: `Cannot open netlink socket: Operation not permitted`, exit 1. Los ensayos de filesystem usaron RPC loopback compartido y no certifican aislamiento de red, red externa inaccesible ni tenancy. No desplegar un servicio ni ejecutar firmwares no confiables en ese carril. Requiere un runner autorizado que permita namespace por sesión, y repetir el mismo ensayo bajo FS + red simultáneamente antes de declarar integración.

## Kit DOTJAV, transferencia y rollback

El ZIP original `FM1-EMULATOR-LAB-EMU-DJ-001-r1.zip` (20.146 B, SHA-256 declarado `73f9b1ed91a4ce65b159c7293562f3332fbc28563c0a5d28fb17c362737879f1`) no apareció con coincidencia exacta en Dropbox ni Biblioteca; #225 informa de una entrega privada, no da acceso a sus bytes. Puerta de cierre: depósito privado autorizado por DOTJAV/Almacén, readback, tamaño, SHA-256, CRC y registro canónico. No reconstruirlo ni sustituirlo por los dos binarios.

Publicar exclusivamente código, pruebas e indicadores agregados. Reutilización por otros hilos: mismo procedimiento bajo su autorización, workspace nuevo, adquisición separada de ejecución. Sin tarea programada nueva ni garantía de disponibilidad continua de Dropbox o sus credenciales. Para rollback, no adoptar el wrapper y conservar #226 y los originales intactos; no modificar ramas ajenas.
