# Criterios de cierre · 0.2.0

Completadas en Linux la validación del original y la prueba de independencia de 16 voces. Compilada y firmada la APK ARM64 de laboratorio.

1. Probar en teléfono ARM64 con el original, sin red y con MIDI físico según README.md. Registrar latencia, interrupciones, tasa, consumo y comportamiento al pausar y reiniciar.
2. Medir sesiones prolongadas de 1, 4, 8 y 16 notas. Revisar presupuesto, tamaño de cola y búfer con el DSP intacto. No aprobar tiempo real sin evidencia física.
3. Reconciliar custodia de Biblioteca y acuse siguiendo ARCHIVE v1.4 y DIR-SYNC. Mantener el laboratorio fuera de SEQTIK y sin merge.

## 0.3.0 · cierre técnico pendiente

1. Repetir 46.060 bloques en el mismo teléfono, primero con una pista por motor. Registrar tasa de tardíos, máximo, vacíos, XRuns si están disponibles, latencia y cortes percibidos. Comparar con el 3,52 % y los cuatro cortes comunicados en 0.2.0.
2. Ensayar 2, 4 y 8 pistas en sesiones separadas. Aceptar una carga solo tras comprobar estabilidad sostenida y ausencia de cortes o vacíos. Detener ante sobrecarga. No extrapolar de QEMU ni de Linux al dispositivo.
3. Reconciliar la copia principal y el acuse por los mecanismos FM1 existentes. Sin activar integraciones ni automatizaciones.

## 0.4.0
- Acreditar equivalencia numérica y escalabilidad host antes de entregar candidato; repetir A/B físico 46.060 bloques, ruta y estado térmico controlados.
- No declarar 256/512 voces físicas: falta contador ABI. No suspender DSP de pistas sin contrato de quiescencia; solo suma cero está admitida.
- Verificar táctil, Oboe, latencia y condiciones térmicas reales. Mantener sin merge ni integración SEQTIK.

## 0.4.1 Auto Benchmark
Implementado y verificado JVM: matriz, persistencia, STOP/reanudar, guardas y exportación. Próxima puerta: campaña física agrupada T60 Pro; comparar datos completos/partial/error, temperatura y latencia. No producción ni integración SEQTIK.

## 0.5.0
Puerta física: 16/2 cero vacíos/tramas/XRuns, p99 ≤5333 μs y media ≤4267 μs, preservar 8/1 y 8/2. Ventana focalizada, no repetir matriz anterior. Si no cumple, investigar datos por lane y cpuset reales, sin ampliar capacidad artificial.

## 0.6.0
Puerta de estabilidad: campaña única focalizada con trazas, 16/2 stress ref/candidato, 8/2 control y secuencias de carga variable. Correlacionar episodios de FIFO a producción, wake, perfil, render y callback sin inferir causa por coincidencia. Cero vacíos sigue pendiente; 32 exploratorio, sin modificar SEQTIK.

## 0.7.0
Cierre de optimización general. Puerta final de dos cargas acreditadas; evaluar ZIP y percepción voluntaria, sin nuevas rondas automáticas. Contrato experimental para futura SEQTIK 2.0 exclusivamente tras autorización y pruebas del DAW.
