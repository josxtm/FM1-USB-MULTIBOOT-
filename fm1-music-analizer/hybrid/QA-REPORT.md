# QA

2026-12-03 UTC · base f2848d8 · cambios: hybrid.py, tests y documentos de esta carpeta.

- PASS: cuatro pruebas unitarias sintéticas, validación de intervalo, coincidencias, duplicados, abstención y tolerancia de final.
- SKIPPED: motores y maestro privado, mir_eval, WAV, bancos, CPU/RAM, offline en dispositivos, CI y certificación. No disponibles o aún no implementados.
- Regresiones musicales: desconocidas; no se ha ejecutado el motor original. Ninguna mejora se aprueba con este resultado.
- Siguiente: comparar por caso con referencias acústicas validadas y banco reservado separado.

## Fase 2 — 2026-12-03 UTC

- PASS local: 15 pruebas sintéticas con Python 3.12 y mir_eval 0.8.2, jsonschema 4.23.0; incluye contraste independiente limitado a un caso, esquema y puerta por caso.
- PASS simulado: conversión de resultados de Dettato con objeto falso; no equivale a inferencia.
- SKIPPED: inferencia real de todos los motores, benchmark musical, pruebas de hardware y no regresión musical; faltan dependencias/modelos y maestro. Prueba real de CI pendiente de ejecución en GitHub.
- Hallazgo Dot: el consenso anterior empeoró nota completa y perdió ataques correctos en mshoxxDB; no se acepta para integración.

El workflow de GitHub Actions pasó en la PR: ejecuciones 47197422757 y 47197484692. Posteriormente se añadieron pruebas de borde mir_eval y un contrato aislado de la máscara vacía; no constituye una ejecución del motor privado ni demuestra su integración. La compuerta de conteos no comprueba que las identidades de las notas acertadas se conserven: eso requiere evidencia adicional antes de aceptar.
