# Arquitectura / contratos
AP-CATALOG -> AP-DOWNLOAD -> AP-ANALYZER -> AP-CONVERTER -> AP-VALIDATOR -> AP-SAFE-FLASH -> USB. AP-LCD recibe imágenes reales; AP-ANDROID presenta Biblioteca/LCD/Copias/Ajustes. API interna independiente de proveedor de almacenamiento. Catálogo no concede permisos de escritura. Cada perfil se vincula a hash exacto y hardware; UNKNOWN bloquea instalación.
## Seguridad
No USB TX implementado en la base. gate.py es política de laboratorio, no autorización física ni verificador criptográfico. Evidencias futuras deben resolverse contra registros confiables, no booleanos suministrados por interfaz. Separar fases de descarga, validación, copia y escritura; exclusión mutua de transporte; no reintentos ciegos durante escritura; sin actualizaciones de bootloader. Si falla, conservar original temporal y copias, emitir incidente. No exponer copias ni secretos en repositorio público.
## Dependencias
ANALIZER/SCREEN/USB LAB/INTELLIGENCE/EMULATOR LAB: reutilización propuesta, no ruta operativa ni modificación de ramas ajenas. Consultar contratos vigentes antes de integrar. Conservar licencias y revisión exacta. La prueba virtual no certifica hardware.
## Android
USB Host y permiso explícito por dispositivo; sin servicio de escritura al conectar. Diseño Kotlin propuesto, SDK y Gradle pendientes de AP-01. No hay APK generada. Icono conceptual aprobado en conversación; incorporación binaria y recursos adaptativos pendientes.
