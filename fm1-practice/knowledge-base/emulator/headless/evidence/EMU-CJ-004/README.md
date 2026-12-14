# EMU-CJ-004 · Integración HEADLESS nativa y WASM

**PASS local · 14 de diciembre de 2026 UTC · Emulator/QA**. [Directiva EMU-SYNC-004](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/226#issuecomment-7683730644). Código de ejecución `dc36894db296fd833c2c8c4cca5ec7a3cc9b73a1`, auditoría `a9a717916890fe78090e7c8684514cf5cda40643`. Candidato pendiente de revisión, sin fusión.

- Base [#229](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/229) `36ce168056372541a617f70a419a45ee482d95ec`. Conserva los cinco perfiles FULL_SYSTEM, el motor oficial de referencia, el candidato PCM24, las validaciones y la relectura nativa.
- De [#228](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/228) `f6206a2383f9b042a4225630367489bd4bfbf1a0` se incorporaron cinco archivos intactos, incluidos [lab_wasm.py](../../lab_wasm.py) y [wasm_worker.mjs](../../wasm_worker.mjs). Ambas ramas partieron de `de12679d67887b9d8a805f163d16b93bd5c0af0a`.
- Tras la [entrega de DOTJAV](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/226#issuecomment-7683819294), se incorporó el delta de cinco archivos de [#232](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/232) `2cc4f705960f602589aa50e7ac09d802828c5a1f`, incluido [el relector independiente](../../lab_wasm_verify.py). Se compararon los diez archivos byte a byte con sus revisiones.
- [Perfiles y pines](profiles.json) · [SHA-256 de los recibos y resultados](results.json) · [Registro de pruebas](tests.log) · [Sumas de verificación](SHA256SUMS). Los nueve perfiles son combinaciones de motor, objeto y modo. Varios comparten firmware.

## Resultados

| Prueba | Referencia normal y -O | Integración normal y -O |
|---|---|---|
| Regresión de #229 | 74/74 en cada modo | 74/74 PASS |
| Regresión de #228 | 61/61 en cada modo | 65/65 PASS |
| Regresión con relector de #232 | 76/76 en cada modo | 80/80 PASS |
| Cruces de contrato, aprobación y CLI | Sin equivalente | 7/7 PASS |

Se ejecutaron las revisiones fijadas por separado y los mismos grupos de módulos sobre el código integrado. Las dos baterías WASM recogen cuatro pruebas adicionales de `test_verify_pcm24.py` presentes en #229. Comparten pruebas entre sí y con la nativa. Los recuentos no se suman. El primer intento de extraer las referencias desde un subdirectorio dejó vacíos los directorios de prueba. Se corrigió la extracción desde la raíz de Git y se repitieron los grupos completos.

### Ejecuciones con entradas reales

Se usaron directorios nuevos en cada ejecución y modo. Los dos [resultados de convergencia](results.json) fueron byte-idénticos, SHA-256 `9b99da75a5996f25e7fdf6347af47b902c807f47e09149be296d052e3acccb4b`.

| Control | Resultado por modo | SHA-256 del informe generado |
|---|---|---|
| [Nativo](../EMU-CJ-003/results.json) | 14/14 PASS, incluidos los 14 hashes de recibo de #229 | `648468c06dba0023b2fedf77d9ca3c6f3b408a239c67cf1c9d44bb4b34b80b95` |
| [Aceptación WASM](../../emu-djav-003-evidence.json) | 4/4 PASS, 39 capturas y sus pares LCD/audio contrastados | `96005b5153ddb591861172342c12875b1f20a2ce94148f465a39e4f3f9dba50f` |
| [Matriz de relectura WASM](../../emu-djav-004-matrix.json) | 4/4 PASS, 20 capturas releídas y cuatro recibos activos contrastados con pines de #232 | `d7d80a1d92f8787869c3f20fb28feef84d9533847e16bc8275f4d3866d7dbcfd` |

Las huellas de esta tabla corresponden a los informes generados por las herramientas. Los documentos históricos enlazados incluyen metadatos adicionales. La comprobación coteja el objeto `dispatch` de #229, los resultados y registros de flash de #228 y el campo `matrix_source_sha256` de #232.

**Nativo.** Felucca 1.8.4 produjo PCM16 idéntico byte a byte en el oficial, la salida legacy del candidato y la traza. En V15 PCM24 el pico con notas fue 853292 y el RMS 226678,88. El control sin notas dio cero en ambos. Se reprodujeron los hashes de #227. Se contrastaron LCD, tap DAC, MIDI USB virtual de ida y vuelta, panel y las consultas fijas de Felucca y Tether según perfil. En Tether el LCD local cambió con panel en modo autónomo y se mantuvo estable tras HELLO, como en [#229](../EMU-CJ-003/README.md).

**WASM.** El tap estéreo f32le es una señal digital a 44,1 kHz. Las cifras siguientes corresponden al ensayo de notas de #228, con 115200 bytes RGB565LE por LCD. En los cuatro perfiles hubo efecto de Note Off frente a nota sostenida, respuesta de tecla, cambios de pantalla con botón y encoder y restauración en memoria de flash en una instancia nueva. Los tres controles simultáneos de cada grupo conservaron sus hashes.

| Perfil | Modo | Frames | Pico en reposo | Pico MIDI |
|---|---|---:|---:|---:|
| workbench-v14 | HOST_WASM | 145536 | 0 | 0,225295 |
| sloop-wasm | HOST_WASM | 145536 | 0 | 0,427246 |
| felucca-wasm | HOST_WASM | 145536 | 0 | 0,496490 |
| pocket-v15 | FULL_SYSTEM_WASM | 138496 | 0,000031 | 0,102631 |

**CLI y negativos.** Además de las baterías, se capturaron por CLI los cuatro estímulos activos de #232 y `native-pcm24-v15 --full`. Sus cinco recibos coincidieron byte por byte con los de referencia. La CLI releyó los 14 escenarios nativos y los cuatro casos WASM activos. Rechazó un perfil cambiado en copia de recibo nativo, un LCD alterado y un pin falso en cada perfil WASM. La matriz rechazó el kit corrupto del mismo tamaño y el evento SysEx. Sin kit requerido devolvió NOT_EXECUTED sin crear directorio. Se comprobó también el rechazo explícito si falta el módulo de relectura.

## Uso interno

El [contrato](../../lab_contract.py) conserva `fm1.emulator.test/v1`. Planificar deja las capacidades en NOT_EXECUTED. El [dispatcher](../../lab_dispatch.py) selecciona el modo tras comprobar la identidad exacta, sin sustitución automática. Usar solicitudes externas al directorio de salida y solo entradas autorizadas. Cada captura necesita una raíz nueva y `--trusted-lab`, indicador declarativo de entorno privado. No concede permisos.

| Ruta | Entradas de captura | Relectura satisfactoria |
|---|---|---|
| FULL_SYSTEM | `--engine` y `--firmware`. Admite `full_example` y `--full` | CAPTURE_VERIFIED tras comprobar solicitud, manifiesto, aislamiento, ficheros, señales y recibo |
| HOST_WASM | `--engine` y `--kit` DJ001 r1. La aplicación es el sujeto | RECEIPT_VERIFIED |
| FULL_SYSTEM_WASM | `--engine` Pocket y `--firmware` V15 | RECEIPT_VERIFIED |

En los tres modos la captura verificada devuelve CAPTURE_VERIFIED. Usar `--verify-only` sin motor, firmware ni kit. Solo WASM admite `--receipt-sha256` en la relectura. Un pin independiente produce PIN_MATCHED_NOT_SIGNED. Sin él se informa UNANCHORED_LOCAL_INTEGRITY. Se revalidan los bytes de LCD y audio disponibles. La flash solo conserva metadatos, y el registro de eventos acredita despacho. No hay firma ni nueva ejecución en esta operación. ERROR y NOT_EXECUTED salen con código 2.

Solo WASM admite eventos directos de panel. Los índices admitidos son 0–13 para botón, 0–26 para tecla y 0–6 para encoder, con estado booleano o delta entero no nulo entre −32 y 32. Rigen orden temporal y máximo de 64 eventos. WASM rechaza el campo `transport`, USB y SysEx. El nativo conserva los estímulos de panel fijos, la ventana USB, cuotas con sondas y exigencias de MIDI bidireccional.

## Reproducción

Linux x86_64, Python 3.12.14, Node 24.22.3, util-linux y [dependencias nativas](../EMU-CJ-003/README.md). Workbench compilado desde `m-vave/fm1_open@4c7496daac04a95ff10d1afdcc8f9ead2dbabc41` con WASI SDK 27. SLOOP y Felucca proceden de la revisión `bbfd8e5b3bfc452520f61afb0d94e2fdfe93fd9d` y Pocket de `70dde7fde2e4567808fb1f4e4a4aecbed6b9f5c4`. Los cuatro SHA-256 coincidieron con #228.

La descarga binaria directa del kit recibió HTTP 403. El conector privado permitió recuperar el manifiesto y los doce miembros de texto. Se reconstruyó localmente el contenedor ZIP con los bytes verificados y fecha fija 2026-12-13 UTC. Antes de usarlo se exigieron 20146 bytes, CRC de 13/13 entradas, SHA-256 de 12/12 miembros, hash de contenido de Dropbox y SHA-256 exacto del archivo `73f9b1ed91a4ce65b159c7293562f3332fbc28563c0a5d28fb17c362737879f1`. El adaptador original volvió a comprobar el ZIP y el módulo. Esta recuperación local no acredita una nueva lectura binaria de las dos copias privadas. La custodia sigue en el carril DOTJOS.

Ejecutar en Bash desde `headless`, con las variables de entrada apuntando a archivos locales verificados, dependencias Python disponibles y `OUT` en almacenamiento privado nuevo. Conservar la solicitud original para releer WASM. En un fallo, revisar el perfil y las entradas, conservar la evidencia privada y usar otra raíz.

```bash
set -eu
sha256sum -c evidence/EMU-CJ-004/SHA256SUMS
python3 -B lab_contract.py profiles
common=(test_lab_contract test_lab_dispatch test_acquire test_pcm_capture test_verify_pcm24)
wasm=(--kit "$KIT" --v15 "$V15" --workbench-v14 "$WORKBENCH" --sloop-wasm "$SLOOP" --felucca-wasm "$FELUCCA_WASM" --pocket-v15 "$POCKET")
parent=$(readlink /proc/self/ns/net)
for opt in '' '-O'; do
  dir="$OUT/run$opt"
  mkdir -p "$dir"
  python3 -B $opt -m unittest -q "${common[@]}" test_native_profiles
  python3 -B $opt -m unittest -q "${common[@]}" test_wasm_integration
  python3 -B $opt -m unittest -q "${common[@]}" test_wasm_integration test_lab_wasm_verify
  python3 -B $opt -m unittest -q test_convergence
  python3 -B $opt verify_dispatch.py --root "$dir/native" --trusted-lab \
    --official "$OFFICIAL" --candidate "$CANDIDATE" --v15 "$V15" --felucca "$FELUCCA" --tether "$TETHER"
  python3 -B $opt verify_dispatch.py --root "$dir/native" --verify-only
  unshare -Urn python3 -B $opt test_wasm_integration.py --root "$dir/wasm" "${wasm[@]}"
  unshare -Urn python3 -B $opt wasm_verify_matrix.py --root "$dir/matrix" --parent-network-ns "$parent" "${wasm[@]}"
  python3 -B $opt verify_convergence.py --native "$dir/native" --wasm "$dir/wasm" --matrix "$dir/matrix" > "$dir/results.json"
  cmp evidence/EMU-CJ-004/results.json "$dir/results.json"
done
```

**NOT_EXECUTED** · Hardware, BLE, Wi-Fi, bus USB en WASM, servicio compartido, workflows y nueva certificación multiusuario. La prueba WASM observó solo loopback sin rutas útiles en el espacio de red aislado y denegación de acceso a un archivo de control vecino. No se repitió la campaña independiente de aislamiento nativo de #229. Sin cambios de firmware, permisos, catálogo ni publicación de binarios, rutas privadas, capturas o instantáneas.
