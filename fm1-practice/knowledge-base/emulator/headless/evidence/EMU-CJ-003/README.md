# EMU-CJ-003 · Integración nativa HEADLESS

14 de diciembre de 2026 UTC · módulo `emulator-qa` · modo FULL_SYSTEM en Linux x86_64. Se validó la ejecución local por solicitud para módulos autorizados en un laboratorio confiable de un usuario. El llamante debe gestionar su autorización. No hay un servicio abierto ni se otorgan permisos a otros módulos.

## Resultado · PASS en laboratorio

Código probado en `99a8c0884bac492a1ff44e2c276882655cd6a6a5`. El [informe JSON](results.json) recoge las cinco identidades de entrada, las huellas de solicitudes, recibos, manifiestos, logs y artefactos, los resultados por perfil y las dos cohortes. El [log de pruebas](tests.log) conserva los casos, controles negativos y regresiones. Sin binarios, FWSC, rutas privadas ni capturas en GitHub.

- Pasaron 74 pruebas de Python en modo normal y 74 con `-O`. Las dos rondas finales de 14 escenarios devolvieron los mismos 14 recibos byte a byte. Se verificaron de nuevo sin ejecutar el motor. Se rechazaron siete alteraciones sobre copias de una ejecución PCM24. El ejemplo CLI completo de V15 reprodujo el recibo de la API.
- En la regresión de #227, el PCM16 de Felucca coincidió íntegramente entre oficial, legacy del candidato y traza. Se compararon 429936 bytes en cada archivo. V15 produjo 492948 bytes s24le por toma. Con notas se midieron pico 853292 y RMS 226678,879. Sin notas, ambos fueron cero. Los tres SHA-256 coincidieron con los de #227 tanto por dispatcher como en dos repeticiones del verificador independiente. Los escenarios completos incluyen controles adicionales y se comparan por separado.
- MIDI virtual contrastado contra paquetes OUT aceptados y eventos IN del panel, sin atribuirles un eco de la nota enviada. Se observaron ED_DESC de Felucca de 20 bytes y HELLO de Tether de 25 bytes, ambos exactos. El LCD final de Felucca y V15 cambió respecto al control sin panel y coincidió entre motores. El tap del DAC de V15 también coincidió entre motores.
- La primera matriz falló al exigir un cambio de LCD a Tether tras HELLO. En modo vinculado el host gestiona la pantalla. La matriz final conserva el resultado sin cambio y valida por MIDI la tecla 21, GLO y un paso del encoder SELECT. Dos casos adicionales en modo autónomo verifican el cambio de LCD y el mapeo MIDI de ese modo.
- El [worker](../../lab_native.py) monta entradas y código en solo lectura, con dispositivo virtual mínimo, red propia y límites de proceso. Sin fallback. Bubblewrap ya activa loopback y el intento redundante de activarlo devolvía EPERM. La sonda ahora comprueba su estado primero y conserva las pruebas de conectividad y rutas.
- [Control RPC](../../verify_isolation.py) adaptado de [EMU-DJOS-002](https://github.com/josxtm/FM1-USB-MULTIBOOT-/commit/3b000b3fa515445b11aaa000881758abbde8add3) para el oficial con Felucca. Dos cohortes de cuatro sesiones, cuatro namespaces de red y cuatro inodos de flash por cohorte, 24 conexiones cruzadas rechazadas, 40 rutas ajenas invisibles y ocho salidas limpias. Solo cambiaron los LCD de las instancias 2 y 0 respectivamente. El dispatcher de capturas no abre RPC.

## Selección explícita

| Perfil | Motor y firmware | Audio | LCD y controles | SysEx de lectura |
|---|---|---|---|---|
| `native-felucca-184` | Oficial · Felucca 1.8.4 | USB s16le | PPM, panel y USB MIDI | ED_DESC |
| `native-pcm24-felucca-184` | Candidato · Felucca 1.8.4 | USB s16le, traza y legacy | PPM, panel y USB MIDI | ED_DESC |
| `native-v15` | Oficial · V15 | Tap DAC s16le | PPM, RGB565 derivado, panel y USB MIDI | Sin consulta validada |
| `native-pcm24-v15` | Candidato · V15 | USB s24le y tap DAC s16le | PPM, RGB565 derivado, panel y USB MIDI | Sin consulta validada |
| `native-tether-12` | Oficial · Tether 1.2 | USB s16le | PPM, panel y USB MIDI | HELLO |

El [contrato](../../lab_contract.py) fija los dos SHA-256 por perfil. El motor oficial sigue siendo la referencia manual. La selección de un perfil para un binario distinto falla antes de lanzarlo. Sin sustitución automática. Los adaptadores WASM siguen en NOT_EXECUTED.

## Uso interno desde headless

Usar Python 3.11 o posterior con `/usr/bin/python3`, Bubblewrap, iproute2, prlimit y namespaces de usuario, PID, montaje y red disponibles. Se probaron Debian 13, Python 3.12.14 en el lanzador y 3.13.5 dentro del entorno aislado. Usar almacenamiento privado, entradas autorizadas ya verificadas y una ruta RUN nueva por ejecución.

```bash
python3 lab_contract.py profiles
python3 lab_contract.py example native-pcm24-v15 --full > request.json
python3 lab_contract.py plan request.json
python3 lab_dispatch.py request.json --root "$RUN" --engine "$CANDIDATE" --firmware "$V15" --trusted-lab
python3 lab_dispatch.py request.json --root "$RUN" --verify-only
```

La opción `--full` prepara el conjunto completo de pruebas del perfil. Sin ella se solicita una sola captura. Para una petición propia, partir del ejemplo y seleccionar capacidades en la lista del perfil. Cada evento Note On/Off sin transporte entra por el MIDI interno emulado. Con `"transport": "usb"` exige una capacidad de envío MIDI y tiempo anterior a los últimos 40 ms. La opción bidireccional requiere panel virtual y notas USB explícitas. Las únicas consultas SysEx son las dos fijas de la tabla. No se aceptan comandos crudos.

El [dispatcher](../../lab_dispatch.py) devuelve JSON y código 0 solo para CAPTURE_VERIFIED. NOT_EXECUTED identifica falta de adaptador, entradas o autorización declarativa. ERROR identifica una petición rechazada o ejecución fallida. Tras crear RUN se conservan request.json, receipt.json y los archivos de run/. La relectura requiere la petición de confianza original. Recalcula hashes del manifiesto, comprueba los artefactos y reconstruye el recibo sin ejecutar el motor. Los hashes permiten detectar discrepancias locales. Los recibos carecen de firma de autoridad.

## Reproducción del protocolo

Preparar las rutas de ambos motores y de los tres FWSC. Para pruebas RPC instalar `requirements.txt` en DEPS, un directorio dedicado a websocket-client 1.9.0. El dispatcher de capturas utiliza la biblioteca estándar.

```bash
PYTHONPATH="$DEPS" python3 -m unittest -v test_lab_contract test_lab_dispatch test_native_profiles test_pcm_capture test_verify_pcm24 test_acquire
python3 verify_dispatch.py --root "$SUITE" --official "$OFFICIAL" --candidate "$CANDIDATE" \
  --felucca "$FELUCCA" --v15 "$V15" --tether "$TETHER" --trusted-lab
python3 verify_dispatch.py --root "$SUITE" --verify-only
python3 verify_pcm24.py --root "$REGRESSION" --candidate "$CANDIDATE" \
  --candidate-sha 2abda55046f1eccc5d514b6123e9f5aed99fad9425213a96e98e6525dcf7e283 \
  --official "$OFFICIAL" --v15 "$V15" --felucca "$FELUCCA"
python3 verify_isolation.py --root "$COHORT" --engine "$OFFICIAL" \
  --firmware "$FELUCCA" --deps "$DEPS" --treatment 2
```

Repetir las suites con `python3 -O` y raíces nuevas. Para la segunda cohorte cambiar el tratamiento a 0 y usar otra raíz.

## Fuentes y límites

Base [#226](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/226) `de12679d67887b9d8a805f163d16b93bd5c0af0a`. Parche, script de compilación y verificador tomados de [#227](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/227) `a6fe2754533471ecc95afaf357eb27645cbbb367`. Se verificaron CRC, manifiesto de 14 archivos y SHA del ZIP de EMU-CJ-002 `6263d08253cf3b8c8c1817a54c3b9894a9d253a5a43ceaac8ae96519b47f5ea3` de la ejecución anterior. El candidato local coincidió byte a byte con la entrada del ZIP. Se reutilizó sin recompilar. Motor original de [v0.6.0](https://github.com/joakimeriksson/fm1-emu/releases/tag/v0.6.0), [Felucca](https://github.com/hugelton/Felucca/releases/tag/v1.8.4), [V15](https://github.com/m-vave/fm1_open/tree/4c7496daac04a95ff10d1afdcc8f9ead2dbabc41/sdk/firmware) y [Tether 1.2 y protocolo](https://github.com/utopick/fm1-pocket/blob/70dde7fde2e4567808fb1f4e4a4aecbed6b9f5c4/pocket/firmware/PROTOCOL.md) en pocket/vendor/tether.fwsc.

El LCD P6 es de 240 × 240. RGB565 se deriva del PPM. El tap del DAC emulado a 44118 Hz es distinto de USB IN estéreo a 44100 Hz. La traza cubre únicamente los paquetes recibidos hasta el guardado. No se certifican continuidad de bus, resolución efectiva, audio USB OUT, fidelidad física, BLE, Wi-Fi, funcionamiento musical general, seguridad multiusuario ni despliegue permanente. Las pruebas usan insumos conocidos y el indicador --trusted-lab no autentica al llamante. Sin cambios de firmware, controlador oficial, workflows, permisos o destinos CONTRACT v2. La evidencia es específica del módulo y no genera un lote didáctico.
