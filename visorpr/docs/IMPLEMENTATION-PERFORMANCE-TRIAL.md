# VP-051 / F4-F6 — medición de referencia y regresión de hito
Base 15a233f7, CI 46841790910 SUCCESS, job 143324010435, Gradle 3m30s. Logs: 220/220 tests Android, 46 suites, 8/8 Python, 25 Warning/2 Hint, sin errores ni omisiones.

Lote conjunto:
- F5: parser de gfxinfo framestats y cuatro tests Python del lote local preparado (percentiles, filtrado, columnas, datos inválidos). P50/P90/P95/P99/max; referencia de 16.67 ms a 60 Hz. No confundir porcentaje superior al presupuesto con jank oficial ni FPS mostrado.
- F4: ensayo valida la topología histórica incluida, 16 nodos visibles y texto de 23 aristas declaradas. No mide ni simula tráfico vivo.
- F6: ejecuta smoke existente (reinicio, teclado, rotación, posiciones y borrador) y cuatro arrastres con movimiento real verificado en modo tablet emulado 1920x1200. Captura trazas originales, métricas JSON, variante, revisión y ejecución; exige retorno a Agenda. Se conserva la evidencia aunque el CI falle. am start -W mide lanzamiento Android, no el tiempo hasta el grafo listo.
- Hito [device-test]: ensambla debug solo para emulador, no publica APK. El candidato v0.2.0-alpha sin firmar queda intacto. Futuras ejecuciones [alpha-candidate] también realizarán el ensayo sobre copia de release temporal.

Pendiente: CI y primeras cifras Android. Emulador no acredita tablet física ni renderizado de grafos de 10/25/50/100 nodos (estos tamaños ya tienen pruebas unitarias de geometría, no de render). Sin firma persistente ni autorización real App A/B. No se toca Agenda ni otros módulos.
