# Instalación de FM1 SCREEN

## Requisitos
- Android 10 o superior, USB Host/OTG para conexión por cable, cable de datos y firmware con emisor compatible. BLE MIDI es opcional, no garantiza LCD.
- APK Android de identidad `com.josxtm.fm1screen`. La referencia 031 validada por software está en [su ficha](builds/031.md).

## Instalar y actualizar
1. Descarga el artefacto de la ejecución que figura como validada en la ficha. Descomprime y compara el SHA-256 de la APK, no el digest del ZIP de Actions.
2. Comprueba versión y certificado. Android requiere mismo applicationId, certificado compatible y versionCode adecuado para actualizar.
3. Si la firma difiere, exporta temas, perfiles y observaciones de compatibilidad pendientes a almacenamiento externo antes de desinstalar. No borres datos sin copia. Instala manualmente la APK verificada y restaura los datos; vuelve a configurar la clave privada solo si se usa sincronización.
4. Concede únicamente los permisos requeridos. Comprueba la versión mostrada en ajustes. Arranca el FM-1 normalmente, conecta y sigue el [manual](USER_GUIDE.md).

No distribuir como release oficial una compilación fallida o no verificada. Si el artefacto caducó, consulta [compilación y firma](COMPILACION-APK.md); una nueva compilación de debug puede tener otro certificado/hash. No sustituir silenciosamente el artefacto histórico.

La visualización local no requiere Internet. La sincronización opcional de compatibilidad sí requiere acceso al servicio y, para publicar datos, configuración autorizada. No registrar claves ni información privada en informes.
