# FM1 MUSIC ANALIZER · 17E · Diagnóstico por etapa

[Protocolo previo](PROTOCOL-17E.md) · [Informe](RESULT-311-DOTJAV.md) · [Agregado](METRICS-311-DOTJAV.json).

1. Usar en privado el WAV exacto, referencia y entorno de [309](../phase17c-dotjav/RESULT-309-DOTJAV.md), con los cuatro artefactos Dettato cuyos SHA constan en [306](../FIRST-LIGHT-DETTATO-PATTERN-EVIDENCE-306.json). El observador fija Dettato 2.0.1 desde `097b0bd3061ff367e36d4f9a1b9970aa0a62ae1a`, PyTorch 2.7.1+cpu y carga offline desde `DETTATO_WEIGHTS`. Se usó Python 3.12.16, NumPy 2.2.6, SciPy 1.17.0, SoundFile 0.13.1 y SoXR 0.5.0.post1. Un hilo interop y dos de PyTorch; sin tocar el motor.
2. En un directorio privado, ejecutar `python observe17e.py WAV TRAZA_NUEVA`. El observador recibe WAV y ruta de salida, no MIDI, BPM ni referencias. Envuelve puntos del flujo stock sin reemplazar decisiones y comprueba la salida GROUPED y kit byte a byte; escribe mapa, traza y sello privados. No publicar estos archivos.
3. Ejecutar una vez `python evaluate17e.py TRAZA_NUEVA REFERENCIA_309 > agregado.json`. Verifica los sellos, la reconstrucción de picos retenidos frente a RAW y el SHA de referencia antes de puntuar. Solo imprime métricas y conteos agregados. No genera notas, correctores o material de práctica.
4. Pruebas: `python -m unittest -v test_evaluate17e` desde este directorio. La prueba de sellado no usa el banco de audio.

Diagnóstico de laboratorio sobre un recorte, no prueba de reserva ni del MSI Windows/GTX 1060. No se toca el reloj anterior o el candidato 17D. `confidence:null` y `BLOCKED_FOR_SELECTION`.
