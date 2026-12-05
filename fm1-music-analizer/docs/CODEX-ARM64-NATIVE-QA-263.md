# CODEX-ARM64-NATIVE-QA-263 | Integridad técnica, no certificación física

05/12/2026 · Fase 16 · Auditoría en lectura. **PASS técnico acotado**, distinto de paridad o precisión musical.

## Qué ocurrió en ARM64

La [PR #119](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/119) sigue abierta, en borrador, sin fusionar. [CI ligera 47549500980](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47549500980) en el head `79a00cd9ffe4f2c6521ee43753aa540a8a339126`: verde, sin paquete. Absorbidos los cortes Dot 249–259. La [CI ARM64 47548986409](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47548986409) ejecutó el commit anterior `87c1f58b9a6d4b996ebb9d169cf27ec6e2dde73f` en runner Ubuntu ARM64 **nativo genérico**, no QEMU ni Raspberry Pi. El [registro](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47548986409/job/145764058995) registra **110 pruebas superadas, 1 omitida**, Basic Pitch 0.4.0, NumPy 1.26.4 y ONNX Runtime 1.32.0; seis WAV sintéticos con ONNX real. Instalación en línea `--no-deps`, `pip check` avisó que falta TensorFlow y no bloquea la ruta ONNX. [Artefacto 15944079837](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47548986409/artifacts/15944079837): diagnóstico, **no instalador v0.2.0**. No confundir versiones ORT con la 1.20.1 científica, ni ambas CPU con un ensayo de paridad.

## Reproducción independiente de Dot en x86-64

Se descargó el fuente del **head exacto** y se ejecutó su suite `test_rpi4_server.py` (SHA-256 `5bbaac4de05b3deff88539cbbdafde8b61ae8fbd88521ee6d0aece79a76f0454`): **8/8 PASS** en 1,101 s, incluidos sondeo de contadores cgroup, cancelación, finalización del trabajador y estados de modelo. Son pruebas unitarias; los contadores usados por su prueba tienen archivos simulados.

Se ejecutó `rpi4/run_engine.py` (SHA-256 `1bcfa1867ea1e99191ded41247b899bfa16876aab4e281bbc96a4671ccfcfab6`) con Basic Pitch ONNX 1.20.1, modelo `2c3c1d144bfa61ad236e92e169c13535c880469a12a047d4e73451f2c059a0ec`, Python 3.12 y NumPy 2.2.6. Entrada: 3 s, mono PCM16 a 22.050 Hz, cuatro tonos (40, 45, 48, 43), límites en segundos (.40,.78), (.95,1.30), (1.55,2.10), (2.25,2.65), envolvente lineal ataque 15 ms y liberación 30 ms, seno fundamental más segundo armónico a 0,25 de amplitud, amplitud global .24. WAV SHA-256 `8730323e2adcc7e0648c0a2090dc57a70d1ed30c409d4f4d19c2ac1ccc80ec5f`. No se suministró referencia a la ejecución.

La salida contiene 4 emisiones, ninguna cuarentena ni abstención MIDI. El ZIP pasó CRC y tiene exactamente los siete miembros esperados; la cuenta y hashes de WAV/modelo en el resumen coinciden con el informe. Modo del resumen `0600`. La ejecución informa **«Sin referencia: precisión no medida; selección automática bloqueada»**. Ejemplo histórico: ZIP `74fdda3a9aa5ec5ce5a30d677fadb6ff70ab9d2721b9a8311c82398631f87fc5`, resumen `70ecf1c585dab1f34e9590a035a70b580f11135bd41eea0455dc5be46e4592f2`. Estos archivos incluyen tiempos/mediciones, no se exige reproducir sus bytes. Latencia puntual 14,81 s, CPU compartida con otra prueba, no benchmark de rendimiento.

## Límites

No se instaló un paquete v0.2.0, ni se probó Raspberry Pi 4 física, Android, TLS LAN, configuración de red/AP, Dettato ARM64 o una instalación completa offline. La prueba de recurso diferencia métricas cgroup y RSS, no las valida sobre un servicio físico. Resultados musicales, selección y correctores siguen bloqueados; `confidence:null` / `BLOCKED_FOR_SELECTION`. No se modifican rama Codex, maestro, hardware ni PRACTICE. Rollback de auditoría: sin cambios de implementación.


## Publicación posterior de la candidata v0.2.0

Codex publicó la [candidata experimental v0.2.0](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47549846158/artifacts/15944962147), CI de empaquetado **SUCCESS**, snapshot interior `6a3d9f9554b7a77bd078006ba21ef0dfd997297a`. No es el artefacto diagnóstico del CI ARM64. Reconstruí de forma independiente el ZIP interior con la fuente fijada y el empaquetador original, sin descargar el envoltorio del artefacto: **323.347 bytes idénticos al SHA-256 esperado** `c6c3df505c1c8642c4d3ec63aaeaa4cce9d10ca812b8e9fbc5d470a160d6b16e`. Los 126 archivos del manifiesto coinciden en tamaño y SHA, y el CRC pasa. No incluye modelos, WAV, MIDI, wheels o maestro. Esto acredita integridad y reproducibilidad del empaquetado, **no instalación operativa offline ni rendimiento físico**; sigue necesitando el wheelhouse ARM64 y modelos autorizados. La PR sigue en borrador, head `26e7fb7`, [CI ligera 47550022341](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47550022341) en verde, con 260–261 sincronizados.
