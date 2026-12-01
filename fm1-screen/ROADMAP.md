# Hoja de ruta

Revisión documental: 2026-12-01. No cambia prioridades de producto ni fecha de entrega.

| Prioridad | Objetivo | Criterio de aceptación |
|---|---|---|
| Cerrado por software | Regresión visual [#90](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/90) | [#92](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/92), móvil y tablet PASS, CI 46551044662. Mantener regresión cubierta durante 032. |
| 2 | [032 Multilingual Edition](docs/MULTILINGUAL-032.md) | Siete idiomas, cobertura, argumentos, persistencia, selector compacto, geometría y cambio de idioma sin desconexión. Incrementar versionCode al completar según contrato. |
| 3 | Estabilidad y diagnóstico de duplicación | Validar parser/render, desconexión, reconexión y rendimiento; pruebas físicas solo con autorización y dispositivo. |
| 4 | Perfiles y estados de controles | Consumir compatibilidad respaldada por ANALIZER; no añadir comandos experimentales. |
| 5 | Calidad de publicación | Enlazar cada CI, artefacto, firma, hash, incidencia y limitación; mantener historial. |

No hay release 032 acreditada. No declarar la corrección por el mero hecho de que se haya compilado. Mantener el audio y firmware en el instrumento y los límites de [seguridad](SECURITY.md).
