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

## Preparación online y actualización reversible — fase 16B

`rpi4/prepare-offline.sh DIRECTORIO_NUEVO` prepara en ARM64 y con conexión ruedas para las versiones fijadas y un `SHA256SUMS`; necesita Python y herramientas de construcción compatibles. Debe utilizarse una ABI/glibc compatible con el destino, comprobar licencias de cada archivo y transferir el manifiesto por un canal de confianza. Sus hashes detectan cambios respecto al manifiesto y no acreditan por sí mismos su origen. El conjunto es una ruta ONNX parcial, sin TensorFlow, y el modelo debe obtenerse y verificarse por separado. La instalación offline solo está demostrada cuando exista una ejecución satisfactoria con aislamiento de red; consultar QA.

Para actualizar sin tocar configuración ni trabajos: verificar externamente el SHA del ZIP original, extraerlo en un directorio nuevo, detener el servicio y ejecutar el `rpi4/update.sh` del paquete extraído con la ruta del directorio extraído. El programa comprueba el manifiesto, rechaza enlaces y archivos no declarados y guarda el nombre de la copia anterior. Para restaurarla, detener el servicio y ejecutar `rpi4/rollback.sh hybrid-backup-IDENTIFICADOR`. Reiniciar manualmente después de verificar. El servicio debe estar realmente inactivo; si systemd no puede comprobarse se rechaza la operación. La verificación de hashes de un manifiesto no firmado no demuestra autenticidad: compare el SHA del ZIP mediante un canal externo confiable.

Los cambios de directorio son reversibles en caso de errores de proceso, pero no se ha verificado resistencia a pérdida eléctrica durante la ventana entre renombrados. Ante interrupción, conservar la copia `hybrid-backup-*` y recuperar por consola; no borrar trabajos. Actualización entre versiones reales y servicio systemd físico aún no probadas.

### Pruebas ARM64 de fase 16B

La ruta Basic Pitch ONNX parcial pasó [47551109622](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47551109622): instalación desde ruedas locales e inferencias sintéticas en contenedor ARM64 con red desactivada. No incluye TensorFlow, por lo que `pip check` falla, y no demuestra instalación oficial completa ni compatibilidad física. Dettato ejecutó un WAV sintético en [47551180155](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47551180155); el primer entorno tenía dos incompatibilidades de dependencias, cuya corrección requiere nueva validación. La memoria y tiempo del runner no son cifras de Pi 4. La prueba HTTPS usa localhost emulado y SAN verificado, no Android físico. Los paquetes de ruedas no se publican sin revisión de licencias.

La repetición Dettato [47551477760](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47551477760) empleó Torch 2.7.1 CPU, `sympy==1.14.0` y `decorator==5.3.2`, corrigió las incompatibilidades y obtuvo `pip check` limpio e inferencia sintética en ARM64 genérico. Sus dependencias se instalaron con red; la instalación offline y la operación Pi 4 física siguen pendientes.

## Fase 16C: perfil ONNX parcial y verificación de ruedas

El perfil ONNX de laboratorio conserva la dependencia oficial de TensorFlow sin modificar metadatos: `pip check` debe seguir informando FAIL si falta. `install-onnx-offline.sh` devuelve **2 / PARCIAL** cuando esa es la única incompatibilidad y explica cómo usar el entorno para evaluación; devuelve **1 / FAIL** ante cualquier otra incompatibilidad. El código 2 no es un PASS de instalación oficial completa. Requiere probar el dispositivo y verificar el modelo por separado.

`verify_wheelhouse.py` comprueba que cada `.whl` esté declarada exactamente una vez en `SHA256SUMS`, que no existan ruedas adicionales, enlaces ni rutas externas y que los hashes coincidan. El manifiesto debe recibirse por un canal de confianza: un hash no autenticado no garantiza procedencia. Las ruedas se preparan en ARM64 con la misma versión de Python y ABI que el objetivo; la prueba previa usó CPython 3.12 y glibc de Debian Bookworm, no demuestra compatibilidad con el Python que venga instalado en cada Raspberry Pi OS. No sustituir el Python del sistema.

### Dettato offline y límite de memoria — fase 16C

[CI 47556576001](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47556576001) preparó ruedas y pesos autorizados online y luego instaló Dettato en un venv ARM64 nuevo, sin red exterior; `pip check` fue limpio y se ejecutó una señal sintética. En el mismo backend, Basic Pitch → Dettato → Basic Pitch terminaron secuencialmente. El cgroup del contenedor alcanzó el límite de 2,5 GiB y acumuló eventos `memory.events.max`, aunque no hubo OOM ni swap. El pico incluye todo el contenedor, caché y preparación; no garantiza funcionamiento con 4 GB físicos. Los scripts `prepare-dettato-offline.sh` e `install-dettato-offline.sh` preparan por separado las ruedas y el entorno de Dettato; los pesos se obtienen mediante `fetch_dettato.py` desde fuentes oficiales, verificando hashes. Su prueba integrada se registra por separado. Revisar ABI, licencias y procedencia antes de trasladar archivos; no mezclar con las ruedas Basic Pitch.

## Fase 16D: diagnóstico, sin cambio de precisión

En el contenedor ARM64 [47565622115](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47565622115), los contadores por etapas muestran caché de archivos elevada tras preparar dependencias y el límite de 2,5 GiB alcanzado durante la etapa de inferencia directa. El pico es acumulado y no se atribuye íntegramente al motor. No se ha demostrado una optimización de memoria ni margen físico suficiente. El dispositivo está temporalmente indisponible; se aplazan únicamente las pruebas físicas.

La RC2 añade `compare_engines.py` para diagnóstico de dos archivos verificados sobre el mismo WAV, sin unión automática, y `practice_transfer.py` para transferencia local propuesta con relojes separados; ver `PRACTICE-TRANSFER.md`. Ninguno certifica mejora de precisión o compatibilidad de firmware. El TD-3-MO se considera una posible fuente analógica futura y no es una dependencia.

## Fase 16E: canciones completas y límites

Basic Pitch se ejecutó sobre tres canciones completas en x86-64; no hay referencias exhaustivas para calcular precisión. En un contraste de Trilithon con activaciones mapeadas, el RSS mediano fue menor pero hubo carga concurrente y faltan controles de exportación e independencia: la ruta continúa experimental y desactivada. Dettato de la canción completa estaba en ejecución al registrar el informe; una observación puntual x86 de varios GiB de RSS no es prueba de capacidad en Pi. El CI de paridad con cuatro WAV sintéticos idénticos mostró pequeñas diferencias numéricas y de PCM remuestreado; ver `ARM64-MEMORY-OPTIMIZATION-16E.md`. No se solicita uso físico de Pi/Android durante esta fase.
