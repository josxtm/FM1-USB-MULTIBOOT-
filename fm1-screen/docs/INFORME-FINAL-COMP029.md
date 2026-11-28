# FM1 SCREEN v1.0 · compilación 029

## Alcance

La rama Android parte de `b371b1e`. Se reutilizaron el transporte de `651d3ec7` y la cola SQLite de `5c754e5` bajo `shared/compatibility/android`. La distribución e instalación son manuales. Los protocolos LCD, MIDI y el firmware conservan el código de la 028.

El GET público de la API confirmó el esquema 1, 15 filas de catálogo y cabeceras SCREEN y ANALIZER sin validaciones publicadas en el momento de la comprobación. Se incluyó el catálogo real como recurso para el primer uso sin conexión. Las pruebas automatizadas usan respuestas simuladas y una base SQLite de emulador. El servicio y las hojas conservan su configuración.

## Archivos y comportamiento

- `shared/compatibility/android` contiene el lector del contrato, el transporte HTTPS, la cola SQLite, el cifrado Android Keystore con AES-GCM y el trabajador con caché y reintentos. El POST mantiene el UUID y la fila incluso si se corta la conexión y el servidor ya registró la prueba. Una respuesta de duplicado con el mismo UUID confirma la entrega.
- `CompatibilitySettings.kt` agrega el panel **Avanzado → Compatibilidad**. Incluye catálogo, filtros LCD, validación física explícita, historial de ambos orígenes, sincronización y exportación e importación de pendientes.
- `fm1-screen-android.yml` compila, calcula el SHA-256, publica el artefacto 029 y ejecuta las pruebas Android 16 en móvil y tablet horizontal. La instrumentación usa un APK de ensayo separado. La comparación visual usa el artefacto 028 del run 46183621534.
- El esquema compartido interpreta las fechas ISO-8601 como instantes, admite números o cadenas en el GET y mantiene cada fila local como cadenas UTF-8. Los campos iniciados con `=` se rechazan para evitar interpretar fórmulas. Si Sheets convierte una versión a número, el lector conserva el valor recibido, aunque el formato anterior ya se haya perdido en el servidor.

## Configuración de la clave

Abrir **Configuración → Avanzado → Compatibilidad → Clave de la API**. Introducir la clave privada y pulsar **Guardar clave**. El dispositivo cifra la clave para su propia aplicación. **Actualizar catálogo** funciona con acceso público. **Sincronizar** usa la clave guardada. Las copias de pruebas pendientes contienen las filas y sus UUID.

Antes de desinstalar por un cambio de certificado, exportar las pruebas pendientes a un archivo fuera del almacenamiento de la aplicación. Exportar también los temas y perfiles que se quieran conservar. Después de instalar manualmente la 029, importar los datos y volver a introducir la clave.

## FM1 ANALIZER

El módulo admite filas ANALIZER de diez columnas y devuelve el historial SCREEN. Las ramas inspeccionadas carecen de un proyecto Android FM1 ANALIZER compilable. SCREEN presenta los hallazgos como texto en el historial de firmware. Para integrar una aplicación ANALIZER existente, usar el mismo código y recursos compartidos e instanciar `CompatibilityStore` con el origen `ANALIZER`. Su APK, manifiesto y almacenamiento tienen identidad propia.

## Prueba física del propietario

1. Instalar manualmente la APK y comprobar el arranque sin conexión a Internet.
2. Conectar un FM1 por USB con firmware conocido. Confirmar versión exacta, esperar a que se estabilice la duplicación y recorrer FULL CONTROL, SCREEN + CONTROL y BIG SCREEN. Repetir por BLE con un firmware que admita LCD por BLE.
3. Comparar la 028 y la 029 en el mismo dispositivo y la misma escena. Medir FPS y, si es posible, latencia óptica. Probar los modos de rendimiento, captura PNG y MP4 durante duplicación.
4. Con Internet desactivado, registrar una observación física real y comprobar el UUID en la exportación local. Reiniciar la app y verificar que la prueba siga pendiente. Reimportar ese mismo archivo y comprobar que se conserva un solo registro.
5. Volver a activar Internet y, con la clave configurada, sincronizar la prueba física. Confirmar el mismo UUID en SCREEN y verificar que actualizar el catálogo o reimportar la copia no duplique la fila.
6. Consultar el historial y confirmar que el firmware sin evidencia se presenta como pendiente. Revisar por separado knobs, botones y LEDs y dejar en pendiente cualquier control que no se haya probado.

## Evidencias

Los resultados de GitHub Actions, el APK y su SHA-256 se registran junto al artefacto de la compilación. Las comparaciones de emulador son sintéticas. La compatibilidad física y la latencia óptica requieren el FM1 real.
