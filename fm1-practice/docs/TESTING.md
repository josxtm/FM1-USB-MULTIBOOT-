# Pruebas y aceptación

| Nivel | Comprobación | Evidencia actual |
|---|---|---|
| Infraestructura pública | Tests de contrato, índices e integrador, conflictos, huella, no-op y empaquetado | PR #79/#86/#89 con CI satisfactorio. No equivale al maestro. |
| ZIP/HTML privado | CRC, único HTML, versión, SHA-256, estructura y sintaxis | RC37 comunicada; no revalidada aquí. |
| Navegador | Rutas, botones, glosario, configuración, errores JS y recursos offline | Antecedentes parciales comunicados; repetir sobre versión fijada. |
| Audio/laboratorios | Edición y reproducción del secuenciador, ADSR, progresiones, volumen | Pendiente de revalidación. |
| Dispositivos | Tablet horizontal, móvil vertical/horizontal, iPad | No acreditado para RC37 en esta revisión. |
| Instrumento físico | Solo prueba explícita y autorizada | No ejecutada. |

Pruebas públicas reproducibles desde la raíz: `python3 -m unittest discover -s fm1-practice/knowledge-base -v`. Generar los índices en directorio temporal y revisar auditoría; no producir ni subir ZIP maestro en CI público.

Para una edición privada, conservar informe por dispositivo, navegador, versión y hash. Usar PASS/FAIL/SKIPPED/NO ACREDITADO. No simular pruebas de usuario ni rellenar huecos retrospectivamente. [Registro de entregas](releases/README.md) · [Errores](../KNOWN_ISSUES.md).
