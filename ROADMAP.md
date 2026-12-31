# Criterios de cierre · 0.2.0

Completadas en Linux la validación del original y la prueba de independencia de 16 voces. Compilada y firmada la APK ARM64 de laboratorio.

1. Probar en teléfono ARM64 con el original, sin red y con MIDI físico según README.md. Registrar latencia, interrupciones, tasa, consumo y comportamiento al pausar y reiniciar.
2. Medir sesiones prolongadas de 1, 4, 8 y 16 notas. Revisar presupuesto, tamaño de cola y búfer con el DSP intacto. No aprobar tiempo real sin evidencia física.
3. Reconciliar custodia de Biblioteca y acuse siguiendo ARCHIVE v1.4 y DIR-SYNC. Mantener el laboratorio fuera de SEQTIK y sin merge.
