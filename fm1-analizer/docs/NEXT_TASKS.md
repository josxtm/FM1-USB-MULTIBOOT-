# Próximos pasos comprobables

1. Capturar tres ensayos con Atlatl V1.2.5 en la misma tablet y exportar los originales. Anotar el tiempo en que deja de verse el cambio, el estado del secuenciador y el último mensaje de renovación registrado.
2. Repetir desconexión/reconexión y comprobar el retorno a RX ONLY. Cerrar una captura antes de abrir SCREEN para evitar disputa de puertos.
3. Comparar las variantes originales y Big Screen de Sloop, Skiff y Felucca con el nombre de paquete, SHA-256 y evidencia de cada release. Realizar cambios de firmware únicamente por intervención manual del propietario.
4. Confirmar telemetría de fm1-base con un firmware, revisión y captura concretos. Separar las observaciones del panel físico de mensajes producidos por el secuenciador.
5. Implementar un adaptador opcional de sincronización de Sheets si se autoriza después. El CSV offline existe. No hay cuenta ni token requerido por el módulo.
6. Verificar capacidades LCD nativas de Hybrid Piano y Baud Girl VA y el comportamiento físico del editor de GHOULBOX y JIANT tras confirmar el INFO en código. La coincidencia de cabecera o descriptor solo genera una hipótesis.

## Integración documental CHOA / CHOCOR

- Confirmar CI de importación Android, vista documental y persistencia AtomicFile (681860a, ec1f114, 6c243fc).
- Validar con analyzer-index consolidado real, proyectado por tools/import_practice_knowledge.py; comprobar restauración tras reinicio Android.
- Revisar coordinación `analyzer-wifi-evidence-20261129` y solicitud SCREEN correspondiente: evidencia documental y código, sin prueba física propia. PR #52 abierta al revisar; no incorporar como lote consolidado hasta fusión y auditoría.
- Mantener referencias documentales separadas de catálogo operativo, perfiles y autorización TX.
