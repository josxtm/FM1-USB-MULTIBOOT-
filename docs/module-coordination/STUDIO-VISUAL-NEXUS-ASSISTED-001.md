# FM1 STUDIO LAB — STUDIO-VISUAL-NEXUS-ASSISTED-001
**Versión 1.0 · 28/12/2026 · Directriz operativa del propietario.**  
Ámbito: futuras guías visuales extendidas del M-VAVE FM1, en español, para el laboratorio doméstico. Coste adicional: **0 €**. Complementa el [STUDIO-VISUAL-MASTER-001 v1.0](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/90d46aa11efbd85d9f7426b9f709e2cbc97509f3/docs/module-coordination/STUDIO-VISUAL-MASTER-001.md); no elimina ni sustituye sus requisitos de diseño, seguridad, licencia, auditoría o custodia. Aplicación decidida por el propietario; registro documental sin merge ni admisión universal de ejecuciones.

## 1. Decisión
Utilizar **NEXUS ASSISTED como procedimiento de coordinación y verificación de las campañas visuales**, con EMULATOR LAB como ejecutor y STUDIO LAB como consumidor de evidencias. No duplicar el emulador ni desarrollar otra pasarela. Mantener el motor original FM1 Emulator **STOCK 0.6.0**, Linux x86-64, perfil **EMU-GHA-NATIVE-STOCK-001-R1**, infraestructura GitHub Actions existente. CUSTOM 0.6.1 en STAND BY. E05 en directo, DRIVE MCP DIRECT/OAuth, HOST_WASM privado B02 y OD03–OD06 no son dependencias de este procedimiento: permanecen en reserva/con sus estados previos. NEXUS v1.0 aceptado permanece intacto.

Precedente operativo: [NEXUS-E2E-001, TETHER 1.2](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/264#issuecomment-8163686241), [run 52381014334, intento 1](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/52381014334), una captura LCD auténtica 240 × 240, recibo, manifiesto verificado y retorno 3470 B SHA-256 `c8f67564c2ccc899618963b3d5e2a66c0708c8863b7773cc6db245b4813c1189` con doble custodia. [Expediente técnico](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/264#issuecomment-8163703569) y [MVP 023](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/264#issuecomment-8162820362). Acreditan un piloto público concreto, no la cobertura integral de TETHER ni la admisión automática de cualquier firmware.

## 2. Activación única
`GENERAR GUÍA VISUAL EXTENSA DE: [FIRMWARE]`

El nombre es la única entrada ordinaria necesaria. Si se indica versión exacta respetarla; en otro caso elegir la estable compatible. Agrupar campañas autorizadas, no detenerse en fases ordinarias. Una instrucción de guía no amplía por sí sola el alcance de ejecución, permisos, exposición, coste o recursos: comprobar la autorización específica disponible y solicitar sólo la que sea imprescindible.

## 3. Flujo obligatorio de extremo a extremo
| Fase | Responsable | Evidencia y criterio |
|---|---|---|
| A. Consultar catálogo | STUDIO LAB | MASTER-CATALOG-001 y deltas vigentes; buscar nombre, alias, versión, identidad, cobertura y aceptación. Excluir duplicados completos aceptados; si parcial, reutilizar originales y planificar sólo carencias. |
| B. Inventario y entradas | STUDIO LAB | Firmware original exacto, tamaño/SHA-256, fuente fijada, manual y código de la misma versión, licencia, matriz de objetivos, recorridos y gestos. Distinguir pantallas, estados, marcas y RGB únicos. |
| C. Preparar solicitud | NEXUS ASSISTED | PREPARE_NEW con ID único, módulo, clasificación, perfil, firmware/motor SHA, procedimiento, alcance, duración, eventos permitidos, cuota, aceptación y destino. Crear catálogo versionado con pin; todavía sin ID de run ni SHA de retorno futuros. Registrar en coordinación. |
| D. Admisión y ejecución | EMULATOR LAB + custodio autorizado | Reutilizar SOP/perfil y receta pública acotada; verificar H01–H06 efectivos en la misma VM efímera. Un único intento por solicitud; custodio lanza únicamente workflow específico autorizado, no es la CLI ASSISTED quien despacha. Si no existe evidencia de compatibilidad exacta, un arranque inicial admitido; después agrupar navegación diferencial, sin repetir pilotos históricos. |
| E. Seguimiento | NEXUS ASSISTED | Nueva revisión del catálogo que vincula parent_request_sha256 con run_id, head SHA, ruta del workflow e intento. GET público, registrar estados observados y conclusión; SUCCESS no prueba por sí solo el resultado. No alterar ledger previo para reintentar. |
| F. Retorno | Custodio + NEXUS ASSISTED | Obtener original por interfaz existente permitida. Contrastar pin externo real anunciado en ejecución con bytes, CRC, manifiesto íntegro, recibo, solicitud, run/commit/intento e identidad. Fijar pin del retorno en revisión separada. Ausencia, conflicto o corrupción: RESULT_MISSING/REJECTED, no aceptar ni inventar. |
| G. Capturas | STUDIO LAB | PPM/RGB original 240 × 240 y PNG sin pérdida, paridad píxel a píxel, hashes, identificación de campaña/recorrido/marca y objetivo. Sólo capturas auténticas del firmware exacto. Anotaciones fuera de píxeles. Diferenciar histórico/nuevo. |
| H. Custodia | Custodio + NEXUS ASSISTED | Copia privada en Library y Dropbox del Almacén Central, Drive auxiliar si autorizado. Relectura independiente, tamaño, SHA, CRC y cmp; registrar CUSTODIAN_READBACK_MATCH y atribución real del proveedor. VALIDATED_DUAL sólo con ambas copias. Preservar original y revisiones. Nunca publicar localizadores privados. |
| I. Guía y cierre | STUDIO LAB | Matriz, fichas, atlas, talleres originales, diseño oficial, leyenda y pruebas navegador; nuevas rondas únicamente para objetivos pendientes, con la misma admisión correspondiente. Entregar guía autocontenida y expediente separado; informe, cobertura, límites y dictamen. |

**Separación de responsabilidades:** ASSISTED R1 es registro, observador y verificador local con custodia mediada; no posee credenciales ni ejecuta motores por sí mismo. La bandera `fresh_execution=NOT_EXECUTED` propia de la CLI no anula un recibo externo de ejecución nueva. No confundir observación de GitHub Actions con E05 en directo ni ejecución histórica con nueva.

## 4. Controles de admisión por campaña
- H01: originales, pines, raíces y userspace protegidos de escritura; comprobar integridad antes y después.
- H02: supervisor, plazos, registro de tentativa, cancelación y limpieza de grupo; fallo de admisión o integridad detiene la ejecución afectada, sin retry automático.
- H03: límites efectivos CPU/RAM/PIDs/disco/tiempo conforme al perfil aprobado; no elevarlos para conseguir resultados. Piloto de referencia: 1 CPU, 1 GiB, swap 0, 64 PIDs, 128 MiB/1024 inodos de área de trabajo, userspace RO 768 MiB; retorno público ≤262144 B, timeout del job ≤10 min. No convertir estas cifras en nuevas autorizaciones fuera del perfil.
- H04: identidad, alcance, clasificación pública, aislamiento Bubblewrap original y de red; ningún dispositivo físico, secretos o nuevos permisos.
- H05: únicamente retornos públicos no sensibles permitidos; verificación de recibo, manifiesto y archivo; custodia privada mediada e independiente.
- H06: runner público estándar existente, coste adicional cero, autorización específica y disponibilidad. Si cualquiera falla, BLOCKED con causa concreta y continuar únicamente trabajo independiente.

No usar CODEX, ordenador del propietario, SYNOPTIK, HOST_WASM como sustituto, ni CUSTOM 0.6.1. No publicar firmwares privados, muestras, proyectos, canciones privadas, credenciales o resultados restringidos; ninguna transferencia privada no admitida. No modificar motor, firmware, workflows operativos, permisos, protecciones, infraestructura ni main. No ejecutar audio, grabación, reproducción, persistencia, TX o hardware salvo alcance independiente expresamente admitido. No crear servicios ni contratar recursos.

## 5. Estándar de guía (sin cambios)
Aplicar íntegramente [SOP-EMU-LCD-001](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/f767820df03d2ca996048007babc3d4228d151e5/docs/module-coordination/fm1-studio-lab-emulator-sop.md), [STD-LESSON-001](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/f767820df03d2ca996048007babc3d4228d151e5/docs/module-coordination/fm1-studio-lab-lesson-standard.md), [STD-GESTOS-001](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/f767820df03d2ca996048007babc3d4228d151e5/docs/module-coordination/fm1-leyenda-gestos.md), plantilla oficial y referencia Felucca/Melodee aprobadas. Mantener FM1 gráfico con teclas/knobs exactos resaltados en rojo tenue y símbolos en mint, un gesto por paso salvo combinación acreditada. Explicar ruta, valores, función, resultado y evidencia. Atlas exhaustivo según capacidades reales, talleres musicales originales orientados a techno/minimal a 126 BPM cuando proceda. No presentar ejercicios propuestos como ejecutados. Diferenciar cobertura visual, funcional, didáctica, sonora, persistencia y hardware. QA offline real en 390×844, 920×414, 1024×768 y 1440×900; sin desbordamientos, errores JavaScript, conexiones necesarias o enlaces internos rotos.

Un firmware, una guía completa, un ZIP:
- `FM1-STUDIO-LAB-[FIRMWARE]-[VERSION]-VISUAL-EXTENDED-R[N].zip`: exactamente un HTML autónomo.
- `FM1-[FIRMWARE]-[VERSION]-NATIVE-EVIDENCIAS-R[N].zip`: matriz, originales, PNG, recibos, hashes, referencias, registros ASSISTED, pruebas y límites.

## 6. Registro y aceptación
Registrar solicitudes, admisiones, run, capturas, procedencia, cobertura, QA, archivos/tamaños/SHA y custodia en [STUDIO LAB #276](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/276); informar resultados transversales en [DIR-SYNC #264](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/264). No duplicar incidencias ni publicar material privado. Dictámenes separados: GO_ASSISTED_E2E_PUBLIC del circuito de captura; GO_FINAL_VISUAL sólo con objetivos aplicables acreditados; GO_USE_VISUAL si utilizable con carencias, PARTIAL o BLOCKED según evidencia, FINAL_ACCEPTED_BY_OWNER sólo por aceptación expresa de edición y VALIDATED_DUAL sólo tras ambas relecturas. Un arranque no constituye guía completa.

**Regla operativa:** catálogo → solicitud ASSISTED → admisión → ejecución nativa → seguimiento → retorno verificado → custodia → guía → auditoría → informe.  
**Prioridad:** ejecutar tareas útiles, reutilizar evidencias, minimizar recursos y evitar investigaciones redundantes.  
**LEMA: UN FIRMWARE, UNA GUÍA COMPLETA, UN ZIP.**
