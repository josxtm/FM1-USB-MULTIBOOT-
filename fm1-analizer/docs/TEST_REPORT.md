# Validación Android

La recuperación de Cloud traía el diario de Gradle con resolución AndroidX incompleta. Se fijó AndroidX Core 1.16.0. El primer workflow GitHub `46190701407` falló porque una acción de preparación solicitó el paquete retirado `tools`. La ejecución siguiente, `46191337418`, mostró que el runner tampoco tenía `sdkmanager` en PATH sin preparación. La acción de SDK se parametriza con plataforma 35 y build-tools 35.0.0, como en el workflow verificado de SCREEN.

Las pruebas JVM verifican temporizadores virtuales, caducidad de un emisor simulado, reconexión, una sola recuperación, no renovar tras cancelación, entrada MIDI fragmentada con Clock F8, RGB565 de tres protocolos, checksums, cobertura y continuidad, importación y exportación, correlaciones y límites de archivos. Un ensayo virtual recorre 600 s de marcas, 144.000 bloques V1 y 144.000 Clock. Es un ensayo sintético acelerado.

## Prueba física imprescindible

1. Instala la APK. ANALIZER y SCREEN tienen identificadores diferentes.
2. Cierra FM1 SCREEN. Conecta el FM-1 con Atlatl V1.2.5 vía USB-C OTG y abre el puerto OUT del instrumento desde ANALIZER.
3. Captura primero en RX ONLY. Comprueba descriptor y reloj si los emite el firmware.
4. En Discovery Lab, autoriza el ensayo. Observa el LCD, cambia una página de forma segura y comprueba la progresión durante 90 s. Repite sin cambios durante al menos 20 s y confirma que una pantalla estática no genera por sí sola un incidente.
5. Cancela y verifica que cesan las renovaciones. Desconecta y reconecta. Confirma que una nueva sesión requiere autorización.
6. Sella la captura y exporta el ZIP. Anota la versión cargada, la app que tenía abierto el puerto, la hora aproximada del incidente y cualquier diferencia visible entre el LCD y Android.

La latencia interna se mide desde el callback Android a la decodificación. La latencia óptica y la causa física de la congelación requieren la prueba con instrumento. Para P02, SYNC mide ráfagas de región finalizadas y no equivale al refresco físico de pantalla.
