# Registro de versiones, entregas y validaciones

Fecha de auditoría: 2026-12-01. El maestro privado no se ha descargado ni validado en esta revisión. El archivo RC37 no se ha localizado de forma concluyente. No inferir disponibilidad actual por el número de versión.

| Referencia | Evidencia |
|---|---|
| v0.9.0 / v0.9.1 | Historial conservado; inventario 0.9.1: 40 perfiles / 800 apartados, 15 prioritarios, 49 prácticas / 183 pasos, 15 rutas / 6 etapas, 5 cursos, 8 recetas, 33 referencias visuales (28 con hash Git), 15 pendientes de los 18 revisados, 257 verificados documentalmente. Cifras históricas, no cobertura vigente. |
| RC2 privada | Ensayo de integración descrito en base central: 31 tutoriales, 28 enlaces exactos, 3 accesibles desde módulo, 60 páginas originales y 47 recursos/63 archivos embebidos conservados; Chromium offline comunicado, no Android/FM1. |
| RC17 | Referencia que la automatización informó haber localizado el 01-12-2026 00:59 UTC. No generó RC18 ni realizó integración efectiva. No confundir con maestro actual. |
| RC35–RC37 | Cambios visuales y documentales registrados; RC37, 30-11-2026, último número registrado en README previo. Integridad/sintaxis comunicadas, pruebas visuales/funcionales pendientes. |
| 2.0.0 FINAL | Objetivo, no entrega. |

[README histórico fijado](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/3740c9b86ffd1795bd4677e422f336dd504c94e9/fm1-practice/README.md) · [Base central](../../knowledge-base/README.md).

## Cierre local de fases 4 y 5 — 2026-12-05/06 UTC

**Maestro privado vigente verificado: v1.3.0-RC39-F5-pre2.** El registro anterior de RC37/RC17 queda como histórico. No se genera otra edición idéntica por registrar este cierre.

| Artefacto privado | SHA-256 verificado |
|---|---|
| RC39-F4 (base autorizada) | `ca74783c29a8299e044e6eebbe0f96dbb1dfc4bc26ef2d8b30181d2f3791963e` |
| RC39-F5-pre1 (incremento intermedio) | `4ecedb00f848712c41ff88b5dfd0b4694bb5735781a0c3dd450afc480559d050` |
| RC39-F5-pre2 (ZIP, 7728690 bytes) | `c74322b64cea15646e70d7e611928b583084b3a42e57d64c1d6cb3ff59251960` |
| HTML único de RC39-F5-pre2 | `e2eb8a415b59d9c8367ca8a5571aa41b4ac97e04bbe29595100a37b0846f101f` |
| Informe privado de revisión | `3129ce60771bda2ce8524630ab5ef907577564fb4a65519e212347161be4a929` |

### Fuente y alcance

- [Sincronizador 47499575879](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47499575879): SUCCESS, artefacto 15924028138, versión 2.1.168-r1, commit `cba4bc0bae61ef85f168d99f8c979398e63764a6`.
- SHA-256 ZIP fuente: `fee4206781dc0e5da431cc59a75c92217f9a1bee4a121ad540d66b5544218199`.
- SHA-256 bytes del índice PRACTICE: `3acf6d5897ef73d765038b59e95b89115691c32b51f5ebc4b46321fadfe464a1`; huella canónica `dc6ef6eb3733d35a5f9093989a6917b4d21127c0fbc8ca3307ad32315f90dbc6`. El alias knowledge-index.json es idéntico.
- Fase 4: revisión técnica y pedagógica en castellano de 15 fichas prioritarias; no se exige traducción literal íntegra. Se conserva RC39-F4.
- Fase 5: actualización de la página estable de conocimiento, sin duplicar módulos. 68 tutoriales, 333 pasos, 45 registros de catálogo documental, 24 pistas y 17 lotes. La matriz de cobertura contiene 509 registros (58 tutorial documental, 12 referencia localizada, 439 pendiente de investigar). Son métricas distintas, no porcentajes de finalización.
- 66 decisiones locales: 44 adiciones de metadatos, 8 contrastes de fuentes primarias, 14 equivalencias conservadoras que siguen siendo pistas sin verificar. Se preservan las variantes originales. Enlace histórico de Groove OS 2.0 corregido.
- No se cambia el índice público ni se cierran hallazgos de CHOA: el informe fuente sigue REVIEW_REQUIRED. PR #33 y #49 fusionadas según consulta previa.

### Pruebas y evidencia

| Prueba | Resultado |
|---|---|
| CRC ZIP, HTML único, SHA-256 | PASS, revalidado |
| 73 páginas; 72 ajenas idénticas a RC39-F4; 63 archivos y 47 recursos compartidos | PASS, revalidado |
| Índice y matriz embebidos idénticos al artefacto; lista de 66 variantes idéntica | PASS, revalidado |
| 66 decisiones con correspondencia exacta de identidad, campos y lotes | PASS, revalidado |
| IDs únicos del módulo y sintaxis JS | PASS, revalidado |
| Chromium offline (apertura desde maestro, búsqueda, matrices, decisiones, fase 4) | PASS, informe de producción previo; 0 errores JS, 0 solicitudes HTTP |
| Apertura directa file://, dispositivos Android/iPad, pruebas físicas FM-1 | NO ACREDITADO; política del navegador / sin ensayo específico |

**Decisión:** cierre de integración local de la fase 5 sobre la revisión fijada. Las pistas documentales y la revisión central continúan como mantenimiento independiente; no se certifica una versión histórica para otra versión ni una prueba física. El registro documental no implica nuevo producto ni CI privado. El maestro y los informes detallados permanecen privados. [Estado anterior del panel](https://github.com/josxtm/FM1-USB-MULTIBOOT-/commit/1c02e71e471b5c85380a2f201eec71e45a672484).

## Fase 6 — Consolidación y revalidación local · RC39-F6-pre2

Maestro de partida RC39-F5-pre2, SHA-256 `c74322b64cea15646e70d7e611928b583084b3a42e57d64c1d6cb3ff59251960`. Maestro nuevo RC39-F6-pre2 (7735688 bytes), SHA-256 `9e4a3f30659be195383f37a04895f71d05868e355ac21695662df0f07643971a`; HTML SHA-256 `98a16204aefe5d6421c2171d77b9b0b3ff388a0aa5271ff509a28cf86abe9cd1`. Índice fijado 2.1.168-r1, datos originales y 66 variantes sin cambios.

- Reparada asociación desactualizada: 45 → 68 tutoriales accesibles en catálogo; mapa de identidad por repositorio y fichas documentales explícitas. Se conservan 1004 registros originales; se retiran ocho tarjetas sintéticas redundantes y se mantienen sus identificadores como alias de lectura de historial. No se altera ni se borra almacenamiento del usuario.
- 16 accesos a 15 fichas de fase 4 (Skiff y Atlatl comparten ficha diferenciada); 333 enlaces desde matriz a tutorial. Fuente histórica Groove OS 2.0 corregida en perfil.
- RC39-F6-pre1: prueba de enlaces de matriz fallida por navegación de fragmento dentro del iframe. RC39-F6-pre2: se cancela navegación por defecto y se revela el artículo. Se conserva la base; no se entrega pre1 como válida.
- PASS: CRC, HTML único, sintaxis JS de envolvente y módulo, índice/matriz/variantes idénticos al artefacto, 68 objetivos y 333 instrucciones exactas, 333 destinos de matriz, 72 páginas ajenas sin cambios, 63 archivos y 47 recursos.
- PASS en Chromium con documento exacto inyectado y red deshabilitada: 68 perfiles renderizados con sus botones, 16 rutas de manual, cuatro controles negativos de forks homónimos, lectura de historial de alias con datos sintéticos en memoria, apertura de SHRUB, recuperación de búsqueda desde matriz y apertura de Hybrid Piano; cero errores JS y cero HTTP. NO ACREDITADO: persistencia real en dispositivo, file://, emulador FM-1 y prueba física. Navegación URL de ensayo bloqueada por política; se usó inyección offline, no se eludió la política.
- Cierre local de consolidación; 14 pistas no verificadas y hallazgos de CHOA siguen como mantenimiento independiente. No se modifica la base pública, no se certifica hardware, no se inicia fase 7 en esta ejecución.

## Fase 7 — Academia y curso por géneros · RC39-F7

Base RC39-F6-pre2, SHA-256 `9e4a3f30659be195383f37a04895f71d05868e355ac21695662df0f07643971a`. Maestro RC39-F7, 7740861 bytes, SHA-256 `570f0f620091593b7ff417dd969192809e4f0abc47960bf16da8c063d6a19e25`; HTML SHA-256 `182a66e3192f9aa6e0a6fe174072ea05f8f465f53858a1270d17ae059c151e7d`.

- Conservadas las 30 lecciones de Academia y los 27 ejercicios de nueve bloques musicales. Añadidos 81 pasos y 57 criterios de logro (30+27), enlaces a manuales y recursos de apoyo; sin duplicar tutoriales. Para nuevas lecciones, respuesta correcta y autoevaluación de práctica habilitan finalización; se conservan las claves anteriores. Confirmación antes de reiniciar el curso por géneros.
- RC39-F7-pre1: primera revisión pasó pruebas offline; sustituida por RC39-F7, que corrige nomenclatura de notas, evita asumir etiquetas de controles y orienta las prácticas multipista al laboratorio correspondiente. No se modifican los simuladores de audio.
- PASS: CRC ZIP, HTML único, sintaxis JS de envolvente y curso, 27 identificadores originales y enlaces internos; 72 páginas ajenas, 63 archivos y 47 recursos intactos. Chromium offline con maestro exacto inyectado: 30 lecciones renderizadas, bloqueo por respuesta incorrecta y falta de autoevaluación, conservación de finalización en memoria, 27 procedimientos/81 pasos, filtro y contador, cancelación de reinicio, navegación al laboratorio, ancho móvil 390/390; 0 errores JS y 0 HTTP.
- Límites: ejercicios musicales propios, no emulación ni instrucciones de firmware verificadas físicamente. Recursos de apoyo requieren adaptar los patrones; audio, persistencia real Android/iPad, file:// y hardware no acreditados en esta ejecución. Cierre local de fase 7 (Academia y curso); la fase 8 de ampliación/revalidación del taller por firmware queda separada. No se publica el maestro privado.

## Fase 8 — Taller por firmware · RC39-F8

Base RC39-F7, SHA-256 `570f0f620091593b7ff417dd969192809e4f0abc47960bf16da8c063d6a19e25`. Maestro RC39-F8, 7745686 bytes, SHA-256 `8a13f7db9a5423579523195cd03c3ecd75d300e29c4c8db0db552f2fb7c722a2`; HTML SHA-256 `b78accd9b9932b05f7c0efb072debd81d26d4abc4c19a77331a1ac34789b083f`.

- 20 firmwares y variantes, 59 prácticas, 213 pasos y 59 comprobaciones de aprendizaje. Diez ejercicios nuevos (30 pasos) para CTL-1, NACHTBAR, GHOULBOX, Hybrid Piano y Atlatl, basados en la documentación de fase 4. Diez rutas nuevas desde perfiles; 49 prácticas y 183 identificadores de progreso anteriores preservados.
- Criterios de autoevaluación para cada ejercicio, enlaces a fichas revisadas en castellano cuando disponibles y contador de pasos. Las prácticas de NACHTBAR y Hybrid Piano solo en emulador si disponible, sin instalación ni guardado. No se recertifica cada control histórico de los 49 ejercicios ni se extrapolan versiones.
- PASS: CRC, HTML único, sintaxis JS de envolvente y taller, IDs de progreso y correspondencias de perfiles. 72 páginas ajenas, 63 archivos y 47 recursos intactos. Chromium offline con maestro exacto inyectado: 10 rutas de perfiles abiertas, 59 artículos y 213 pasos, filtros, anterior/siguiente, contador de pasos, móvil 390/390; cero errores JS y cero HTTP.
- NO ACREDITADO: ejecución de ejercicios en emulador de firmware, audio, file://, persistencia real Android/iPad, pruebas físicas. Se cierra la ampliación y validación local del taller, no la comprobación física de los ejercicios. No se publica el ZIP privado ni se inicia fase 9 en esta ejecución.

## Fase 9 — Laboratorios de sonido y secuenciación · RC39-F9-r1

Base RC39-F8, SHA-256 `8a13f7db9a5423579523195cd03c3ecd75d300e29c4c8db0db552f2fb7c722a2`. Maestro RC39-F9-r1 (7748076 bytes), SHA-256 `b9c0abb6a194e4090faafe0ad5062d886c7a52d60c623515db3f4d8b00e5bb16`; HTML SHA-256 `eb26621219db44e90ff2187fe11096afaa20ea7906736fe4023d2e1289b6aafd`.

- Siete experimentos: ADSR con tiempo en sustain y tres presets, filtro con respuesta nativa Web Audio y Q en dB, representación teórica FM/LFO, diagramas de armonía, mezcla y delay. La misma función de síntesis alimenta demostración y render PCM offline.
- Taller: 16 notas de bajo, 48 velocidades independientes, edición por identidad fija del paso, ensayo continuo y arreglo de 16 compases separados. La duración sonora no se denomina release. Las ediciones se reinician al cambiar ejercicio.
- Primer intento RC39-F9: prueba PCM de velocidad falló (relación 2.565 en lugar de 127/32) por el suelo absoluto de la envolvente; r1 escala también el suelo. Se corrigió asimismo la etiqueta de duración en sustain. Primer ensayo de interfaz seleccionó la etiqueta numérica en vez del paso previsto; revalidación con índice explícito y evento de cambio, sliders mediante evento de entrada, botones reales.
- PASS: CRC, HTML único, sintaxis JS, bloque comprimido íntegramente idéntico (73 páginas, 63 archivos y 47 recursos). Chromium offline: siete gráficas, preajuste, reproducción/parada de demostración, edición de pasos, separación ensayo/arreglo, identidad de notas al insertar pasos, parada al navegar, móvil 390/390; 0 errores JS, 0 HTTP. OfflineAudioContext 48 kHz: siete señales finitas no nulas con pico inferior a 1 en ajustes predeterminados; ataques contrastados, cola ADSR, corte y resonancia, FM/LFO, eco, velocidad 3.96874993 (esperada 3.96875), cruce ascendente de 11 a 22 por octava en ventana de 100 ms.
- Límites: simulación didáctica Web Audio, no emulación FM-1. Pruebas de escucha física, apertura file://, persistencia real y Android/iPad no acreditadas. Ajustes del laboratorio sonoro se aplican al volver a escuchar. Cierre local de fase 9; fase 10 avanzada queda separada. No se publica el ZIP privado.

## Fase 10 — Laboratorios avanzados · RC39-F10

Base RC39-F9-r1, SHA-256 `b9c0abb6a194e4090faafe0ad5062d886c7a52d60c623515db3f4d8b00e5bb16`. Maestro RC39-F10 (7752219 bytes), SHA-256 `4c3e0fa4cedf0be92bd18d8d7ad81d238e35a639f79df41ff56809739737ac2a`; HTML SHA-256 `ebec18315a4f755d4cccaebd9f8a4101d4a72530ae46da2e51fe071e496e619e`. Informe privado SHA-256 `618f70673fbe5eae8142ab847a7b4ed960cb677cb4d99d326a891d7a283b78be`.

- Generador armónico diatónico reproducible por semilla, 12 tonalidades, cuatro escalas, tríadas/séptimas, cuatro u ocho acordes, 1/2/4 compases por acorde, 40–200 BPM; inversiones con minimización local de movimiento, grados y notas, reproducción y MIDI tipo 0. Conservados los tres patrones de referencia. No imita artistas ni garantiza una composición óptima.
- Estudio: MIDI tipo 1 con conductor y cuatro pistas musicales; 8 compases de una sección o 40 en automático. Respeta mute/solo y nivel de pista como velocidad. No exporta audio, panorama, efectos ni automatización de filtro.
- RC39-F10-pre1: primera revisión validó generación, MIDI y transporte de estudio. RC39-F10 añade cierre de contexto del secuenciador anterior, exclusión mutua de transportes armónico/legacy y etiquetas de cualidad de séptima. El ZIP anterior no se sobrescribe.
- PASS: Chromium offline con maestro exacto inyectado; 192 combinaciones (12×4×2×2) verificadas por un comprobador independiente de escala e intervalos, semilla reproducible y contraste de dos semillas; MIDI validado con mido, 480 ticks por negra, tiempos de notas y cierres, tempo. Estudio 40 compases: 128/64/256/96 ataques en bombo/bajo/hat/melodía, canales 10/1/10/2; solo del bajo conserva 64 ataques y silencia los demás; sección Groove de 8 compases también contrastada. Arranque/parada/rearranque y exclusión mutua PASS, ambos módulos ancho móvil 390/390; 0 JS y 0 HTTP.
- Regresión completa de fase 9 PASS, incluidos siete experimentos PCM a 48 kHz, relación de velocidad 3.96874993, octava 11→22 cruces, secuenciador 16 notas y 48 velocidades. CRC, sintaxis JS y conservación PASS: 71 páginas intactas, solo PRODUCCION y ESTUDIO modificadas, 63 archivos y 47 recursos iguales; envolvente externa idéntica salvo versión.
- Cierre local de fase 10. Pendientes: escucha física, apertura file://, persistencia real y validación Android/iPad, importación MIDI en hardware. No se toca firmware, bootloader ni hardware, ni se publica ZIP privado. No se inicia fase 11 en esta ejecución.

## Fase 11 — GUI y usabilidad · RC39-F11

Base privada RC39-F10 suministrada por el propietario; SHA-256 ZIP y HTML coinciden con el manifiesto de fase 10. Nuevo ZIP RC39-F11 (7744412 bytes), SHA-256 `a019684d2aeb9e95df5f1e71778187af94e1a475b9b25bd11def47c3b0bae2ca`; HTML SHA-256 `6613448d2984d68aef64612ed4c386bf00374ea4a3bffa6a558c96f617d16b37`.

- Capa CSS aditiva `fm11-usability`: recuperación de contraste de iconos, cabecera agrupada con controles de 44 px, navegación móvil de 48 px, foco visible, búsqueda táctil y tarjetas sin recorte fijo de nombres/etiquetas. Se conserva la portada, estructura y paletas. Se acepta mayor altura del catálogo para no ocultar contenido.
- PASS: CRC, exactamente un HTML, sintaxis JS con Node; al retirar la capa CSS y revertir cuatro cadenas de versión se recupera byte a byte el maestro original. Bundle idéntico: 73 páginas, 63 archivos y 47 recursos; SHA-256 `f5ae56ab1a2760f18cd1bfb2b453eef95cc7939f40f37bc692c3edf3fd559f70`. No se modifica lógica musical, datos, almacenamiento ni índice.
- 59 comprobaciones automatizadas PASS en Chromium con HTML exacto inyectado offline: cinco apartados por cinco tamaños (1280×800, 1024×600, 800×600, 390×844, 320×568), controles y agrupación de cabecera, búsqueda SHRUB, etiquetas, cambio sintético de prueba personal y reversión con confirmación de versión, perfil/tutorial/retorno, Academia, glosario, ocho paletas predefinidas y contraste de icono inactivo ≥3:1, taller (59 artículos), curso, generador y transportes, exportaciones MIDI (tipo 0 una pista, tipo 1 cinco pistas, ambas 480 PPQN), cero errores JS y cero solicitudes HTTP. No equivale a regresión musical exhaustiva de fase 13.
- Primera revisión: margen histórico de mayor especificidad separaba los botones de cabecera; corregido y revalidado. Primer ensayo del interruptor canceló el prompt por defecto; la prueba correcta acepta versión sintética y revierte el estado en memoria.
- NO ACREDITADO: apertura directa file:// (ERR_BLOCKED_BY_ADMINISTRATOR), persistencia en dispositivo real, Android/iPad, escucha física e importación MIDI en FM-1. Pruebas mediante inyección de HTML offline, sin modificar la política del navegador. La paleta Custom no se certifica.
- Cierre local de fase 11 (11 de 14 fases según guion recuperado por el propietario); fase 12 optimización visual, 13 regresión general, 14 empaquetado final. No se publica ZIP/HTML privado, no se fusiona esta PR ni se modifica base central o firmware.

## Validación de infraestructura pública

- [PR #79](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/79), merge eb6b0f990d3bf4069b257a9067503c664e5d8cc2, [CI 46529643076](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46529643076) y [CI 46529642964](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46529642964) satisfactorios: integración no redundante, huella y ZIP de un HTML.
- [PR #84](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/84): resolución SQ-80, lote confirmado por blob f6507202f60148b0b615e045328e414e30aa8aeb; acuse único registrado. Incorporación privada NO ACREDITADA.
- [PR #89](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/89), [CI 46540703876](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46540703876): sincronizador correcto. No es CI del maestro privado.

## Plantilla de entrega o intento
```markdown
# PRACTICE — versión / intento
Fecha UTC · estado · versión real o sin entrega
Maestro previo: versión y hash verificados, sin ruta privada pública
Índice: revisión / huella / auditoría
## Cambios y objetivos
## Resultado
ZIP/HTML versionados, inventario y SHA-256 si existen.
Integridad, sintaxis, rutas, audio, móvil/tablet/iPad y física:
PASS / FAIL / SKIPPED / NO ACREDITADO.
## Errores / causa / alternativa
## Seguimiento y limitaciones
```

[Reglas](../DOCUMENTATION.md) · [Pruebas](../TESTING.md).
