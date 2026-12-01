# Arquitectura y alcance implementado

~~~mermaid
flowchart LR
  A[Android: variante de catálogo] --> S[FM1DATA / FM1 / FIRMWARES]
  S --> P[Zero W: catálogo HTTP]
  M[Android: navegador] --> P
  F[FM-1: identificación USB] --> P
  T[Planificador simulado] -. no conectado .-> P
~~~

El diagrama describe código y diseño; no acredita el montaje ni una transmisión física.

| Componente | Código inspeccionado y límites |
|---|---|
| [prepare_variant.py](android/prepare_variant.py) | Materializa variante sobre upstream e401bc4788547f4141fa50df13de37db7523736f. Cambia identificador a com.josxtm.fm1managerusb.zero; prepara FIRMWARES, verifica ZERO.ID y usa nombres SHA-256. No constituye APK verificada. |
| [build.sh](image/build.sh) | Genera imagen desde base Trixie armhf fijada 2026-10-06, valida hash de origen, reserva área de sistema y FM1DATA FAT32, configura cuenta previa y servicio. Salida prevista FM1-Zero-W.img.xz y su SHA-256. |
| [start-network.sh](image/start-network.sh) | AP FM1-Zero, 2,4 GHz, NetworkManager, WPA2, IP 10.42.0.1; lee clave privada de tarjeta o la genera por unidad, guarda fases en ARRANQUE.TXT. No garantiza arranque en placa física. |
| [catalog_server.py](zero/catalog_server.py) | HTTP GET /, catálogo .fwsc, SHA-256, rechazo de enlaces simbólicos y copias con nombre hash no coincidente. Compatibilidad e instalación bloqueadas. Lee sysfs para identificar WL82 UBOOT1.00; identidad de flash pendiente. |
| [sector_plan.py](simulation/sector_plan.py) | Plan y comprobación con un dispositivo abstracto y perfiles explícitos; tests con memoria simulada. No es transporte USB ni autorización de escritura. |

## Separación de red y datos
La Wi-Fi pertenece a la Raspberry Pi, no activa la radio interna del sintetizador. El navegador consulta el servidor local de la Zero; no se ha verificado funcionamiento offline en montaje real. El servicio se configura para iniciarse con NetworkManager y FM1DATA. El servidor actual no implementa API de subida, confirmación, grabación, recuperación de trabajos ni apagado.

La cuenta Linux preconfigurada evita depender del flujo interactivo previsto; su contraseña aleatoria se descarta, y no debe confundirse con la clave Wi-Fi. El código ajusta PMF por compatibilidad documentada en comentario; no hay prueba física propia que confirme que resuelve el SSID ausente. El catálogo HTTP carece de autenticación de sesión en esta edición; mantener red local privada, no exponer a internet ni guardar credenciales en GitHub.

La imagen fija tamaño 31.500.000.256 bytes. Distinguir capacidad nominal de la tarjeta y capacidad real. Grabar una imagen borra su contenido; los documentos existentes describen el procedimiento, no autorizan grabación por esta revisión. [Guion](GUION.md) · [Primer arranque](PRIMER-ARRANQUE.md) · [Pruebas](TESTING.md).
