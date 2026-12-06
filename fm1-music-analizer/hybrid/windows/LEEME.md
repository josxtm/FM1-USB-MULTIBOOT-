# FM1 MUSIC ANALIZER para Windows x64, experimental

Revisión de la auditoría 051. La plataforma objetivo es el MSI Windows x64 con 16 GB de RAM y GTX 1060 de 6 GB. El servicio reutiliza la cola, la interfaz web y el motor Dettato. La primera entrega de la auditoría 049 se conserva como referencia.

## Primera instalación

1. Instale CPython **3.12.10 x64** con el lanzador `py` y el runtime Microsoft Visual C++ x64 compatible con PyTorch. Use una cuenta estándar dedicada y un volumen NTFS local. Obtenga los prerrequisitos firmados de Python.org y Microsoft.
2. Compare `Get-FileHash .\archivo.zip -Algorithm SHA256` con el SHA-256 externo de la ejecución aprobada. Extraiga en una carpeta privada. Antes de ejecutar la instalación, desde la raíz extraída puede comprobar las entradas de `MANIFIESTO.sha256` con `py -3.12 -B windows\paquete.py check .`.
3. Abra `windows\INSTALAR.bat`. El asistente usa un payload CPU local si existe. Si falta, solicita permiso para descargar las ruedas y los pesos. También puede ejecutar `INSTALAR.bat --download` desde una consola. Para pasar directamente a la puesta en marcha, añada `--start`.

El asistente comprueba los hashes y el espacio disponible, instala en un entorno nuevo con `--no-index` y `--require-hashes`, valida dependencias y verifica el binario de PyTorch. Genera un token y un certificado HTTPS local en la carpeta privada. La pantalla final indica las ubicaciones del token y del certificado público. El ZIP contiene código y documentación. Las ruedas, los pesos y los prerrequisitos se obtienen por separado con sus avisos y licencias.

### Preparar en un equipo con red e instalar en otro offline

Desde el directorio `windows` del ZIP extraído, prepare el perfil en un equipo con red.

```bat
py -3.12 -I instalar.py prepare --profile cpu --payload "D:\Traslado\payload-cpu"
```

En el MSI, con los prerrequisitos ya instalados, traslade el ZIP verificado y el payload. Ejecute:

```bat
INSTALAR.bat --profile cpu --payload "D:\Traslado\payload-cpu"
```

La ruta `install` de `instalar.py` requiere el payload local. La ruta `setup` del BAT usa el mismo instalador. Al proporcionar un payload válido, la preparación con red se omite. Probar con la WAN desconectada permite comprobar el funcionamiento físico offline.

### Perfil CUDA independiente

Use `INSTALAR.bat --profile cu126 --download` o transfiera un payload preparado con `prepare --profile cu126`. Use `--profile cu126` también con `INICIAR.bat`, `DETENER.bat` y `DIAGNOSTICO.bat`. CPU y CUDA usan entornos, modelos, configuración, token y trabajos propios. Inicie un perfil a la vez con el puerto predeterminado 8765. `--root` permite indicar una ruta de instalación nueva para un perfil concreto.

PyTorch publica la variante 2.6.0 CUDA 12.6 para Windows. Su receta Windows v2.6.0 enumera SM 6.0 y 6.1 y NVIDIA identifica la GTX 1060 como Pascal SM 6.1. NVIDIA documenta que una GPU SM 6.1 puede ejecutar código binario SM 6.0. Esto respalda la candidatura documental. Falta comprobar el controlador y el código compilado durante la puesta en servicio física. Use un controlador NVIDIA para la GTX 1060 y la versión de Windows instalada, de la rama compatible con el runtime 12.6. La receta 12.6 Update 2 emplea el controlador de referencia 560.94. NVIDIA distingue el controlador correspondiente al Toolkit de la compatibilidad menor de la familia CUDA 12. El perfil usa el runtime de la rueda y conserva el fallo explícito ante incompatibilidad. [PyTorch 2.6.0](https://pytorch.org/get-started/previous-versions/#v260) · [Receta Windows v2.6.0](https://github.com/pytorch/pytorch/blob/v2.6.0/.ci/pytorch/windows/cuda126.bat) · [Controlador de referencia](https://github.com/pytorch/pytorch/blob/v2.6.0/.ci/pytorch/windows/internal/cuda_install.bat#L87) · [NVIDIA, GPU y compilación](https://developer.nvidia.com/cuda/gpus/legacy) · [Compatibilidad binaria CUDA 12.6](https://docs.nvidia.com/cuda/archive/12.6.3/cuda-c-programming-guide/index.html#binary-compatibility)

## Operación local y diagnóstico

- Ejecute `INICIAR.bat`. El valor predeterminado es `https://localhost:8765/` con certificado de 90 días para localhost y 127.0.0.1. Compare la huella SHA-256 que imprime el instalador con `DIAGNOSTICO.bat` y confíe explícitamente en el certificado público en un cliente que lo permita, o use una CA ya confiable para el cliente. El instalador conserva la configuración del firewall y del almacén de confianza.
- Abra la interfaz vía TLS verificado e introduzca el token local. Proteja el token, la clave TLS, los trabajos y los logs. Haga la primera prueba con un WAV sintético o autorizado y descargue JSON, CSV y MIDI. Ejecute `DETENER.bat` y reinicie para verificar que el resultado completado sigue disponible.
- `DIAGNOSTICO.bat` indica el perfil, versión, endpoint, huella y vigencia TLS, espacio, límite del Job y hashes de pesos. En el perfil CUDA muestra el controlador, VRAM y arquitecturas que informa PyTorch. Los resultados del sondeo CUDA se confirman con una inferencia separada en el MSI. Registre versión de controlador, SM, VRAM y resultado, con un WAV corto antes de usar una canción completa. Si el trabajo CUDA falla, revise el log autenticado antes de cambiar explícitamente al perfil CPU. La validación física GTX 1060 sigue pendiente.

Los perfiles predeterminados están en `%LOCALAPPDATA%\FM1Analyzer-WinExperimental-051` y `%LOCALAPPDATA%\FM1Analyzer-WinExperimental-051-cu126`. El archivo `instalacion.json` identifica el intento activo. El directorio `intento-<id>\private` contiene `config.json`, `token`, `jobs` y `runtime\service.log`.

## Puesta en servicio del MSI con tablet Android

1. Demuestre primero HTTPS local con CPU y el perfil destinado a la prueba. Detenga FM1. En `private\config.json` configure una IPv4 privada concreta del MSI. Use un nombre DNS o esa IP como SAN del certificado de LAN.
2. Instale en la tablet únicamente la confianza necesaria por un canal verificado, con la huella comprobada. Mantenga la clave privada en el MSI. Si se autoriza una regla de entrada, limítela al perfil Privado, al puerto elegido y a la IP de la tablet o a la subred dedicada. Mantenga el puerto fuera de Internet.
3. Reinicie e introduzca la URL HTTPS LAN en Android. Compruebe identidad del certificado, rechazo de acceso sin token, subida WAV, consulta y descarga. Repita con la WAN desconectada y mantenga la red local entre los dos equipos. Documente modelo y versión Android, Windows y controlador, huella, tiempos y resultado. Retire cualquier regla temporal que haya creado al acabar.

## Recuperar o volver a la entrega anterior

- Si el intento se interrumpe, repita el comando original con `--recover` y el mismo perfil, raíz y payload. Se crea otro intento. El intento anterior queda conservado y el servidor solo arranca desde el intento completo indicado por el registro.
- Una instalación lista rechaza reintentos y recuperaciones en la misma ruta. Un payload corrupto o espacio insuficiente detienen la instalación antes de crear un intento. Sustituya el archivo alterado por el payload verificado o libere el espacio indicado. Si el registro es ilegible o falta, elija otra ruta y conserve la anterior para diagnóstico.
- Para volver atrás, detenga FM1 y use el ZIP verificado de la entrega anterior con su ruta propia. Conserve los resultados deseados en una carpeta privada. Retire intentos abandonados de forma deliberada cuando haya comprobado que ya no tienen procesos de instalación activos. Elimine la confianza TLS y reglas temporales que usted haya creado si retira el servicio.

La prueba automatizada cubre Windows Server x64, instalación CPU desde payload verificado y HTTPS en loopback. Windows cliente, GTX 1060 física y tablet se verifican con el procedimiento anterior.
