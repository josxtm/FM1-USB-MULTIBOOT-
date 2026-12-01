# Instalación

Android 10+ (API 29), aplicación `com.josxtm.fm1analizer`, distinta de SCREEN. Para uso físico, USB-C de datos y Android USB Host/OTG; BLE MIDI según dispositivo.

1. Descarga la distribución 004 acreditada desde [la ficha](builds/004.md). Comprueba SHA-256 y certificado antes de instalar. No confundir digest del ZIP de Actions con hash de la APK.
2. Si actualizas, comprueba applicationId, versionCode y certificado. Exporta sesiones y evidencia a almacenamiento externo antes de desinstalar cuando la firma difiera. No pierdas originales.
3. Instala manualmente la APK; inicia en RX ONLY y concede solo permisos necesarios.
4. Para pruebas sin instrumento, usa una captura propia o el fixture generado mediante [compilación](BUILD.md). Para USB físico, cierra SCREEN si usa el puerto.
5. Consulta [manual](USER_GUIDE.md), [seguridad](../SECURITY.md) y [diagnóstico](TROUBLESHOOTING.md).

La comp004 es la última distribución completa localizada en esta auditoría, no una certificación de la revisión db8e176. Si el artefacto caduca, no sustituir el hash histórico por el de una compilación nueva.
