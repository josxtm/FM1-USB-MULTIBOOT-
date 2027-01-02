# TDL-009 R1 · Relevo para DotJav · 2027-01-02 UTC

**Estado de investigación.** GO para reproducir los ensayos offline de esta revisión. NO-GO para despliegue, integración o hardware. Sin cambios en módulos operativos, permisos, flasheo, restauración, merge ni costes adicionales. No se asigna ni inicia ningún agente. Recepción de DotJav pendiente.

- Base de trabajo FM1 `17da98a781b9f57246976edb2a40577aa56ce31e`, rama aislada `research/tdl-009`. Expedientes [#289](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/289) y [DIR-SYNC #264](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/264).
- Recuperar el ZIP privado **TDL-009-TRIMUI-DAW-LAB-R1.zip** por módulo EMULATOR LAB. Comprobar el SHA-256 publicado en el expediente y ejecutar `sha256sum -c SHA256SUMS` en la raíz extraída. El ZIP contiene los cuatro prototipos intactos, código, licencias, binarios, registros y las instrucciones de reproducción. GitHub conserva el trabajo propio y evidencia seleccionada. Los originales y los binarios quedan en el almacén privado.
- [TDL-005](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/289#issuecomment-8305655033), [006](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/289#issuecomment-8305758361), [007](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/289#issuecomment-8305958920) y [008](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/289#issuecomment-8306068662) fijan las referencias. Se verificaron los cinco ZIP de entrada, incluidas las cuatro suites originales y BRICK FM 1.6. Sin sustituciones.

## Resumen de ejecución

| Área | Evidencia y alcance |
|---|---|
| Prototipos | 10 + 15 + 31 + 36 originales y 32 nuevas, 124/124 con Python 3.13 en procesos aislados. Catorce pruebas Rust ARM64 adicionales bajo QEMU, 8 del motor y 6 del puerto. |
| Persistencia | TDL-003 guarda el proyecto y gestiona escenas, TDL-004 recibe la transacción y resuelve pérdida de ACK, TDL-008 valida estructura y continuidad, TDL-007 revisa y revalida. Recibos SHA-256 encadenados, bloqueo asesor, fsync, reemplazo atómico y relectura tras reinicio. Entorno local de confianza. No prueba resistencia a sustitución total, rollback o corte eléctrico físico. |
| Linux ARM64 | FM1-BRICK 1.2.3 `88614f9d30561dc1f02aac48f57cbe15934163e0`, Rust, Zig, Cortex-A53, glibc 2.34 y SDL2. Puerto basado en fm1-emu 80943d6 con parche del autor. Las herramientas usan 59842ca con engine-api.patch. Distinguir las dos bases. |
| L0 precise | El original abortó al liberar memoria tras 1.358 comparaciones sin diferencias. Solo en copia del arnés se añadió `eng.release(&mut sb)` al final. Repetición 1.358/1.358 y barrido reducido sin filtro de familias 13.786/13.786, con 200 secuencias. Dos paquetes, una pasada por codificación individual elegible, límite original por familia. |
| L0 perf | 38 diferencias DecBr en 1.358 comparaciones aun con salida 0. En diagnóstico aislado, 35/102 diferencias y 0/102 al igualar el número efectivo de instrucciones. Hipótesis de distinta granularidad de parada. Conservar ambos resultados. No certificar paridad global. |
| L1 precise | Estado cada 10.000 instrucciones de CPU0 y memoria cada 100 bloques y al final. ASTRA 1.150 ms, FM-KICK 1.120 ms, Smileyface 1.050 ms de invitado, SAME en las tres. CPU1 usa el upstream en ambos lados. |
| L2 y L3 parciales | LCD coincidente en cinco puntos del panel, cola consumida, cero sectores cambiados. Dos ejecuciones SDL simuladas coincidieron en navegación y archivos finales de pantalla y memoria emulada. Prueba corta de 160 ms con 26 vaciados de arena, SAME. Sin prueba prolongada en dispositivo. |
| Android | El original falla con seis errores. Copia experimental con cfg Android en sys, mem, engine y prof. Enlazados fm1-brick, lockstep y libSDL2.so con NDK r27c API 31. ELF ARM64 con segmentos alineados a 16 KiB. Sin APK, ejecución Android o acreditación de JIT en dispositivo. |
| FWSC | Tres archivos de publicación reales, tamaño y SHA-256 de catálogo. Smileyface pasa estricto. ASTRA y FM-KICK fallan estricto por 26 bytes de alineación final omitidos en ota.bin. La lectura opcional se limita a huellas fijadas y verifica CRC y estructura. La revisión integrada conserva el modo estricto. |
| Identidad | OLD 0x856014 y NEW 0xB36014 verificados mediante tablas MIT y registros sintéticos. NEW también figura en SMK-37. El FWSC por sí solo deja el dispositivo en UNKNOWN. Ningún recibo autoriza escribir. |

## Próxima intervención de DotJav

1. Revisar primero `logs/l0-perf.log`, `logs/trace-1.log`, `logs/aligned.log` y los arneses de diagnóstico del ZIP. Comprobar si coinciden los presupuestos en las 38 divergencias del caso mixto. La prueba alineada cubre solo la selección DecBr. Revisar la liberación de memoria con el mantenedor.
2. Mantener Android en evaluación. Revisar memoria virtual de 4 GiB, memfd, W^X, señales, SDL/JNI, entradas y almacenamiento antes de plantear un piloto autorizado. Falta validación física en ARM64 de rendimiento, notas, MIDI, alimentación, identidad y continuidad USB. No abrir el paso de escritura.
3. No repetir por rutina las 92 históricas. Para reproducir con los insumos privados seguir REPRODUCIR.md del ZIP en un directorio nuevo. Registrar cualquier delta contra esta revisión en #289 y enlazarlo en #264. Mantener los originales y crear una nueva versión para los cambios.

Fuentes de los tres registros de releases.json extraídas de los catálogos de BRICK FM 1.6. Crédito a The Firmware Hub (compilación CC BY 4.0) y Mutant Cloud. Las licencias de los firmwares son independientes. No se distribuyen firmwares, volcados, audio ni claves.

## Rendimiento observado bajo QEMU

FM-KICK 0.5.1, pruebas secuenciales con eventos programados, salida SDL dummy, 44 segundos de reloj por motor. Los registros finales del puerto dan 0,38× y 182 MB RSS para el motor nuevo frente a 0,18× y 204 MB para upstream. Son cifras del proceso emulado. No estiman rendimiento nativo ni garantizan tiempo real. Los contadores de hardware no estuvieron disponibles. El segundo muestreo LCD con eventos activos difiere a igual tiempo de pared y distinto avance del invitado. Hace falta repetir la comparación a igual ciclo invitado antes de interpretar esa diferencia. Las pruebas sin notas y el panel por tiempo invitado se documentan aparte.
