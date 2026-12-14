# EMU-CJ-002 · FM1 Emulator / QA

Prueba FULL_SYSTEM en Linux x86_64, iniciada el 13 de diciembre de 2026 UTC. Base de trabajo [PR #226 en fa55d19](https://github.com/josxtm/FM1-USB-MULTIBOOT-/commit/fa55d195b9e7b4bd51504eeba82fe82732f6bc65), descendiente de `0b768cfb62995175b7b762fe6b4a0fe590039303`. Código ensayado en `4db1f2975894a23d0713d6ca6119122cd7b64345`. El controlador conserva el motor oficial como referencia.

## Procedencia y compilación

| Entrada | Bytes | SHA-256 |
|---|---:|---|
| [FM1-EMU v0.6.0 Linux x86_64, tar.gz](https://github.com/joakimeriksson/fm1-emu/releases/tag/v0.6.0) | 3039602 | `68ab90db2ed4aac39de8f97c48c934350a5c489c5ab50669d56b2aef26a2d5d0` |
| fm1-live oficial extraído | 5700184 | `dcd6016abb2c8166e919ff9b4742543f04b1df916c568b5fe80afdf1774302b6` |
| [V15 del SDK FM1 Open](https://github.com/m-vave/fm1_open/tree/4c7496daac04a95ff10d1afdcc8f9ead2dbabc41/sdk/firmware) | 699956 | `db1642b2b6fa5c2cccb11ffd13878068bb28601678d3644049f99dc40e7edb8a` |
| [Felucca 1.8.4](https://github.com/hugelton/Felucca/releases/tag/v1.8.4) | 610286 | `fdc33af18a8af69a5c4a490afe94e116a5b486608ebb0a17ecb6e539ee3c4ebe` |

La ruta del catálogo para V15 devolvió HTTP 403 en este entorno. Se leyó el blob `ce49cc1595b67347c68a3ac7463017f9fa8c19dd` del SDK del fabricante. Ambos FWSC coinciden con los SHA-256 completos fijados antes de la ejecución.

Rust 1.94.0 falló con E0658 en las guardas `if let` de fm1-core, líneas 3957 y 3959. Se resolvió con Rust y Cargo 1.100.0 sin modificar fm1-core. Entorno Debian 13, compilador C, pkg-config y bibliotecas de desarrollo ALSA, X11, XKB, Xcursor, Xrandr, Xi y Wayland en un directorio de usuario. Python 3.12.14. El [registro de compilación](build.log) incluye procedencia, error inicial, pruebas USB y compilación final.

## Diagnóstico de la regresión

El candidato inicial `7ad0060cf81273756eb3e47233de33882422a65549c39a6ff333dad7e85b88b5` con parche `4b080dcb5a7241aaf49ab0cb4e3b632a6ddfd0c8` falló en la comparación estricta PCM16. Oficial y legacy coincidían en los 429936 bytes. La traza tenía 436992 bytes, con 40 paquetes adicionales después del guardado. V15 también incluía 40 paquetes de más en ambas tomas.

En [shot de v0.6.0](https://github.com/joakimeriksson/fm1-emu/blob/6aa022580b3f264b58ff60a73896436c0775c5e8/crates/fm1-live/src/main.rs#L1147-L1165) el motor llama a `usb_audio_save` antes de los 40 ms de `run_tail`. El [parche](../../pcm24-v060.patch) cierra solo la traza al guardar y conserva su estado al reiniciar el controlador virtual. El bus y el decodificador s16 siguen funcionando. Se comparan archivos completos, sin recortar, rellenar ni aplicar tolerancia. El [verificador](../../verify_pcm24.py) comprueba además el resumen de cada guardado contra paquetes, vacíos, canales, tasa y muestras s16. En V15 el resumen legado cuenta cero muestras s16 aunque la traza contenga audio s24.

## Resultado del 14 de diciembre de 2026 UTC

**PASS_CAPTURE_AND_PCM16_PARITY** en dos rondas independientes finalizadas a las 00:00:02 y 00:00:12 UTC. Candidato Linux x86_64 de 5698464 bytes, SHA-256 `2abda55046f1eccc5d514b6123e9f5aed99fad9425213a96e98e6525dcf7e283`. Pruebas USB en Rust 5/5, pruebas Python de captura y aceptación 29/29 en modo normal y 29/29 con `-O`.

| Escenario a 44100 Hz estéreo | Paquetes | Tramas | Bytes PCM | Pico | RMS |
|---|---:|---:|---:|---:|---:|
| Felucca s16le oficial | 2436 | 107484 | 429936 | — | — |
| Felucca s16le candidato, legacy y traza | 2436 | 107484 | 429936 | — | — |
| V15 s24le con notas | 1863 | 82158 | 492948 | 853292 | 226678,879 |
| V15 s24le sin notas | 1863 | 82158 | 492948 | 0 | 0 |

- PCM16 oficial, legacy y traza idénticos mediante igualdad de bytes y `cmp`. SHA-256 común `db4abb81b2129ffef36b0391e3aa0a48132d3f411d25d1ccfd9b181db3eafa8d`.
- PCM24 activo `cd33b4ff4e585a172bd74d4793e24fcd22423a200d64c6b23cc7f44e8f073627`. El byte bajo fue distinto de cero en 124852 de 164316 muestras.
- PCM24 de control `fe571523f2e013ed3e49d56c4d16b03fd586e89acfe6391fc87ebe672cd86482`. Ninguna muestra distinta de cero.
- Ambos ensayos devolvieron los mismos PCM completos. Se releyeron las tres trazas, los PCM y los WAV, se recalcularon pico y RMS y se verificaron de nuevo los SHA-256 de las cuatro entradas. Cero paquetes vacíos y cero underruns declarados en los cuatro escenarios.

El [recibo común](acceptance.json) sustituye los identificadores locales de red por la comprobación de cambio de namespace. El [extracto de logs](acceptance.log) conserva el fallo inicial, los resúmenes de los doce procesos y las huellas de los logs completos de las dos rondas aprobadas. Las rutas de salida cambian entre rondas y figuran normalizadas en el extracto. Se excluyen payloads, capturas, binarios y rutas privadas de GitHub.

## Repetición

Desde headless, con entradas verificadas por separado, definir rutas absolutas para UPSTREAM, OUT, RUN, OFFICIAL, V15 y FELUCCA. OUT y RUN deben ser nuevos. Aprovisionar las dependencias antes del ensayo.

```bash
rustup toolchain install 1.100.0 --profile minimal
git clone --branch v0.6.0 --depth 1 https://github.com/joakimeriksson/fm1-emu.git "$UPSTREAM"
(cd "$UPSTREAM" && cargo +1.100.0 fetch --locked --target x86_64-unknown-linux-gnu)
bash build_pcm24.sh "$UPSTREAM" "$OUT" 1.100.0
(cd "$OUT" && sha256sum -c SHA256SUMS && cat provenance.txt usb-tests.log SHA256SUMS)
python3 -m unittest -v test_pcm_capture test_verify_pcm24
python3 -O -m unittest -q test_pcm_capture test_verify_pcm24
```

Revisar procedencia, logs y SHA local. Fijar REVIEWED_SHA al digest revisado del candidato a probar. La compilación offline usa Cargo.lock. El estado BUILT_NOT_FIRMWARE_VALIDATED corresponde a la fase de compilación y se conserva separado del recibo de aceptación.

```bash
python3 verify_pcm24.py --root "$RUN" --candidate "$OUT/fm1-live-pcm24" \
  --candidate-sha "$REVIEWED_SHA" --official "$OFFICIAL" --v15 "$V15" --felucca "$FELUCCA"
cmp "$RUN/official16/legacy.raw" "$RUN/candidate16/legacy.raw"
cmp "$RUN/candidate16/legacy.raw" "$RUN/pcm16/usb.pcm"
```

Cuatro procesos por ronda, 2800 ms emulados por proceso, límite individual de 30 s y global de 150 s. Note On/Off para 60, velocidad inicial 100, a 1000/1600 ms por MIDI interno y 2000/2400 ms por USB virtual. En el control se dejan ambas variables de eventos definidas y vacías para suprimir también las notas automáticas. Red privada con solo loopback y sin rutas principales, sin dispositivos físicos de audio ni USB visibles, MIDI del host desactivado.

## Límites y seguimiento

Se mide la energía global de la captura USB IN. La actividad del byte bajo no acredita resolución efectiva. No se certifican continuidad temporal del bus, fidelidad física, causalidad por nota, USB OUT de audio, aislamiento multiusuario ni reproducibilidad binaria en otros entornos. La traza cubre los paquetes recibidos hasta el guardado. El parche sigue siendo optativo y el SHA del candidato no se incorpora al controlador oficial.

[Directiva de archivo](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/11d3ecb6d285c854a27979e99fe929cd6a28c0ad/FM1-CENTRAL-ARCHIVE.md) aplicada por separado de la aprobación. La evidencia de ejecución corresponde a emulator-qa. Sin nuevo lote didáctico ni cambio de destinos CONTRACT v2. Antes de integrar, revisar el candidato y repetir en el entorno de destino con la misma referencia.
