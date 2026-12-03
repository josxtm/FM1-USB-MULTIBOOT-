# Preparación v2.78: no aprobada

Las mejoras de Dot permanecen en pruebas privadas. No hay código fuente ni artefactos de v2.77 accesibles aquí; no se ha verificado el SHA ni creado un maestro. No se incorpora ningún cambio automáticamente.

| Candidato | Evidencia y límites de Dot (d0bbd0d) | Integración |
|---|---|---|
| Estabilidad en banda sin picos | 135 ejecuciones por versión, 134 salidas idénticas y un fallo recuperado | Bloqueada: código privado, revisión y repetición independiente pendientes. |
| Ataques desplazados de Basic Pitch | PASS acotado, sin integración; reataques requieren cautela | Bloqueada: transferencia de implementación y reserva independiente. |
| CSV seguro | Prueba privada en Linux con enlaces duros; falla cerrado en sistemas no soportados | Bloqueada: implementación, portabilidad y pruebas de fallos. |
| Perfil FMP2 y reproductor | Prueba privada offline Chromium; no identifica preset, no prueba Android | Bloqueada: especificación formal, vectores y licencias. |
| Instrumento y rol | Campos separados en el contrato de eventos; el rol no se infiere de la etiqueta | Solo formato experimental; falta validación acústica. |

La puerta `acceptance.check_regression` detecta regresiones por caso en conteos equivalentes, no certifica por sí sola el producto ni valida procedencia, igualdad de WAV, hashes, licencias, referencias, pruebas offline, recursos, rollback o independencia de reserva. Esos requisitos deben verificarse y documentarse antes de autorizar un maestro. Nunca usar resultados reservados para ajustar parámetros.
