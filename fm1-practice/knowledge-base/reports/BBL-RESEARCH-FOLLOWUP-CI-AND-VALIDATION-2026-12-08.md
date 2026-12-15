# BBL — seguimiento posterior al cierre: CI y rutas de validación

Fecha local: 2026-12-08. [PR #148](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/148). [Cierre 7/7](BBL-RESEARCH-PHASE-07-PEDAGOGY-AND-CLOSURE-2026-12-08.md). 24/24 investigadas, 241 comprobaciones históricas heterogéneas; ninguna certificación física propia. Esta revisión no repite esas pruebas ni autoriza implementación.

## 1. Diagnóstico de alcance AT23

Head antes del seguimiento: bf6477d6107f3d9f425fb6db2b6572092f10d67e. [CI Synchronizer](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47965864605) FAIL, job 147139421561, 121 tests, 1 fallo: test_at23_product_scope, AssertionError: False is not true : fm1-practice/README.md. [Shared Catalogue](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47965864593) PASS.

| Comparación realizada por API | Resultado |
|---|---|
| 24311a7627e29e6264c98a9ae5ce2811b66629e7 ... bf6477d6107f3d9f425fb6db2b6572092f10d67e | 10 commits, nueve archivos añadidos, todos en KB |
| 24311a7 ... docs/fm1-practice | cuatro commits adicionales, README de PRACTICE y project-registry modificados |
| 24311a7 ... 9171f91e28a5cd6e2e899abd6de14fc3a88bc637 | once archivos, incluye los dos cambios de base |
| 0eda9d4d93718de05070528fc727fb9326c5afd6 ... 9171f91e28a5cd6e2e899abd6de14fc3a88bc637 | nueve archivos, todos KB |

El commit de fusión de prueba declara literalmente la fusión de bf6477d en 0eda9d4. El log del CI usa SCOPE_BASE=24311a7. El README tiene blob 79652e3ecf9b91b0e9d8e50210e8965935c1c7c1 en base antigua y head, y 311e8ef78b2830422d8f8c5ab3256dea99866cac en base actual y fusión de prueba. Por tanto el archivo que causa AT23 pertenece al avance de base, no a nuestros nueve archivos. No implica que deba debilitarse AT23.

Acción ejecutada: actualización de metadatos de PR #148 conservando destino docs/fm1-practice y añadiendo explicación al cuerpo. La respuesta API confirma base_sha=0eda9d4d93718de05070528fc727fb9326c5afd6, head intacto, draft=true, merged=false. No se toca rama destino, test, workflow, README, registro ni productos. Este informe añade solo un archivo KB y permite observar un CI nuevo con la base actualizada. No afirmar PASS hasta confirmación de ejecución. Si el evento sigue usando SHA antiguo, conservar bloqueo y escalar a mantenimiento de CI/CHOA con logs.

## 2. Revalidación de pendientes BBL

Consulta de ramas upstream devuelve gh-pages; cursor de búsqueda presente, no se afirma exhaustividad. Los archivos source/docs/MULTITRACK.md y source/ports/common/teensy_stems.h siguen en HTTP404. main.rs blob 84dafbb23fee3e2f31cdbf3cf1dedc844cb3c9b0, ports/index.html ebcb259de5f2584003c5c2c17b6264d4d17a30a1 y README de fuente c22018fb2b483e06ea88f75f07d817906c375a12 no han cambiado respecto a los inspeccionados. Búsqueda pública adicional no aporta fuente del plugin ni autosampler. No modificar estado BBL-11/12 o 09. La mención histórica de 12 pistas DAW en lote inicial no acredita canales físicos: fase6 distingue diez selectores numéricos del plugin, tres selectores FX/master y 18 canales documentales.

## 3. Alternativas documentales de firmware nativo (no BBL)

- [Mutable Dreams 2.3 release notes](https://github.com/kidbee85-beep/mutable-dreams/blob/main/Release-Notes-2.3.md), blob f475c3de97970700b40535e769f3bc97f2210ea7: autor informa tres ventanas de estrés de 180s con ocho canales de audio USB, MIDI, mirroring y Reader en un FM-1 Puya con build CF133B2D; reserva mínima 12.61%. No equivalencia con STEPPA diez canales ni BBL dieciocho; orden de canales, descriptor y grabaciones no inspeccionados.
- [Mutable Dreams 2.4 release notes](https://github.com/kidbee85-beep/mutable-dreams/blob/main/Release-Notes-2.4.md), blob f95a5a5c87751c85331e1a7941bab367215fa29d: ocho ventanas de aislamiento de stems en build 8FBE5AF8, cualificación acotada del autor; no confundir número de ventanas con número de canales. No prueba propia ni confirmación física UC25HQ80.
- [SLOOP 2.8.5 manual](https://github.com/isod89/sloop-fm1/blob/main/SLOOP.md), blob cbb159364ad01d3fe9084ffc0f227a1af4f204c0: líneas 140, 581–590 y 638 describen captura de master PCM16 estéreo 44.1/48k por USB y grabación en ordenador. Ruta alternativa para estudiar grabación de sesiones en host; no demuestra grabación máster BBL directa a SD. El manual describe también CHOP (línea506), no autosampling VST automático. No ejecutar editor, enviar MIDI, actualizar ni comprar hardware.

## 4. Matriz de decisión posterior (propuesta, no asignación)

| Línea | IDs | Paso de verificación independiente | Estado |
|---|---|---|---|
| Ayuda versionada PRACTICE | EDU-01..05 | perfiles específicos, ejercicios offline, no asumir versiones | candidato inmediato |
| Decodificación pasiva | BBL-13/14/15/16/17 | corpus de tramas offline con fixture, cobertura y errores; no TX | candidato offline |
| Gestión de sesiones | BBL-04/05/06 | integridad, atomicidad, recuperación con datos sintéticos; distinguir captura host y SD | candidato offline parcial |
| Sample Lab/multisamples | BBL-07/08/09/10 | empaquetado offline por formato, después pruebas autorizadas de captura/looper | candidato parcial; autosampler bloqueado |
| Ejecución/ROM | BBL-01/02/03/18/19 | toolchain fijado, compilación verificable, emulación y prueba autorizada separadas | bloqueos de entorno y hardware |
| Stems y DAW | BBL-11/12 | obtener fuente y descriptor de revisión exacta; mapear canales con captura propia | bloqueado para BBL |

Prioridad propuesta: comenzar por una sola funcionalidad offline con fuente disponible; no seleccionar por el propietario ni abrir guiones de implementación sin su decisión previa. Mantener FM1 DOCUMENTATION STANDARD y registro actual; no crear targets, asignaciones, cambios operativos, automatizaciones ni publicar archivos privados. No fusionar PR. Investigación concluida documentalmente; pendientes de validación siguen visibles.
