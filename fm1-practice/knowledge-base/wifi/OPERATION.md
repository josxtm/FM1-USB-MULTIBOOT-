# Operación documental y criterios de validación

El módulo está pausado. Este procedimiento describe el trabajo permitido cuando exista autorización de reanudar; no es una orden de realizar pruebas ni activar conectividad.

1. Recuperar revisión de base central, contrato, lotes e índices y auditoría; comprobar si un hallazgo ya está registrado.
2. Identificar firmware, versión, autor, revisión y entorno. Separar radio disponible, inicialización, transporte, protocolo de aplicación y almacenamiento.
3. Contrastar fuentes primarias y código; declarar si la evidencia corresponde a una configuración concreta o a una hipótesis. Mantener citas versionadas cuando existan.
4. Si hay novedad reutilizable, documentar en lote compatible con [CONTRACT v2](../CONTRACT.md) para connectivity.wifi/analyzer. CHOA audita y CHOCOR coordina dependencias reales.
5. Conservar errores de acceso o de validación, referencias y límites. No repetir búsqueda o ensayo sin alternativa/evidencia nueva.
6. Registrar en el informe habitual, sin crear otra automatización, pruebas artificiales, telemetría o commits de no-op.

## Criterios de evidencia

| Nivel | Acredita | No acredita |
|---|---|---|
| Documentación/código | Funciones declaradas o implementación de una revisión | Operación real en el FM-1 del propietario |
| Build o simulador | Resultado software identificado por fuente | Arranque, conexión, alcance o latencia física |
| Prueba externa | Resultado reportado para entorno identificado | Compatibilidad de otras versiones |
| Prueba física propia | Solo resultado observado con autorización, versión y condiciones registradas | Compatibilidad universal |
| CI de conocimiento | Integridad documental, reglas, generación de índices | Activación RF, conexión física, persistencia o consumo de APK |

No se dispone de una aplicación de WIFI propia con build acreditado en las referencias revisadas. No generar APK ni firmware por normalizar Markdown. Para validar estructura documental, seguir [operación central](../OPERATION.md). No hacer pruebas activas, escribir Flash, modificar bootloader, firmware o hardware, ni almacenar credenciales en GitHub. Cualquier ensayo futuro debe preservar las restricciones del propietario.

[Historial](HISTORY.md) · [Incidencias](KNOWN_ISSUES.md) · [Mantenimiento](../DOCUMENTATION-MAINTENANCE.md).
