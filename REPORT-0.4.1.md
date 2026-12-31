# FM1-FLOW-LAB-004 · AUTO BENCHMARK · 0.4.1
2026-12-31 · Base c23c1dc5a79b28c83487e3f7a04b75f43b190085 · rama lab/fm1-flow-lab-004 · [DIR-SYNC 0.4.0](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/264#issuecomment-8263022509).
**GO_EXPERIMENTAL_PARTIAL** · Banco automático implementado, pruebas JVM y empaquetado ARM64 verificados. Ejecución Android real, rendimiento sostenido, sensores, Oboe y SAF físicos pendientes. No se repite la auditoría DSP anterior ni se modifica SEQTIK.

## Estado y alcance
- 101/101 blobs del commit base (100 entradas de manifiesto + SHA256SUMS); archivos verificados localmente desde la entrega original. Motor, FMX y AOT sin cambios.
- Biblioteca ARM64 completa `libflow.so` byte a byte idéntica a APK 0.4.0; SHA256 `e186e44f9bac8014868091f7ed2e16c183efa00cd88a63b883672a26b1ea5d16`. NOTICE idéntico. WAMR 2.4.1, Oboe 1.9.3 y Wasmi 0.47.2 preservados. Native API y código fuente sin cambios; Cargo mantiene 0.4.0 deliberadamente (la aplicación es 0.4.1).
- Tres entradas automatizadas: INICIAR TODAS, REANUDAR e HISTORIAL, más STOP común y EXPORTAR RESULTADOS. Auto Bench exige FMX + AOT ARM64 fijados, jamás ejecuta Wasmi accidentalmente. Las funciones manuales siguen disponibles, bloqueadas mientras se ejecuta la campaña.
- Se enumeran 1/2/4/8/16/32 instancias × 1/2/4/8 workers, exclusivamente workers ≤ pistas y ≤ max(1, CPU disponibles−1). Máximo 18 pares; 15 con 8 CPU visibles; 6 con una CPU. Orden de menor a mayor carga. Validación de CPU al reanudar y antes de cada prueba. No se promete polifonía física.
- Configuración: duración 5–245 s (60 por defecto), enfriamiento mínimo 0–300 s (15), máximo ≥ mínimo y ≤1800 s (180), umbral tardíos 1–100% (25), estado térmico 1–3 (3 = grave), batería 35–45 °C (45). Objetivo de bloques ceil(segundos×48000/256); señal STOP al alcanzar objetivo mediante polling 500 ms (posible pequeño exceso, se registran bloques y tiempo reales). Límite stock 46.060 bloques se conserva.
- El modo siempre solicita TEST SILENCIOSO del motor original: procesa DSP y Oboe completos; PCM se anula solo al consumir salida final. Los recursos se liberan entre combinaciones. No se generan archivos de audio.
- Guarda inicio de ensayo antes de empezar DSP, checkpoint cada 5 s, resultado al finalizar y STOP inmediatamente; archivo local privado por campaña, snapshot completo con fsync y rename atómico mismo directorio; si falla escritura, no se avanza a otra medida y el último archivo válido se conserva. Fsync de directorio best effort; no se garantiza pérdida cero ante corte eléctrico arbitrario. Se conserva cada intento, incluida repetición, y estados completo/parcial/error. Tras cierre inesperado, RUNNING pasa a PARTIAL PROCESS_INTERRUPTED conservando último checkpoint y cursor. STOP/pausa Android reintenta la combinación desde cero al reanudar (no reanuda una instancia DSP a mitad de bloque). Enfriamiento agotado o sensores no disponibles pausan; reanudación explícita desde historial y pines originales. No se borran registros ni se almacenan FMX/AOT nuevos.
- Control térmico por estado Android y batería real; consulta cada 2 s, headroom al menos 10 s cuando disponible. Pausa si umbral o pérdida de ambos sensores. Entre ensayos, no se arranca hasta cumplir pausa mínima y valores bajo límites; timeout mantiene resto pendiente. Sobrecarga: tres ventanas distintas consecutivas tras calentamiento, tardíos por encima del umbral o ≥20 vacíos / ≥3 XRuns nuevos por ventana. Wall watchdog 2×duración+30 s. Clasifica parcial y sigue tras enfriamiento; errores nativos quedan explícitos. Sin ocultar saturación ni confundir N/D con 0. Los gates aceptados no equivalen a contador de voces físicas.
- Progreso global combina combinaciones clasificadas y fracción del ensayo actual. Sin servicio de fondo para preservar permisos y evitar pruebas ocultas: mantener la aplicación en primer plano, pantalla despierta, pausa al salir/cambiar app. No se adquiere wakelock ni permiso INTERNET.
- Exportación: ZIP local SAF (almacenamiento interno/Descargas/media local, EXTRA_LOCAL_ONLY, rechazo de autoridad desconocida/remota). Incluye results.csv, results.json (propiedades de campaña e intentos), report.html autónomo, devices.json y journal originales, incluidos parciales/errores y cualquier registro no interpretable para recuperación. El ZIP se construye en cache privada, verifica cada CRC antes de copiar al destino; error no borra el historial. No sincronización ni metadatos personales de cuenta/serie.
- La firma es experimental independiente, org.fm1.flowlab.lab41, coexistencia con 0.4.0 sin Termux. Ningún acceso a proyectos de SEQTIK ni equipos físicos.

## Matriz de aceptación
| Requisito | Verificación |
|---|---|
| Matriz compatible atada a CPU | 18 pares máximo, 6 con CPU única; JVM real |
| Duración y watchdog | cálculo y política JVM; señal a nativo por JNI existente compilada |
| STOP/reanudación y muerte de proceso | estados persistentes probados con ficheros temporales y relectura, no Android ART |
| Térmico y enfriamiento | umbrales, pérdida sensores, timeout y pausa en JVM; sensores físicos pendientes |
| Sobrecarga | distingue 3 ventanas, no cuenta la misma repetida; JVM |
| Persistencia | snapshot fsync/rename, lectura, fallo escritura inyectado conserva bytes, reintento sin borrar |
| ZIP | CSV/JSON/HTML/metadatos/journal y registros parciales/error verificados por JVM ZipInputStream |
| Original DSP/FMX/AOT | SHA exactos, payload ELF byte idéntico a 0.4.0; no se repite inferencia |
| UI / integración Android | Java ECJ SDK35 compila, DEX incluye acciones y políticas, sin emulator/adb operativo |
| APK | firma, CRC, alineación 16 KiB, ARM64, no permisos, pines y JNI, sin WAV/FM X/AOT ni secretos |
| Medición real | pendiente físicamente; sin inventar cifras de throughput, latencia o temperatura |

## Pruebas y limitaciones
47 controles JVM (matriz, persistencia, recuperación, fallos, umbrales, monitor de ventanas, exportación); regresión parser MIDI PASS. RED: contrato BenchJournal ausente en base. GREEN: 47/47; compilación Java SDK35 con tres advertencias históricas de APIs Android deprecadas. No se repiten bancos de render/sonido: el binario nativo completo es exacto. Pruebas JVM verifican la lógica y los ficheros; no acreditan interacción táctil, SAF ni Oboe real. No había adb/emulador Android operativo. El checkpoint puede perder hasta 5 s de medidas desde último guardado si se mata el proceso. Historial privado de lab41 dura hasta desinstalación; ZIP local permite conservarlo. En producción no usar resultados incompletos como acreditación de capacidad. 
## Protocolo en tablet
1. Instalar 0.4.1 sin desinstalar 0.4.0. Abrir FMX y AOT originales. No usar teclado externo durante test.
2. INICIAR TODAS, elegir 5–10 s y 5–15 s de pausa para piloto. Verificar que todas las combinaciones compatibles se identifican, solo salida final en silencio, avance y estado térmico.
3. STOP durante ensayo, consultar HISTORIAL; reanudar y confirmar que retiene parcial anterior y reintenta la combinación. Repetir cerrando/abriendo la app; reimportar FMX/AOT si se cerró el proceso.
4. Si el piloto es correcto, campaña de 60 s o 245 s por combinación. Mantener pantalla activa, observar térmica y sobrecarga; no dejar completamente desatendida si el sistema no tiene sensores fiables. Si se alcanza límite, comprobar pausa, reanudación o parcial.
5. EXPORTAR RESULTADOS a Descargas local. Abrir ZIP y entregar los datos CSV/JSON sin audio para evaluación de escalabilidad.

## Artefacto
APK `FM1-FLOW-LAB-004-0.4.1-arm64.apk`, 2.327.102 bytes, SHA-256 `71d356a98661b76099b93d3fe13c3b4b5ad32376135fdb7f560739f29c1f97f7`, DEX `b52bb8acfbbab774ab8ce185bb62d9a511af4addcf41150d8845d7d64a123d5f`. Certificado experimental SHA256 `803b863ce451364c598e95fd0ad07593d34ee47f0e704ff2464f2ab33338e733`; v2/v3 correctas, 8/8 CRC, ARM64, SDK26–35, 16 KiB, sin permisos. Se mantiene la biblioteca original y no se incluyen los pines privados como payload.
