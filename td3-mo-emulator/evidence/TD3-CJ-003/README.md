# TD3-CJ-003 · Validación final de RC1

**PASS en el alcance virtual.** Se ejecutó el [procedimiento consolidado](../../tools/validate_rc.sh) sin modificarlo. Terminó con código 0 y verificó las sesiones históricas, el escenario lógico y la pista con banco. No fue necesario modificar el emulador, los tests ni los criterios de aceptación.

| Modo | Descubiertas | PASS | FAIL / ERROR | SKIP | Tiempo de la suite |
|---|---:|---:|---:|---:|---:|
| [Python normal](normal.log) | 132 | 132 | 0 | 0 | 20,636 s |
| [Python optimizado](optimized.log) | 132 | 132 | 0 | 0 | 27,602 s |

Se cotejaron los nombres de las 132 pruebas por modo con [INT-005](../TD3-RC1-INT-005/normal.log). Pasaron las once que antes requerían el ejecutable, ocho de Acid303Tests y tres de ReleaseCandidateTests. Las verificaciones posteriores del banco y la pista se contabilizan aparte.

## Procedencia

- [Registro de ejecución](validation.log) del 14 de diciembre de 2026 a las 23:12:38 UTC, rama `feat/td3-mo-codexjos-final` creada desde la [PR #253](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/253). La revisión probada fue `39652299480b777ae4f434782d6b01502ee2d37d`, árbol Git de `td3-mo-emulator/` en `89283a6bbc970f66599300201b66ebfb523eb125`. Esta PR añade las evidencias después del ensayo.
- Debian 13 x86-64, Python 3.12.14, Git 2.56.1 y GNU g++ 14.2.0, C++17 con `-O3`. [Entradas del laboratorio](inputs.sha256) y [huellas del build](build.sha256). El tiempo de [tbtest time](time.log) varía según la carga. [tbtest df](df.log) registró picos finitos en las tres posiciones de muffler.
- [Acid-303 de sd88me](https://github.com/sd88me/mpc-vst-acid303/tree/a4b6d227000abaac707228fcf0f5f448b2519a92) en `a4b6d227000abaac707228fcf0f5f448b2519a92`. Se recompiló desde el checkout limpio tras cotejar los nueve blobs del [manifiesto](../../tools/acid303-manifest.json). [SHA-256 de las fuentes y avisos](acid303.sha256). El SHA-256 de `native_voice` coincidió con el pin de TD3-CJ-001, `25e4c3f2ebcf6bd4cfb7e9f4c215e1f5f61612bb22b7efc77e51f68b782bebd0`.
- LINK en `0f46056aa9df9de41c968295cf115b80001d48a5` y contrato FM1 en `ec7ea14f3c18e4c8ec4b75cd1da2f06454b3bbee`. Se extrajeron de objetos Git locales y se verificaron antes de cargarlos. [Huellas de dependencias, ejecutables, sesiones e interop](sessions.sha256).
- Se conservan las [atribuciones de Acid-303 y Lemus bajo AGPL-3.0 y de TD-3 Commander bajo MIT](../../UPSTREAM-AUDIT.md). Los ejecutables, las copias de las dependencias y el banco de prueba permanecen en el entorno local.

## Banco SysEx → panel → secuenciador → Acid-303 → WAV

El [ensayo oficial](../../tools/check_rc1_track.py) escribió dos patrones mediante SysEx virtual, restauró la instantánea, normalizó los datos con Commander y programó la pista en el panel. El reloj interno y el reloj MIDI USB lógico de 24 PPQ generaron la misma traza y el mismo audio. Los directorios nativos de ambos modos de Python coincidieron byte a byte. Véanse [aceptación](track-native/acceptance.json), [traza MIDI y segmentos](track-native/trace.json) e [informe de audio](track-native/report.json).

| Muestra | Evento MIDI lógico |
|---:|---|
| 0 | Note On 36, velocidad 80 |
| 6000 | Note On 43, velocidad 110, antes de Note Off 36 en la misma muestra |
| 10 000 | Note Off 43 |
| 22 000 | Fin de la pista tras el silencio |

La pista nativa produjo **22 000 muestras mono PCM16 a 48 kHz** (458,333 ms), pico F32 de 0,131921, pico PCM16 de 4323 y cero muestras recortadas. El SHA-256 del WAV fue `acbaa8c04a9f2ddb9e11cdc67e9a4e4ed7e0c0c4ec66791881a3f66b6ea16c11`. La traza coincidió con INT-004. Los WAV nativo y de referencia tienen huellas distintas.

El [control adicional](verify_bank.py) editó los mismos patrones mediante BankPanel, guardó y recargó el banco en disco, exportó y reimportó sus 64 mensajes SysEx (7872 bytes) y volvió a crear la pista. La instantánea coincidió con el pin de INT-004. El nuevo WAV nativo coincidió con el del procedimiento oficial. Se repitió la síntesis F32 y se comprobó la conversión de las 22 000 muestras individualmente. [Resultado idéntico en ambos modos](persistence.json).

## Saturación y límites

El [ensayo complementario de 120 segundos](stress.json) usó la sesión nativa, independiente de la pista corta. A ganancia extrema, 1 150 053 de 5 760 000 muestras superaron ±1, con pico F32 de 2,465517. La exportación predeterminada recortó esas muestras. Con `td3mo.run --prevent-clipping` se aplicó una ganancia de 0,397483 y se obtuvieron cero recortes, con la misma huella F32. Las medidas y hashes de audio coinciden con [CJ-002](../TD3-CJ-002/after.json), excluidos los tiempos de ejecución. La protección es una opción de sesión. El exportador experimental de pistas contabiliza los recortes sin aplicar esa atenuación.

El [recibo universal](consolidated.sha256) conservó el pin histórico. Este escenario separado usa la referencia prevista en su contrato, con 96 ticks por sumidero, error máximo de reloj de cero muestras y cero transmisiones físicas. Los dos perfiles FM1 quedaron en `PLANNED_NOT_EXECUTED`. El TD-3-MO continúa fuera del contrato FM1 v1. La validación no acredita Track Mode físico, calibración, firmware ni USB del sistema. Sin release estable.

## Reproducción

Desde `td3-mo-emulator/` con los [requisitos de Linux](../../docs/LINUX-RC1.md) y un directorio de salida nuevo. El primer comando ejecuta toda la validación obligatoria. Los siguientes cotejan entradas, resultados históricos y evidencias guardadas.

```sh
sh tools/validate_rc.sh output/rc1-final
ev=evidence/TD3-CJ-003
(cd "$ev" && sha256sum -c SHA256SUMS)
sha256sum -c "$ev/inputs.sha256"
(cd third_party/acid303 && sha256sum -c ../../evidence/TD3-CJ-003/acid303.sha256)
(cd output/rc1-final && sha256sum -c ../../evidence/TD3-CJ-003/sessions.sha256 &&
  sha256sum -c ../../evidence/TD3-CJ-003/consolidated.sha256)
PYTHONPATH=. python3 -B "$ev/verify_bank.py" output/rc1-final > output/bank-normal.json
PYTHONPATH=. python3 -O -B "$ev/verify_bank.py" output/rc1-final > output/bank-optimized.json
cmp output/bank-normal.json output/bank-optimized.json
cmp output/bank-normal.json "$ev/persistence.json"
python3 -B -m tools.benchmark_native output/rc1-final/build/native_voice --compare-export > output/cj003-stress.json
```

[SHA256SUMS](SHA256SUMS) verifica las evidencias archivadas. Los tiempos de cada nueva ejecución pueden variar. Los pines estrictos de audio y compilación dependen del entorno indicado y se conservan sin cambios.
