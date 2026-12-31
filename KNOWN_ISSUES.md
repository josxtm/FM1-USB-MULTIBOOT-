# Incidencias · 0.1.0

- Resuelta en preparación Linux. Git devolvió “Failed to connect to proxy port 8080”. Lectura pública autorizada completada posteriormente. [Cargo rechazó 0.47.1](evidence/yanked.log) por retirada. Se fijó 0.47.2 según Cargo.lock de daw-ai. rustfmt ausente en perfil mínimo, instalado y formato comprobado.
- Abierta. Original ausente en workspace y búsquedas conectadas. Sin hash, metadatos, licencia del instrumento ni acreditación de su ABI o polifonía. Repetir con copia autorizada.
- Abierta. Solo objeto ARM64 y medición Linux. No se dispone de ejecución física acreditada. La prueba offline usa Cargo congelado y runtime sin imports de red. No se midió tráfico Android.

## 0.2.0 · 2026-12-31

- Resueltas la ausencia del original y la falta de enlace ARM64 de 0.1.0. Primera carga de laboratorio adelantada a la compilación de la biblioteca, “cannot open shared object file”. Se repitió tras compilar.
- Descarga inicial de JDK HTTP 403. Se usó Java 21 y ECJ. El error “LambdaMetafactory cannot be resolved” se corrigió añadiendo core-lambda-stubs.jar. Permanecen tres avisos de API obsoleta en Java para compatibilidad con Android 8.
- Cargo emitió “output filename collision” y E0277/E0308 al mezclar las pruebas con panic=abort global. Se limitó al comando de construcción nativa. Regresión posterior 7/7.
- Primer intento de trazado “PTRACE_TRACEME: Operation not permitted”. Repetición autorizada sobre el validador propio con cero llamadas de red.
- La comparación binaria de avisos detectó una línea vacía de diferencia en NOTICE.txt. El contenido coincide ignorando espacios finales.
- Abierto el rendimiento en tiempo real. En Linux el p99 a 16 voces excede el presupuesto. Sin teléfono, MIDI físico, perfil térmico ni latencia de extremo a extremo. Registro y seguimiento en REPORT.md.
- Custodia principal bloqueada por falta de interfaz de Biblioteca. La verificación del proveedor se distingue del SHA-256 calculado tras una descarga.

## 0.3.0 · 2026-12-31

- 0.2.0 cuenta ya con una medición física comunicada por el propietario. La 0.3.0 sigue pendiente de instalación y ensayo Android, incluida la admisión del código AOT por el dispositivo. Bajo carga extrema la cola puede quedarse sin datos. XRun no disponible se muestra con un guion.
- Herramientas de Linux. El lanzador pip devolvió “cannot execute: required file not found”. Se utilizó python3 -m pip para obtener CMake y Ninja en un directorio temporal. En la primera prueba ARM, ld.lld indicó “cannot open /usr/aarch64-linux-gnu/lib/libm-2.41.a”. Se fijó el sysroot del enlazador y pasó la ejecución QEMU. El NDK y Oboe emiten avisos de compatibilidad CMake. Continúan tres avisos de API Java obsoleta por compatibilidad.
- El ensayo largo finaliza al producir el último bloque. El flujo puede detenerse antes de reproducir la cola restante. En el teléfono se requiere mantener la aplicación en primer plano. Una recreación de la actividad exige volver a importar los archivos.
- La Biblioteca no expone una herramienta de archivo verificable. Se utiliza la réplica permitida. El estado de custodia de cada entrega se registra en DIR-SYNC sin revelar localizadores privados.

## 0.4.0
- FMX ABI 1 exporta init/reset/getNumParams/noteOn/noteOff/process/getAbiVersion/memory, no contador de voces activas ni indicador de quiescencia. Gates aceptados visibles, voces físicas N/D. No se abandona procesamiento de efectos ni estado libre aun en cero.
- WAMR AOT fijado no tiene fuel; STOP es cooperativo entre bloques, no se mata a un trabajador dentro del DSP. Fallo de trabajo detiene producción sin publicar un bloque parcial. El callback no espera al productor.
- Latencia Oboe puede no estar disponible en OpenSL; no mide latencia acústica. Térmica/headroom dependen de API y dispositivo. Rendimiento Linux no garantiza tablet.
- La firma de 0.3.0 no está presente en este entorno; identidad de prueba nueva, no se desinstala 0.3.0.

## 0.4.1
- Solo primer plano; STOP si Android pausa Activity. Reanudar conserva intentos y repite desde inicio la combinación interrumpida.
- Duración objetivo medida por bloques con sondeo 500 ms, no reloj exacto; se registra duración real. En caso de muerte brusca, último checkpoint hasta 5 s antes.
- Terminar/cooling con sensores disponibles, no asumir que N/D es seguro. Enfriamiento y SAF no certificados en tablet.
- Los gates no son voces DSP reales. La capacidad sostenida de 16/32 permanece sin cualificar.
- Identidad experimental independiente; desinstalar elimina el historial privado, usa ZIP local.

## 0.5.0
- Afinidad de workers es optativa, depende cpuset/Android; no se fija productor ni callback, ni se afirma big/LITTLE. Métricas de sysfs pueden ser N/D.
- Perfil de referencia instrumentado, no binario 0.4.1 exacto. Medición de wake/barrera incluye trabajo esperado; no overhead puro. Host no demuestra p99 ni capacidad sostenida Android.
- AUTO ajusta entre sesiones, no migra exec_env o DSP activos. Sin certificado de quiescencia, se procesa siempre cada instancia.
- Perfil de afinidad puede degradar; comparar en tablet. Historial 0.4.1 queda en aplicación anterior separada. No se genera audio fuera de la tablet.

## 0.6.0
- Los trazos son muestreados (64 + ventanas pre/post gap) y acotados, pueden descartar registros explícitamente; antes del cierre nativo no se lee ni guarda contenido mutable. Muerte abrupta pierde traza en RAM, checkpoint numérico anterior permanece. La estimación de profundidad de productor puede sobreestimar durante callback activo; profundidad de callback exacta al muestreo.
- Reloj monotónico y copia acotada añaden coste; A/B OFF opcional. 245 s de programa no equivalen siempre a tiempo pared; ciclo incluye esperas intencionales.
- Perfil de referencia 0.5 funcionalmente preservado, ahora observado; OFF reduce instrumentación, no es APK binariamente idéntica.
- Host paced no Oboe físico. No se acredita eliminar huecos ni latencia/CPU real; medir tablet. Stop gaps se cuentan, no se ocultan. P99 con cota histograma; N/D si no disponible.
- Score roles son el mismo FMX, no instrumentos de batería independientes ni voces físicas. La prueba musical no sustituye stress.

## 0.7.0
- 0.5 referencia exacta a nivel fuente (sólo nombres aislados), no APK binario idéntico; sin traza nueva en brazo 8/2. Ciclo candidato 0.6 conserva diagnóstico; escucha separada limita frames entregados y deadline; no medición acústica.
- Contrato v0.1 aislado no es formato SEQTIK ni prueba de DAW. Falla cerrado, seek sólo reinicio0, sin restauración de estado DSP. Destruir host en hilo propietario. Recursos físicos y voces N/D.
- No se acredita 0.7 tablet hasta ZIP de dos brazos y observación separada; no repetir campaña completa por defecto. Historial previo en sandbox original, exportación local.
