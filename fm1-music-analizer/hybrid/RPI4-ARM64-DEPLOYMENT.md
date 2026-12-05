# Despliegue experimental Raspberry Pi 4 ARM64 v0.1.0

Fecha UTC: 2026-12-05. Objetivo: Raspberry Pi 4 Model B, 4 GB, Cortex-A72 y Raspberry Pi OS Lite 64 bits; control desde tablet Android por red local. **Estado: prototipo no certificado. No se ha instalado ni ejecutado en ARM64 o una Raspberry física.** La Pi 5 solo es alternativa futura. No se modifican FM1 PRACTICE, firmware ni red durante la instalación. Las correcciones musicales y selección automática siguen bloqueadas.

## Seguridad y alcance

El servicio usa un token aleatorio de al menos 32 caracteres, archivos privados y directorio de trabajos 0700. Escucha por defecto solo en `127.0.0.1`. Para control desde tablet se debe configurar una dirección IP privada específica de la Pi, no `0.0.0.0`, y proporcionar certificado y clave TLS locales; el servidor rechaza acceso LAN sin TLS. La tablet debe confiar en ese certificado mediante un canal seguro. No abrir puertos al exterior. El servicio no usa CDN ni servicios externos. La revisión de seguridad independiente, firewall y pruebas en red física están pendientes; no usar con datos sensibles hasta completarlas.

## Instalación y configuración

1. En la Pi, comprobar arquitectura `uname -m`, Python, glibc, memoria, espacio y dependencias con `rpi4/doctor.sh`. La matriz `RPI4-COMPATIBILITY-MATRIX.json` distingue wheels identificados de ejecución física: el wheelhouse x86-64 **no funciona** en ARM64. Preparar previamente un entorno ARM64 y modelos autorizados por separado; Basic Pitch 0.4.0 declara TensorFlow, ausente de la instalación ONNX parcial probada en x86. No modificar metadatos para ocultarlo.
2. Desde el paquete extraído y como usuario sin privilegios, ejecutar `FM1_PYTHON=/ruta/venv/bin/python fm1-music-analizer/hybrid/rpi4/install.sh`. Comprueba ARM64, espacio y dependencias antes de copiar; rechaza instalación existente. El instalador solo escribe en el directorio del usuario, genera token/configuración y no activa servicio ni modifica red. Todavía no ha sido probado en Pi real.
3. Editar `~/.config/fm1-analizer/config.json`: rellenar `engines.basic-pitch` o `engines.dettato` con `model` (ruta local), `sha256` y `python` (intérprete del entorno de ese motor). Para Dettato, `model` es el manifiesto local del motor; el pipeline verifica los pesos declarados. Los campos `engines` vacíos impiden comenzar análisis. Para LAN, configurar `bind` con IP privada específica y `tls_cert`/`tls_key` con archivos propios. No guardar tokens en el navegador.
4. Ejecutar `systemctl --user daemon-reload` y después `rpi4/start.sh`; consultar `rpi4/status.sh` y `rpi4/doctor.sh`. Abrir `https://IP_PRIVADA:8765/` en la tablet después de confiar en el certificado. También se puede ejecutar el servidor manualmente como usuario sin privilegios con `server.py --config ...`. La interfaz informa etapas reales, no porcentajes inferidos.

El instalador no descarga ruedas ni modelos y no crea una imagen IMG. No se ha ensayado instalación limpia ARM64, arranque systemd ni acceso de tablet física.

## Recursos, datos y recuperación

Solo hay un trabajo neuronal activo: cada análisis usa un proceso independiente, que se libera al terminar; no se mantienen Basic Pitch y Dettato juntos. El límite inicial es 2,5 GiB de espacio de direcciones por proceso, configurable con `analysis_address_space_bytes`. La unidad systemd también declara `MemoryMax=2,5 GiB` y `MemorySwapMax=0` para todo el servicio **si el sistema/cgroup del usuario lo aplica**; eso debe comprobarse en la Pi con `systemctl --user show fm1-analizer.service -p MemoryCurrent -p MemoryMax -p MemorySwapMax`. RLIMIT_AS no equivale a RSS y puede rechazar modelos con memoria virtual reservada, aunque quepan físicamente. No desactivar el límite ni bajar precisión para forzar un PASS.

Antes de iniciar se comprueba RAM disponible, espacio y temperatura cuando hay lectura; durante análisis se controlan espacio y temperatura. Si no se conoce temperatura o throttling se informa como desconocido. La CPU se estima entre muestras `/proc/stat`; el RSS mostrado corresponde al proceso principal, no a un agregado de descendientes. No se ha demostrado protección OOM completa ni umbrales adecuados para Pi 4. No usar swap intensiva como solución. Si falta espacio, memoria o temperatura supera el límite, se rechaza o detiene el trabajo. Una interrupción del servicio marca trabajos pendientes como `interrupted`; no reanuda ni simula resultados. La cancelación detiene el grupo de procesos, preserva entrada y elimina temporales conocidos. El usuario puede borrar un trabajo terminado desde la interfaz.

La validación de ZIP del backend comprueba estructura y CRC; no sustituye la evaluación musical ni acredita procedencia. No usar el consenso experimental como sustituto del motor seleccionado. Conservar copias de trabajos privados fuera de la Pi antes de probar.

## Redes y reversión

Modo A: Pi y tablet en la misma red Wi-Fi privada; configurar manualmente IP/TLS en el servicio. Modo B: punto de acceso propio `FM1-ANALIZER` queda **pendiente** de implementación y validación física; este paquete no toca NetworkManager, DNS, particiones ni bootloader. Si falla la red, recuperar por consola o Ethernet y restaurar la configuración previa del sistema, no regenerarla automáticamente.

`rpi4/stop.sh` detiene el servicio. `rpi4/uninstall.sh` pide confirmación y retira solo la copia del programa y la unidad de usuario; conserva configuración, token y trabajos para recuperación. El wheelhouse, modelos y maestro privado no se distribuyen en este paquete. Ejecutar `rpi4/doctor.sh` como diagnóstico único y compartir sus resultados sin publicar el token ni rutas sensibles.

El cerrojo de servicio impide dos instancias que usen **el mismo** directorio de trabajos; no impide que otro usuario o instancia use un directorio diferente. En ejecución manual, una caída abrupta del servidor puede dejar un proceso hijo: verificar y detenerlo antes de reiniciar. El aislamiento completo por grupo depende de la unidad systemd y del cgroup del dispositivo, aún no probados. El instalador prepara una copia temporal y revierte los archivos nuevos si un paso falla; nunca debe ejecutarse como root.

## Avances de ingeniería de fase 16 — 2026-12-05 UTC

El ejecutor Ubuntu ARM64 genérico [47548986409](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47548986409) instaló el conjunto ONNX parcial y ejecutó Basic Pitch real sobre señales sintéticas. `pip check` informó que falta TensorFlow, declarado por Basic Pitch 0.4.0. Esto no es una instalación integral ni una prueba en Raspberry Pi OS o Pi 4. Dettato ARM64, wheelhouse completo, instalación física, sistema y red de tablet siguen BLOCKED. La referencia anterior a ausencia de cualquier ejecución ARM64 queda sustituida por esta evidencia limitada.

`rpi4/install-onnx-offline.sh WHEELHOUSE VENV_NUEVO --accept-partial-onnx` comprueba hashes, crea un entorno nuevo y utiliza `--no-index`. Exige preparar previamente los paquetes ARM64 autorizados y `SHA256SUMS`; si `pip check` falla, muestra el fallo y termina con error, dejando el entorno aislado para inspección. No se ha demostrado una instalación ARM64 offline desde cero. El hash del wheelhouse asegura integridad respecto al manifiesto recibido, no autenticidad de su origen.

El servidor comprueba ahora el contenido, esquema y reimportación de las exportaciones antes de marcar un trabajo como completo. El diagnóstico de cgroup es informativo; `RLIMIT_AS` sigue limitando espacio virtual y no equivale a RSS. El script de diagnóstico `rpi4/doctor.sh --output informe.json` no lee configuración ni trabajos. Consulte `RPI4-COMMISSIONING-PROTOCOL.md`. La prueba de certificación TLS real, auditoría de seguridad independiente y protección frente a pérdida eléctrica en hardware están pendientes.
