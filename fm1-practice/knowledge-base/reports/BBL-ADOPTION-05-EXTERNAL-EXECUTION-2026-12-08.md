# Guion maestro específico 05 — Ejecución externa, biblioteca ROM y validación
Fecha local 2026-12-08. [PR #148](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/148). Diseño y modelo de admisión offline, sin reactivar ZERO W ni MULTIBOOT OS. Alcance BBL-01/02/03/18/19. Head de entrada b90fc44791fc51bc2761b63f2901cf6e2190cfbe. CI previo [Synchronizer](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/48028895496) y [Catalogue](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/48028895454) completed/success verificados por API. No fusionar, ni modificar firmware, bootloader, hardware, producto, permisos, QueryGate, STEPPA o mapa.

## 0. Fuentes recuperadas
| Documento | Blob |
|---|---|
| [Fase 1 arquitectura](BBL-RESEARCH-PHASE-01-ARCHITECTURE-PORTABILITY-2026-12-08.md) | 297361b06e0518c56f878349c97be933af6f42ea |
| [Fase 3 ROM](BBL-RESEARCH-PHASE-03-ROM-MANAGEMENT-2026-12-08.md) | f899fd2bb3ff54acd78418903bf3d52ed5e4f911 |
| [FM1-UNIVERSE.json](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/main/FM1-UNIVERSE.json), revisión 1.2.0 descriptiva | b6d6725b664b1be718f849f243c8b89c8d8e5f50 |
| [ZERO W GUION](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/zero-w-android/zero-w-android/GUION.md) | 79211284835ee241d6231961c085e7c568a47262 |
| [MULTIBOOT README](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/feat/fm1-autonomous-flash-multiboot-5x2r/README.md) | ff7f4a9f497f3808314011c1f4981ccf13291463 |
| [MULTIBOOT PROJECT-STATUS](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/feat/fm1-autonomous-flash-multiboot-5x2r/docs/PROJECT-STATUS.md) | 58dc5432323b0ae2c93dcc6c8f31d7f696d8dfe2 |
| [Emulator/QA](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/docs/fm1-practice/fm1-practice/knowledge-base/emulator/README.md) | 74f9336d93ea14485bee72a0474581ffcb549d6b |
| [SloppyLoops PoC P0](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/docs/fm1-music-analizer/fm1-music-analizer/docs/timbre/FM1-SLOPPYLOOPS-INFORME-P0.md) | d74c5475d829815260aa7fed5230ca92b9c575e3 |

Los hashes son blobs de contenido leído, no commits. docs/STATUS.md devolvió 404; se recuperó la ruta canónica PROJECT-STATUS.md. Se reutilizan fuentes upstream y ensayos de fase1/3 sin reejecutarlos. No se descargó PoC ni binarios nuevos en este turno.

## 1. Reconciliación de arquitecturas y estado
BBL: Teensy Cortex-M7, Rust bare-metal y motores C recompilados mediante HAL. FM-1 terminal independiente. R1 se copia desde SD a un slot de flash Teensy, no a RAM del AC791N. Menú y un mod, no catálogo entero residente; no A/B. 5 ports porter-tested y 117 untested en revisión histórica, 3 discrepancias de versiones build/catálogo. No acreditar ejecución de los 122 ni compilación propia.
ZERO W: Raspberry Pi OS Lite 32bit, ARMv6 en Zero original; web local, catálogo microSD FM1DATA y controlador de instalación. El firmware musical se ejecutaría en flash del FM-1. No equivale a emulación ni a BBL. Guion contempla staging y hash, planificación, confirmación idempotente y recuperación de estado de trabajo. Proyecto aplazado según mapa; no reactivar, implementar writer, alterar MANAGER o instalar.
MULTIBOOT: fase 5X.2-R, NO-GO físico, proyecto aplazado. Descarta SRAM como soporte de firmwares completos. APP1/ELF de diagnóstico RAM histórico no ejecutado físicamente; FM1CAT, selector C99 textual, USB MSC/FAT32 simulado, auditor y flash virtual son infraestructura reutilizable. No sustituir por propuesta RAM obsoleta, ni asumir acceso preboot/USB host o recuperación. No adaptar direcciones Teensy a AC791N.
fm1-emu: emula ISA y periféricos; PoC existente reporta fm1-live 0.5.1, commit c7e47c4fcbdaafb4beffa40493da1b2b07ffa263, Linux x86_64, ocho versiones de catálogo y pruebas acotadas de OberVave 3.8. No repetir motor. Windows MSI ejecutable disponible según informe, no ejecutado. Pi4/5 ARM64 candidatos por soporte Linux ARM64 documentado, no benchmark. Zero W original ARMv6 sin soporte probado; no confundir Zero2. Emulator/QA distingue página, frame, acción, ejercicio y físico. No cambiar request.json ni activar lotes.
MUSIC ANALYZER sigue Windows MSI/CUDA como plataforma oficial; una prueba CPU de emulación no modifica esa directiva.

## 2. Objetivo del diseño
Catálogo offline con procedencia exacta y rutas explícitas: emulación de FWSC, recompilación de fuentes para R1, diagnóstico nativo independiente. No convertir formatos por extensión, no ejecutar binarios de origen desconocido. Identidad de firmware, versión, commit, SHA256, arquitectura, tipo de paquete, licencia, destino, requisitos de memoria, nivel de evidencia y estado de validación. Hash de contenido no autentica origen sin cadena confiable. No declarar una imagen arrancable solo por header/CRC. No modificar FM1CAT, CONTRACT ni registros; propuesta local para revisión futura.
Separar admisión de catálogo, compatibilidad del formato, verificación íntegra, ejecución simulada y autorización física. No hay autorización física en esta línea. Las rutas Zero/MULTIBOOT permanecen bloqueadas por estado de proyecto aunque el paquete sea válido. Prototipo de modelo usa etiquetas abstractas, no un cargador ni un parser de ejecutables.

## 3. Fases propuestas (solo si se autoriza trabajo posterior)
E0 — reconciliar referencias, permisos y entornos. Recuperar PoC emulada, comprobar hash publicado, toolchain y licencias; no duplicar investigación. Aplazamiento ZERO/MULTIBOOT prevalece. Si faltan recursos, declarar bloqueado.
E1 — BBL-01: comparación de arquitectura. Primero estudiar resultados existentes y repetir benchmark emulado en entorno autorizado, fijar paquete, reloj, backend, audio y pantalla; separar arranque, controles, render, continuidad y latencia. Linux x64 histórico, Windows MSI pendiente, Pi ARM64 opcional; Zero ARMv6 no candidato inicial para emulación. No afirmar tiempo real por resultado batch.
E2 — BBL-18: portabilidad y procedencia. Revisar toolchain Rust/ARM y HAL por port, versión real de binario, dependencias y licencia. Comparación offline sin distribución de firmware de terceros. No instalar terminal, ni compilar imagen para despliegue durante este guion. No asumir ABI por coincidencia de nombres.
E3 — BBL-02: biblioteca verificable. Reutilizar FM1CAT y concepto de catálogo ZERO W solo como referencias; staging, hash y verificación previa a promover, identidad por contenido/revisión y destino; no publicar paquetes ni modificar ramas aplazadas. Distinguir listo para analizar, compatible documentalmente y ejecutable probado.
E4 — BBL-03/19: cambio y recuperación simulados. Validar límites aritméticos sin overflow, integridad total y procedencia, conservar candidato anterior en almacenamiento host, no usar READY/tag como prueba suficiente. Modelo de promoción offline, no implementar copia a flash. Comparar fallos antes/después de validación y recuperación sin dispositivo. Mantener el NO-GO de 5X.2-R; no extrapolar rollback de host a slot físico BBL. No ejecutar APP1, escribir sectores, iniciar bootloader o enviar comandos.
E5 — aceptación futura. Corpus fijo y reproducible, herramientas/revisiones y hashes, memoria/tiempo real/underruns medidos solo si ejecución disponible. Diferenciar PASS software y física, SKIPPED y NO ACREDITADO. No hacer compras ni instalar firmware. Reevaluación de módulos aplazados requiere decisión independiente del propietario y evidencias de recuperación, no este guion.

## 4. Modelo de diseño ejecutado
31/31 comprobaciones JavaScript PASS, 0 FAIL, memoria aislada. No ejecución firmware, emulador, archivos ROM, toolchain, hardware o código de producto. Decisión de diseño conservadora: rechazar la ruta Zero emulación como no admitida en este modelo, no afirmar imposibilidad física universal.
10 rutas:
- Teensy/recompiled/R1 => build-pending; Teensy/native/FWSC => incompatible.
- PC/emulated/FWSC => offline-candidate; PC/emulated/R1 => incompatible.
- Pi4/emulated/FWSC => benchmark-pending.
- Zero/emulated/FWSC => incompatible en política; Zero/controller/FWSC => paused-controller.
- FM1/native/FWSC => physical-no-go; FM1/native/R1 y FM1/ram-full/FWSC => incompatible.
7 presupuesto: room=0x607c0000-0x60200000-4096=6025216. Validar enteros seguros, len>0,nor>=0,nor%4096=0,nor<=room,len<=room-nor. Acepta room/0 y room-4096/4096; rechaza room-4095/4096, 8192/0xfffff000, 8192/1 y 0/0. Cálculo abstracto del slot Teensy, no mapa de escritura del FM-1.
10 admisión: fixture PC emulated FWSC, revision=fixture, hash=fixture-hash, actualHash igual, license=fixture-license, verified=true => offline-candidate. Marcar cualquiera physical/activate/tx/writeDevice => blocked (4); ausencia revision/hash/license/verified => missing-evidence (4); actualHash distinto => hash-mismatch (1). Estos hashes son strings sintéticos, no cálculo criptográfico ni verificación de archivo.
4 promoción: candidato completo/rechecked/hash coincide => nuevo; si incompleto, no rechecked o hash distinto => conserva anterior. Modelo sin filesystem, atomicidad real, concurrencia ni cortes de alimentación.
Total 10+7+10+4=31. Método reproducible según reglas anteriores. Contador histórico 344+31=375 comprobaciones heterogéneas; no cobertura de producto ni certificación física.

## 5. Cierre
Guion05 preparado y probado como modelo de política. Bloqueos: NO-GO físico vigente y módulos aplazados, falta ejecución propia de ports y benchmarks, fuentes/versiones de BBL no completamente reconciliadas. No se ha modificado producto, firmware, bootloader, hardware, permissions, mapa ni protocolos, no se ha activado ningún módulo. Solo este informe en KB, PR borrador sin fusionar. CI nuevo por SHA propio. Próximo guion06: audio multipista y DAW.
