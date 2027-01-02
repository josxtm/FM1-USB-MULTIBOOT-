# TDL-009 R2 — TRIMUI DAW LAB

**Dictamen 2027-01-02: GO_CANDIDATE_COMPILE / BLOCKED_EXECUTOR; NO_GO_PARITY_CERTIFICATION / NO_GO_ANDROID_RUNTIME.**

R2 diferencial, sin alterar los originales. No se encontró el ZIP exacto `TDL-009-TRIMUI-DAW-LAB-R1.zip` en la Biblioteca, Dropbox ni las búsquedas de Drive. Se recuperó el checkpoint público `research/tdl-009` commit `d98d1ee796c275835e3a5861a4a224afbf71fd07` (padre `17da98a781b9f57246976edb2a40577aa56ce31e`), sus registros originales y el paquete privado de cinco originales `TDL-009-CODEX-ORIGINALES.zip` mediante Dropbox: 7.032.727 bytes, SHA-256 `23f2569da88ff17d3adf6fe72aa3cb32a8a3c49b09ab10f62452f8ee3fb5993c`, CRC 7/7, manifiesto 5/5. No se reconstruyó R1 ni se repitieron las 92 históricas. Los originales siguen en custodia previa; se incluyen únicamente referencias, logs públicos originales y huellas, separados de los nuevos resultados.

## Resultado diferencial

| Puerta | R1 reportado | R2 propio | Estado |
|---|---|---|---|
| L0 precise | 1.358/1.358 y 13.786/13.786; corrección release | no repetido | HISTORICAL |
| L0 perf mixto | 38/1.358 discrepancias, todos DecBr | nuevo arnés compilado, 0/1.358 ejecutadas | BLOCKED_EXECUTOR |
| DecBr selección | 102 casos, 35 divergencias; 0 después de alinear | relectura y recuento 102; 35 diferencias de cómputo y registros, máximo 29 instrucciones | HISTORICAL_CONFIRMED_FROM_LOG |
| Comparador de R2 | no existe en R1 | 11 pruebas Rust + 10 pruebas Python, todas PASS | PASS_NEUTRAL_ONLY |
| Memoria | aborto `free(): invalid pointer` tras 1.358, luego release explícito | auditoría del ownership, sonda 33 ciclos preparada; fixture C neutro 33/33 con data parity y 6→6 FDs | PARTIAL |
| Linux AArch64 | GCC/Zig histórico | 2 ELF candidatos ligados Cortex-A53, GLIBC máxima requerida 2.34; inspección estática | PASS_BUILD_ONLY |
| Android ARM64 | enlace en R1 reportado, sin ejecución | 3 ELF enlazados API31, 16 KiB, sin LOAD W+X ni stack ejecutable, `cargo check` de port completo h1core sobre base 80943d6 | PASS_BUILD_ONLY |
| Ejecución Android, rendimiento, USB/MIDI, LCD/audio | no certificado | ninguna | NOT_TESTED |

## L0 perf: qué cambia
El arnés histórico en modo perf ejecutaba el intérprete y el motor con petición nominal n, luego intentaba converger por PC (hasta 16 pasos), y normalizaba ambos resultados OK a (0,false), además de anular flags e insn. Comparar un PC igual no garantiza que el número de instrucciones retiradas sea igual (un countdown puede retornar al mismo PC). Los dos ejemplos explícitos del log mixto tienen decrementos diferentes. En el recorrido DecBr separado se observan 35/102 diferencias de conteo, exactamente 35 diferencias de registros; el motor reporta 1,2,3,4,5,6,7 o 29 instrucciones; el intérprete reporta 1. El `aligned.log` antiguo informa 0/102 tras avanzar el intérprete al presupuesto efectivo, pero no conserva los 1.358 estados ni un registro individual de las 38 divergencias mixtas. No extrapolar.

`src/l0r2.rs` conserva corpus, RNG, selección, 2 trials/120 secuencias y comparación de memoria/estado, pero primero mide el trabajo del motor y valida el delta `Cpu.insn_count`. `src/tdl_r2_budget.rs` avanza el intérprete por pasos efectivos de uno hasta ese mismo total, con límite 64; si hay cero progreso, diferencia entre contador y retorno, error de decodificación, sobrepaso o evento intermedio no atendido, clasifica UNALIGNED/DIFERENCIA, no PASS. Se conserva el estado de flags fuera del contrato perf, y los relojes de perf no se certifican; los indicadores due se registran independientemente. El delta de `insn_count` se compara, no se oculta. Cada caso emite R2_CASE y R2_RESULT, con salida 1 si hay una diferencia después de liberar memoria. `validate_l0r2.py` rechaza logs incompletos, duplicados, discrepancias, proceso fallido, inventario distinto y sobrescritura de evidencias históricas. 102 DecBr y 120 secuencias son parte de la puerta, no un sustituto de 1.358. El límite de 64 es una cota experimental, no un cambio de motor.

## Entorno y bloqueo exacto
Cloud Linux x86_64 Debian 13: el preflight Bubblewrap neutro con el aislamiento R1 (`--unshare-all`, `--new-session`, `--cap-drop ALL`) devolvió `bwrap: loopback: Failed to create NETLINK_ROUTE socket: Operation not permitted`, exit 1. No se ha ejecutado QEMU, JIT, firmware ni siquiera el probe del motor. El fixture C neutro de ownership solo usa páginas PROT_NONE/RW, sin ejecución dinámica, y no sustituye al preflight. El siguiente paso mínimo es un anfitrión de laboratorio autorizado capaz de reproducir **el mismo** aislamiento, con supervisor, cuotas, raíces y salida privada. No usar el perfil STOCK LCD para este JIT sin admisión específica; no activar un workflow nuevo sin autorización. Ver `repro/REPRODUCIR.md`.

## Archivos
- `historical/`: fuentes de evidencia anteriores, no nuevos ensayos; hashes de los cinco ZIP de entrada.
- `src/`: arnés nuevo, comparador y validadores, sonda de memoria.
- `patches/android-r2.patch`: cambios experimentales, aplicar solo a una copia original del motor. En Android se conserva RX↔RW, no RWX; fallos de mprotect/sigaction abortan en release, comprobación de page size. No modifica permisos Android ni SELinux.
- `tests/`: pruebas neutras, `logs/`: resultados nuevos, históricos analizados, intentos fallidos y evidencias ELF.
- `bin/`: 5 ejecutables ARM64 de laboratorio, no APK, no firmware, no instalación. No han sido ejecutados.
- `repro/`: bases, receta, licencias y pines. Original upstream MIT; conservar créditos a Allan Noer y Joakim Eriksson. El expediente no incluye firmware, capturas, audio, claves o código de terceros fuera de la licencia.
- `SHA256SUMS`: todas las entradas salvo el manifiesto.

Sin merge, flash, restauración, cambios de permisos, integración de producción, hardware, servicios de pago o coste adicional. El uso interactivo permanece no admitido.

## Publicación
Esta rama conserva únicamente la entrega documental y fuentes MIT del candidato. Las evidencias binarias, logs y ZIP de custodia quedan privados. Sin merge ni declaración de paridad o ejecución Android.
