# Diagnóstico y resolución de problemas

| Síntoma | Comprobación | Acción segura |
|---|---|---|
| No hay puerto MIDI | USB Host, cable, permisos, SCREEN abierto | Cerrar consumidor concurrente; arrancar FM-1 normalmente. |
| Clock sin imagen | Emisor, firmware/versión y protocolo | Registrar RX; consultar evidencia, no forzar TX. |
| LCD congelado | Actividad, cobertura, pérdidas y marcas de sesión | Conservar captura, distinguir imagen estática, seguir plan físico autorizado. |
| Índice rechazado | Contrato v2, app analyzer, destinos, conflictos y hashes | No editar flags para saltar validación; conservar salida anterior y solicitar dato corregido. |
| Índice local inválido | Mensaje al restaurar AtomicFile | Recuperar fuente validada y reimportar; no afirmar persistencia correcta sin ensayo. |
| APK no actualiza | Firma, versionCode, applicationId | Exportar sesiones y consultar [instalación](INSTALLATION.md). |
| CI falla en SDK | Preparación SDK y logs | Revisar antecedentes AN-001/002 antes de repetir. |

Para una incidencia: indicar versión, SHA, firmware, Android, entorno físico/sintético, pasos, esperado/observado, sesión/log sanitizado y estado del ensayo. [Errores conocidos](../KNOWN_ISSUES.md) · [Seguridad](../SECURITY.md).
