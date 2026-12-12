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

Abrir **Configuración → Avanzado → Compatibilidad → Clave de la API**. Introducir la clave privada y pulsar **Guardar clave**. El dispositivo cifra la clave para su propia aplicación. **Actualizar catálogo** funciona con acceso público. **Sincronizar** usa la clave guardada. Las copias de pruebas pendientes contienen las filas y sus UUID. Cada archivo admite hasta 500 registros y 2 MB. El panel presenta hasta 50 filas SCREEN y 30 hallazgos ANALIZER por firmware.

Antes de desinstalar por un cambio de certificado, exportar las pruebas pendientes a un archivo fuera del almacenamiento de la aplicación. Exportar también los temas y perfiles que se quieran conservar. Después de instalar manualmente la 029, importar los datos y volver a introducir la clave.

## FM1 ANALIZER

Se verificó `feat/fm1-analizer-android` en el commit `8b9168cd1704a6c8f2987b29de6ec98f5cbd50b1`. Su proyecto Gradle incluye `:app` y `:core`, usa Android 10 o posterior y tiene el identificador independiente `com.josxtm.fm1analizer`. El catálogo local usa `schema: 1` con 33 objetos `firmwares` y la genealogía vive en `firmware-lineage.json`. El estado de investigación y la exportación de perfiles son datos locales. [Proyecto ANALIZER](https://github.com/josxtm/FM1-USB-MULTIBOOT-/tree/8b9168cd1704a6c8f2987b29de6ec98f5cbd50b1/fm1-analizer)

El formato local de ANALIZER y el contrato de Sheets son formatos distintos. El módulo compartido lee las tablas SCREEN y ANALIZER y admite el POST de diez columnas bajo `source: "ANALIZER"`. Para vincular un hallazgo, usar el ID canónico de `CATALOGO` y la versión exacta. Trece de los quince IDs de Sheets coinciden literalmente con el catálogo ANALIZER. Las dos correspondencias de nombre restantes son:

| ID local en ANALIZER | ID canónico en Sheets |
|---|---|
| `baudgirl` | `baudgirl-va` |
| `official` | `m-vave-oficial` |

Las otras variantes de ANALIZER requieren identidad propia en el catálogo compartido para asociar pruebas. Las variantes parcheadas, como `sloop-bigscreen`, se mantienen separadas del firmware padre. SCREEN muestra las filas ANALIZER como texto en el historial y mantiene los estados LCD determinados por registros SCREEN. Las etiquetas de evidencia del catálogo local de ANALIZER no se convierten en resultados SCREEN.

El APK comp.004 generado por la CI de ANALIZER tiene SHA-256 `294642a89a08c2f28fd6ab17bec287a7ae4a79cc338877429de8185ad9d0bcf0`. Se verificaron el hash, el certificado y el identificador. Su CI aprobó los emuladores Android 16 de móvil y tablet. El APK todavía usa su almacenamiento y catálogo locales. [Artefacto ANALIZER](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46191647622/artifacts/15282431069) Su rama y proyecto quedaron intactos durante esta integración. Probar el intercambio entre ambas apps requerirá que ANALIZER consuma el módulo compartido con el origen `ANALIZER`, conserve el contrato de UUID y utilice esos IDs al publicar. La validación de SCREEN comprueba el formato ANALIZER con una fila simulada y el GET público.

## Prueba física del propietario

1. Instalar manualmente la APK y comprobar el arranque sin conexión a Internet.
2. Conectar un FM1 por USB con firmware conocido. Confirmar versión exacta, esperar a que se estabilice la duplicación y recorrer FULL CONTROL, SCREEN + CONTROL y BIG SCREEN. Repetir por BLE con un firmware que admita LCD por BLE.
3. Comparar la 028 y la 029 en el mismo dispositivo y la misma escena. Medir FPS y, si es posible, latencia óptica. Probar los modos de rendimiento, captura PNG y MP4 durante duplicación.
4. Con Internet desactivado, registrar una observación física real y comprobar el UUID en la exportación local. Reiniciar la app y verificar que la prueba siga pendiente. Reimportar ese mismo archivo y comprobar que se conserva un solo registro.
5. Volver a activar Internet y, con la clave configurada, sincronizar la prueba física. Confirmar el mismo UUID en SCREEN y verificar que actualizar el catálogo o reimportar la copia no duplique la fila.
6. Consultar el historial y confirmar que el firmware sin evidencia se presenta como pendiente. Revisar por separado knobs, botones y LEDs y dejar en pendiente cualquier control que no se haya probado.

## Evidencias

- Rama de entrega `feat/fm1-screen-android`. Implementación en `7b99402` y empaquetado en `6c5d20efeede74423a478460f2644f9aad5e22c5`. La rama `feat/fm1-compatibility-sync` se usó como referencia. [Cambios de implementación](https://github.com/josxtm/FM1-USB-MULTIBOOT-/commit/7b99402)
- Artefacto `FM1-SCREEN-v1.0-comp.029.apk`, `com.josxtm.fm1screen`, `versionCode 29`, Android 10 o posterior. SHA-256 `6c6026b53e0d3eec10e98a19c9566b3d46b649362e3174f8aa577673204e8bf4`. Se descargó y se verificó con `sha256sum`, `apksigner` y `aapt`. El APK instalado por las pruebas visuales coincide byte por byte con el entregable. [Artefacto GitHub Actions](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46190794784/artifacts/15281174974)
- Firma Android Debug del runner. SHA-256 `42738c0107eb2f49ac2d93fce7e2aed682a1e5bac395d7b0f1741c47afc3a0da`. Difiere de la firma del artefacto 028 comparado. Exportar datos antes de desinstalar esa instalación.
- 56 pruebas JVM superadas, incluidas cinco pruebas nuevas del contrato y transporte. Lint local con cero errores, 33 avisos y cinco sugerencias. La lectura pública con el propio `SheetsTransport` verificó 15 firmwares, cero filas SCREEN y cero filas ANALIZER. [GitHub Actions](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46190794784)
- El runner Android ejecuta cada línea de su entrada como un script separado. Se corrigió la etapa visual para invocar un único archivo Bash. La etapa de compilación y el APK ya funcionaban en el primer run. [Corrección](https://github.com/josxtm/FM1-USB-MULTIBOOT-/commit/6c5d20e)

- Ensayo sintético Atlatl superado en 600,038 s. Verificó el raster final de 57.600 píxeles. [JUnit de estabilidad](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46190677530/artifacts/15281792427)
- Instrumentación de Android 16 verificada en el móvil. Confirmó la persistencia SQLite tras reabrir la base, la recuperación con el mismo UUID después de un fallo simulado, la deduplicación de una copia y la lectura del secreto cifrado con Android Keystore. [Job de instrumentación](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46190794784/job/141121824893)
- El primer recorrido visual en móvil confirmó la geometría LCD idéntica a la 028 en las tres vistas. La verificación de Compatibilidad necesitaba desplazar el panel para alcanzar el estado LCD. Se corrigió el guion y se reutilizó el mismo APK. [Corrección visual](https://github.com/josxtm/FM1-USB-MULTIBOOT-/commit/4143a30)

- Tablet horizontal de 13,4 pulgadas emuladas en Android 16. Pasaron 100 ciclos, las tres vistas, PNG, MP4 y el panel de compatibilidad. La geometría LCD coincidió con la 028. El p95 de los fotogramas de interfaz al abrir y cerrar el panel fue 216,849 ms en la 028 y 117,495 ms en la 029. [Informe y capturas de tablet](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46190794784/artifacts/15281522391)

- Una reejecución móvil encontró el panel 028 abierto tras la secuencia rápida de medición. El guion ahora espera el cierre antes de comparar la geometría LCD. [Corrección del guion](https://github.com/josxtm/FM1-USB-MULTIBOOT-/commit/108ee57)

- Móvil Android 16. La revalidación completa pasó en horizontal y vertical con el mismo APK. Confirmó 12 ciclos regulares, 12 rápidos, el formulario y el resultado de instrumentación. El p95 de los fotogramas de interfaz fue 133,853 ms en la 028 y 104,256 ms en la 029. La geometría del LCD coincidió en las tres vistas. [Informe y capturas de móvil](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46192160336/artifacts/15281748108)

Las comparaciones de emulador son sintéticas. La compatibilidad física y la latencia óptica requieren el FM1 real.
