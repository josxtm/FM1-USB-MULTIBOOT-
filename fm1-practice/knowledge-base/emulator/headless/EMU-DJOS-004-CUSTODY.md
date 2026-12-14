# EMU-DJOS-004 · Custodia y portabilidad de Emulator/QA

**Resultado: 6/6 VALIDATED_DUAL** (14/12/2026 UTC). Ambas copias privadas se recuperaron en un workspace nuevo y se compararon byte a byte; 7.777.492 bytes por destino. Se conserva el índice privado y se verificaron sus seis estados. No se recompuso ni se sustituyó ningún original.

## Referencias y alcance

[EMU-SYNC-004](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/226#issuecomment-7683730644); [EMU-DJOS-003](https://github.com/josxtm/FM1-USB-MULTIBOOT-/commit/35724c6b59c704e884d676a37a2ff8eb3d4fe4e1), [#227](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/227) en `a6fe2754533471ecc95afaf357eb27645cbbb367`, [#228](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/228) en `f6206a2383f9b042a4225630367489bd4bfbf1a0` y [#229](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/229) en `36ce168056372541a617f70a419a45ee482d95ec`. Se utilizó el ID existente Emulator/QA del alta #224 y la evidencia histórica de #225. No se modificaron el dispatcher, el contrato, las ramas de otros agentes ni el firmware.

## Evidencia depurada

| Componente | Bytes | SHA-256 | Integridad | Estado |
|---|---:|---|---|---|
| Motor original Linux x86-64 | 3039602 | `68ab90db2ed4aac39de8f97c48c934350a5c489c5ab50669d56b2aef26a2d5d0` | GZIP CRC, miembros TAR y dos hashes de binario | VALIDATED_DUAL |
| Firmware original Felucca 1.8.4 | 610286 | `fdc33af18a8af69a5c4a490afe94e116a5b486608ebb0a17ecb6e539ee3c4ebe` | Tamaño y SHA oficial; no aplica CRC ZIP | VALIDATED_DUAL |
| Kit original DJ001 r1 | 20146 | `73f9b1ed91a4ce65b159c7293562f3332fbc28563c0a5d28fb17c362737879f1` | CRC y manifiesto interno | VALIDATED_DUAL |
| Candidato nativo CJ-002 | 1998883 | `6263d08253cf3b8c8c1817a54c3b9894a9d253a5a43ceaac8ae96519b47f5ea3` | CRC, SHA256SUMS e identidad binaria PCM24 | VALIDATED_DUAL |
| Paquete nativo CJ-003 | 2086572 | `2964e0202e17e3d73fb15c6d0357c49eb6e17811c3cd815aeeb6692cbea0699a` | CRC, SHA256SUMS e identidad binaria PCM24 | VALIDATED_DUAL |
| Entrega de integración WASM DJAV-003 | 22003 | `be8037a041b929d68bcbe3f730c4fce834f815b93b9a128aa9add91938a22b82` | CRC y manifiesto interno; no contiene WASM | VALIDATED_DUAL |

Lectura real de Dropbox con tamaño, content_hash por bloques y SHA-256 contrastados. Relectura real desde la Biblioteca canónica, no de las copias alternativas de la página. CRC ZIP en 13/13, 15/15, 73/73 y 8/8 miembros; manifiestos 12/12, 14/14, 72/72 y 7/7 respectivamente. La integridad del formato FWSC aquí es identidad exacta, no un supuesto CRC ZIP. Ambos paquetes nativos contienen el mismo `fm1-live-pcm24` de 5.698.464 bytes, SHA-256 `2abda55046f1eccc5d514b6123e9f5aed99fad9425213a96e98e6525dcf7e283`; no se archivó el ejecutable suelto como séptimo componente.

## Licencias y límites

[fm1-emu v0.6.0 MIT](https://github.com/joakimeriksson/fm1-emu/blob/v0.6.0/LICENSE): mantener el aviso completo; el TAR tiene una referencia breve y los ZIP candidatos contienen LICENSE.upstream. La licencia del motor no licencia los firmwares. [Felucca 1.8.4](https://github.com/hugelton/Felucca/blob/v1.8.4/LICENSING.md) es GPL-3.0-only para el firmware en su conjunto; documenta componentes MIT, MPL-2.0 y SDK Apache-2.0, entre otros. Cualquier distribución externa requiere revisión separada de avisos y código fuente correspondiente. Los kits de agentes son entregas internas; no se presume permiso de publicación de los paquetes ni de sus dependencias. El kit DJ001 no trae los WASM ni FWSC de los perfiles. V15, Tether y los WASM externos no se certifican como copias de este lote.

**Recuperación por otro hilo autorizado:** consultar el índice privado, seleccionar la identidad exacta, materializar el archivo desde la Biblioteca y verificar tamaño, SHA-256 y formato; recurrir a Dropbox con conexión propia si no tiene acceso al primero. La custodia no concede acceso a otros usuarios, no autoriza distribución del candidato ni equivale a aprobación de producto. Aislamiento, firmware, PCM y hardware: **NOT_EXECUTED** en este carril; no se repitió #229 ni se activó un servicio. Las referencias de custodia no se publican en GitHub.
