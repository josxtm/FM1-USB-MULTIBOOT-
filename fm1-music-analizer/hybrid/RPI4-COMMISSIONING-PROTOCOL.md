# Protocolo de puesta en servicio física — Raspberry Pi 4

Fecha UTC: 2026-12-05. Estado: PENDIENTE de ejecución física. Destino: Raspberry Pi 4 Model B, 4 GB, Raspberry Pi OS Lite de 64 bits; tablet Android en la misma red privada. Ningún resultado de esta tabla está observado todavía. Conserve una copia independiente de los trabajos antes de probar.

Para cada paso registre **observado, PASS/FAIL, evidencia y acción correctiva**. No incluya tokens, claves, nombres de usuario, audio ni resultados musicales privados en evidencias compartidas. Si un paso falla, deténgase y diagnostique antes de continuar. `RUTA_PAQUETE` y `RUTA_VENV` representan rutas locales que debe adaptar.

| Paso | Comando o acción | Resultado esperado y criterio PASS | FAIL y acción correctiva | Observado / evidencia |
|---|---|---|---|---|
| 1. microSD | Preparar Raspberry Pi OS Lite 64 bits con herramienta oficial | Imagen verificada y escritura completada | Escritura fallida: repetir con otra tarjeta | Pendiente |
| 2. SO | `cat /etc/os-release` | Identifica Raspberry Pi OS de 64 bits | SO distinto: instalar versión objetivo | Pendiente |
| 3. Arranque | Conectar alimentación adecuada y acceder por consola | Inicio y sesión sin errores | Revisar alimentación y arranque | Pendiente |
| 4. Hardware | `uname -m; free -h; df -h` | aarch64, aproximadamente 4 GB y espacio suficiente | Diagnosticar arquitectura, RAM o almacenamiento | Pendiente |
| 5. Instalación | `FM1_PYTHON=RUTA_VENV/bin/python RUTA_PAQUETE/fm1-music-analizer/hybrid/rpi4/install.sh` | Instalación sin root, sin modificar red | Dependencia ausente o incompatible: preparar entorno ARM64; no forzar | Pendiente |
| 6. Modelos | Configurar rutas locales y hashes en `~/.config/fm1-analizer/config.json`; consultar `/api/engines` autenticado | Hashes coinciden y estado refleja disponibilidad real | Modelo ausente/corrupto: obtenerlo de fuente autorizada y volver a verificar | Pendiente |
| 7. Backend | `systemctl --user daemon-reload; systemctl --user start fm1-analizer.service` | Servicio activo como usuario sin privilegios | `systemctl --user status fm1-analizer.service`; revisar diagnóstico sin publicar token | Pendiente |
| 8. Local | `systemctl --user is-active fm1-analizer.service` | `active` | Revisar configuración y registros privados | Pendiente |
| 9. Android | Misma red Wi-Fi; abrir HTTPS con IP/nombre incluido en SAN del certificado local confiable | Interfaz y autenticación accesibles sin aviso de identidad | Verificar IP, SAN, huella y red; no desactivar TLS | Pendiente |
| 10. Basic Pitch | Importar WAV de ensayo autorizado y seleccionar Basic Pitch | Trabajo COMPLETADO, resultados íntegros | Conservar error sanitizado; verificar dependencias y hash | Pendiente |
| 11. Dettato | Repetir con motor y pesos autorizados | Trabajo COMPLETADO cuando motor esté instalado | Si faltan pesos o dependencia: BLOCKED, no simular | Pendiente |
| 12. Memoria | `systemctl --user show fm1-analizer.service -p MemoryCurrent -p MemoryPeak -p MemoryMax -p MemorySwapMax` | Límites efectivos y memoria dentro del presupuesto | Si cgroup no aplica, falta memoria u OOM: detener y revisar | Pendiente |
| 13. Temperatura | `vcgencmd measure_temp; vcgencmd get_throttled` | Lecturas disponibles y sin sobretemperatura | Revisar refrigeración y alimentación | Pendiente |
| 14. Offline | Tras preparar dependencias, desconectar Internet manteniendo la red local; repetir análisis | Interfaz e inferencia local siguen operativas | Identificar dependencia de red; no declarar offline | Pendiente |
| 15. Exportación | Descargar JSON, CSV y MIDI; reimportar en herramienta MIDI | Archivos válidos y cuarentenas explícitas | Conservar originales y revisar el registro | Pendiente |
| 16. Cancelación | Iniciar un trabajo y cancelarlo | Estado CANCELADO; sin resultado parcial como completado | Detener servicio y revisar procesos | Pendiente |
| 17. Reinicio | Reiniciar servicio y consultar trabajos | Completados preservados; interrumpidos identificados | Conservar datos y revisar logs | Pendiente |
| 18. Recuperación | `RUTA_PAQUETE/fm1-music-analizer/hybrid/rpi4/doctor.sh --output informe-fm1.json` | Informe sanitizado creado, sin credenciales ni audio | Revisar permisos y campos antes de compartir | Pendiente |

## Identidad TLS y red

Use el modo A: misma red privada, sin redirección de puertos. Cree un certificado para la IP o el nombre local exacto de la Pi, con esa identidad en Subject Alternative Name; compare su huella SHA-256 por consola o canal separado y confíe en él desde Android siguiendo el procedimiento propio del dispositivo. No publique la clave privada ni el token. Cambiar la IP sin actualizar el certificado invalida la identidad. El modo AP sigue pendiente: no configure DHCP, contraseñas ni NetworkManager automáticamente. La recuperación debe estar disponible por consola o Ethernet.

La prueba física, instalación limpia sin red, Dettato ARM64 y compatibilidad Android permanecen BLOCKED hasta obtener evidencia del dispositivo. Una inferencia válida no acredita precisión musical.

## Actualización conservadora

Con conexión disponible y desde ARM64, preparar un directorio nuevo con `rpi4/prepare-offline.sh DIRECTORIO_NUEVO`. Verificar licencias y comparar hashes por un canal confiable. No usar ruedas x86-64 en la Pi. La ruta ONNX parcial no supera necesariamente `pip check`; no se presenta como Basic Pitch oficial completo. Con el servicio detenido, verificar el ZIP de aplicación, extraerlo en un directorio nuevo y ejecutar su `rpi4/update.sh DIRECTORIO_EXTRAIDO`. Registrar el nombre del respaldo mostrado. Si falla la nueva aplicación, detener el servicio y ejecutar `rpi4/rollback.sh hybrid-backup-IDENTIFICADOR`. Ambos conservan configuración y trabajos; la pérdida eléctrica durante el intercambio requiere recuperación por consola y sigue sin probarse. Resultado físico: PENDIENTE.

## Fase 16C: reconocimiento del perfil parcial

Antes de la instalación offline, compare el SHA del ZIP con una fuente independiente y verifique el `SHA256SUMS` obtenido por canal fiable. El instalador devuelve 2 si únicamente falta TensorFlow en la instalación ONNX parcial; lea el aviso y no lo registre como PASS de `pip check` ni como instalación oficial completa. Si devuelve 1, corrija las incompatibilidades antes de continuar. Las pruebas realizadas en contenedor ARM64 no sustituyen los resultados físicos de la tabla anterior.

## Fase 16D: pruebas aplazadas

La Raspberry Pi 4 no está disponible físicamente en esta fase. No se requiere ninguna intervención del usuario hasta disponer del dispositivo. Los resultados ARM64 genéricos y el diagnóstico de caché no deben anotarse como PASS en la tabla física. Mantener el modo A como primer ensayo; modo AP sigue opcional. El TD-3-MO es únicamente una posible fuente analógica para pruebas posteriores, no una dependencia de instalación.
