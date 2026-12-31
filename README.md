# FM1-FLOW-LAB-003 · 0.4.0 experimental
Laboratorio independiente Android ARM64. Continúa 0.3.0 para comparar secuencial y multinúcleo WAMR AOT/Wasmi con el **mismo FMX y AOT fijados**, sin SEQTIK, sin WAV, sin exportar audio y sin merge. [Informe](REPORT.md) · [compilación](android/BUILD.md) · [DIR-SYNC](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/264).

## Instalar y probar
1. APK privada 0.4.0, firma experimental independiente, paquete org.fm1.flowlab.lab4 (coexiste con 0.3.0). Android ARM64 8+, sin permisos de red. No desinstalar 0.3.0. Verificar SHA-256 del informe.
2. En modo avión, cargar el mismo FM1_SYNTH_LAB_v1.fmx.json exacto y el AOT ARM64 de 0.3.0. Son entradas privadas del propietario; la aplicación y el ZIP no los contienen. Pines sin cambios.
3. Elegir WAMR AOT. Ajustar 1/2/4/8/16/32 pistas y ejecución secuencial o 2/4/8 trabajadores solicitados. Se limita el número efectivo al número de pistas y CPU disponibles menos una; el panel muestra ambos.
4. **TEST SILENCIOSO** procesa las mismas 16 notas por pista y 46.060 bloques (245,65 segundos musicales a 48 kHz/256 tramas) y consume la cola Oboe. Solo pone a cero la salida final del callback. **Test ×16** hace el mismo cálculo con salida normal. Baja volumen, mantén pantalla/primer plano, no cambies controles. STOP detiene manualmente; una prueba parcial no es una sesión sostenida.
5. Escalado: empieza 8 pistas (128 notas objetivo), compara secuencial vs paralelo con el mismo dispositivo frío y ruta, luego 16 y por último 32 si no aparecen tardíos sostenidos, XRuns/vacíos o calentamiento. Alterna orden y enfría entre series. No prometemos 256/512 voces físicas. El FMX ABI 1 no exporta contador de voces; gates aceptados son notas distintas activas, no voces físicas.
6. Mantén pulsadas las cifras para copiar la telemetría y anota dispositivo, temperatura, bloque final, duración, ruta, resultados y si detuviste manualmente. Destino de escucha exclusivamente tu dispositivo.

## Medidas reales
DSP es tiempo de productor por bloque / 5.333,33 µs, no CPU total. p99 cota de histograma 100 µs, extremo máximo real. Ventana de 188 bloques (~1 s musical), N/D antes de completar. XRuns si Oboe proporciona contador; vacíos/frames rellenados en FIFO; frames del callback incluyen faltantes. Oboe estima latencia de salida vía timestamp (no latencia acústica); FIFO app muestra cota superior por bloques pendientes; no sumar como medición acústica. Condición térmica Android API29+ y headroom API30+ (N/D si no disponible); temperatura de batería, no de CPU. Estado térmico Android 0 ninguno, 1 ligero, 2 moderado, 3 severo, 4 crítico, 5 emergencia, 6 apagado; detener carga prudencialmente. 
   
Historial de 0.3.0 preservado en [HISTORY-0.3.0.md](HISTORY-0.3.0.md) y [REPORT-0.3.0.md](REPORT-0.3.0.md). No integración ni aprobación de producción.
