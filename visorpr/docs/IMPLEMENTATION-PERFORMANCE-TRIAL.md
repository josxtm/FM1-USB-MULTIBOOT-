# VP-051 / F4-F6 — medición de referencia y regresión de hito
Base 15a233f7, CI 46841790910 SUCCESS, job 143324010435, Gradle 3m30s. Logs: 220/220 tests Android, 46 suites, 8/8 Python, 25 Warning/2 Hint, sin errores ni omisiones.

Lote conjunto:
- F5: parser de gfxinfo framestats y cuatro tests Python del lote local preparado (percentiles, filtrado, columnas, datos inválidos). P50/P90/P95/P99/max; referencia de 16.67 ms a 60 Hz. No confundir porcentaje superior al presupuesto con jank oficial ni FPS mostrado.
- F4: ensayo valida la topología histórica incluida, 16 nodos visibles y texto de 23 aristas declaradas. No mide ni simula tráfico vivo.
- F6: ejecuta smoke existente (reinicio, teclado, rotación, posiciones y borrador) y cuatro arrastres con movimiento real verificado en modo tablet emulado 1920x1200. Captura trazas originales, métricas JSON, variante, revisión y ejecución; exige retorno a Agenda. Se conserva la evidencia aunque el CI falle. am start -W mide lanzamiento Android, no el tiempo hasta el grafo listo.
- Hito [device-test]: ensambla debug solo para emulador, no publica APK. El candidato v0.2.0-alpha sin firmar queda intacto. Futuras ejecuciones [alpha-candidate] también realizarán el ensayo sobre copia de release temporal.

Pendiente: CI y primeras cifras Android. Emulador no acredita tablet física ni renderizado de grafos de 10/25/50/100 nodos (estos tamaños ya tienen pruebas unitarias de geometría, no de render). Sin firma persistente ni autorización real App A/B. No se toca Agenda ni otros módulos.


## Incidencia CI 46842776319 y corrección del ensayo
Job 143327317414: Gradle 3m14s, 220 Android, 12 Python, 0 errores/omisiones, Lint 25 Warning/2 Hint. Debug ensamblado. Smoke previo terminó (se inició device_performance). Topología 16 nodos/23 aristas. am start TotalTime 2458 ms. Primer arrastre: 27 muestras válidas, P50 69.478 ms, P95 118.687 ms, P99 120.334 ms, 27/27 sobre presupuesto de 60 Hz. Segundo arrastre falló por no mover nodo; CI FAILURE. Evidencia 15586155539, resumen leído de logs; captura no inspeccionada. Hipótesis: desplazamiento horizontal de 80 px en rejilla de nodos de 108 dp puede superponer nodos y afectar hit-testing. No se acredita causa definitiva.
Corrección: elegir trayectoria libre de colisiones dentro de la envolvente observada, preferir desplazamiento vertical, seleccionar nodo antes de medir, registrar rectángulos antes/después, exigir que solo el nodo objetivo se mueva en dirección correcta y conservar también métricas de intentos fallidos. Cuatro nuevos tests de geometría del ensayo. No se relaja la aserción ni se modifica el código Android para ocultar el fallo. Reejecución mediante nuevo commit [device-test], no APK distribuible. CI pendiente. Rendimiento debug/emulador no representa tablet física; no hay certificación de 60 FPS. Cobertura AUTO-RESOLVED pendiente de implementación tras resolver esta incidencia.
