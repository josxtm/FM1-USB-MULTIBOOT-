# FM1 MUSIC ANALIZER — Windows MSI x86-64

Fecha UTC: 2026-12-06. Plataforma objetivo: MSI Windows x86-64, 16 GB RAM, NVIDIA GTX 1060, 6 GB VRAM, Pascal SM 6.1; tablet Android por red local. Raspberry Pi y ARM64 pasan a histórico; no se han probado físicamente ni se borran sus resultados.

Para el asistente de instalación, el informe de rendimiento y la revisión publicada, consulte la [auditoría 051](WINDOWS-INSTALLATION-051-RESULT.md).

## Estado y límites

El motor admite selección explícita `--device cpu` o `--device cuda` para Dettato. CPU es predeterminado; CUDA nunca sustituye silenciosamente CPU ni modifica el umbral musical. La ruta CUDA comprueba runtime PyTorch anterior a CUDA 13, GPU disponible, capacidad mínima y código de compilación compatible con Pascal; exige VRAM libre y aplica una reserva conservadora al asignador de PyTorch. Este límite no cubre toda la memoria CUDA y no garantiza que canciones completas entren en 6 GB. Un error u OOM debe fallar sin publicar resultados incompletos. No se ha medido CUDA ni paridad en GTX 1060.

La prueba GitHub Windows prevista es x86-64 CPU, no una prueba física del MSI ni de GPU. La compatibilidad real depende del controlador y de que la distribución de PyTorch incluya código SM compatible; se comprueba en tiempo de ejecución, no se presupone. CUDA 13 no se admite. Basic Pitch sigue siendo la ruta ONNX parcial documentada; su CUDA no se declara validado.

El servidor compartido se inicia desde `rpi4/server.py` también en Windows. En Windows requiere TLS para loopback y LAN, además de token para la API. La validación en runner cubre loopback; la conexión LAN a la tablet sigue pendiente.

**Instalación offline completa, GPU física y comparativa CPU/CUDA: BLOCKED/SKIPPED** hasta contar con dependencias Windows y pesos legítimos verificados y pruebas específicas. No se exige ahora al usuario intervención en hardware. `confidence:null`, `BLOCKED_FOR_SELECTION`; no se publica una versión maestra ni se activa ningún corrector rechazado.

## Relevo CODEX JAV — integridad del manifiesto

Base `11f2a9a79dad46ec893cc629e13baecda4665cef`, rama de trabajo `feat/fm1-music-analizer-codexjav`. En Windows Server 2022 x86-64, la instalación y la verificación de pesos pasaron. La inferencia se detuvo con `ValueError: model or manifest SHA-256 mismatch`: el manifiesto con CRLF produjo `3ead2fa3628eaa1f52996caa909386e4948f87db3a59389cc202f145e12e353c`. [CI 47644068806](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47644068806)

La regla `-text` en `.gitattributes` se aplica únicamente a `fm1-music-analizer/hybrid/DETTATO-MANIFEST.json`. Git conserva los bytes del blob y el SHA-256 fijado `0aaffa4a736ec77bd4085903f7fa08aad3db5b5109b84266623bcee888fd9e52`. En un checkout de prueba con `core.autocrlf=true`, se reprodujo el hash CRLF antes de aplicar la regla y se comprobó el hash original y la igualdad byte a byte después de aplicarla. El pipeline conserva la comprobación del manifiesto y de los pesos.

Punto de reanudación: ejecutar `gh workflow run fm1-windows-engine.yml --ref feat/fm1-music-analizer-codexjav` y comprobar el SHA de la ejecución y el resultado del job `windows-cpu`. La adaptación del backend comienza tras el PASS de esta prueba.

El primer reintento verificó el SHA original e infirió una nota con Dettato CPU. La generación del resumen falló con `PermissionError: [WinError 32]` al eliminar el temporal abierto. El escritor cierra ahora el temporal tras sincronizarlo, publica con el mismo enlace duro exclusivo y limpia en caso de éxito o error. La prueba local comprueba publicación, rechazo de sobrescritura y limpieza. [CI 47691903988](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47691903988)

El reintento sobre `0ce60d41361503402dbb1a09b041f395e1e4847f` pasó instalación, comprobación de pesos, inferencia Dettato CPU, validación del resumen y cuatro pruebas unitarias de selección de dispositivo. La regresión ligera local en Linux dio 145 PASS y una prueba ONNX optativa omitida. [CI 47692250645](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47692250645)

## Primer avance del backend Windows

El lanzador `windows_worker.py` asigna el intérprete suspendido a un Job Object antes de reanudarlo. El Job limita la memoria comprometida del árbol y termina sus procesos al perder el último identificador. El comando existente `rpi4/run_engine.py` conserva la verificación de WAV, modelo y exportaciones, y acepta `--device cpu|cuda` con CPU por defecto. El CI Windows reutiliza los pesos y el WAV sintético de la prueba del motor para comprobar también ese comando dentro del Job Object. El límite de 6 GiB de la prueba corresponde a memoria comprometida del proceso y sus descendientes.

El lanzador necesita `pywin32==311` para Windows x64. El resumen y el ZIP se escriben en un sistema de archivos local compatible con enlaces duros, como NTFS. La prueba prepara las dependencias y pesos con red y ejecuta la inferencia con `HF_HUB_OFFLINE=1`. Sigue pendiente validar la instalación offline desde cero.

El primer CI ampliado pasó la inferencia directa y las siete pruebas de dispositivo y resumen. El lanzador falló al crear el Job Object porque la conversión de texto de PyWin32 311 rechazó `None`. El lanzador usa ahora un nombre único por invocación. Ningún trabajador arrancó en ese intento. [CI 47692713936](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47692713936)

El reintento sobre `89d18e718b259aacdeac542c6f9b36c50cc4fd0b` pasó en Windows Server 2022 x64. La prueba nativa confirmó el rechazo de una asignación por el límite de memoria, la cancelación explícita y el cierre de un descendiente al terminar el proceso padre. Dettato CPU produjo y verificó el ZIP y el resumen desde el trabajador existente. El job verificó el SHA original del manifiesto y completó diez pruebas unitarias. La regresión local en Linux dio 145 PASS, tres omitidas por requerir Windows y una ONNX optativa omitida. [CI 47693075108](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47693075108)

El siguiente punto de reanudación es conectar el lanzador a la cola existente del servidor, validar permisos NTFS y bloqueo del directorio de trabajos, y probar cancelación y recuperación mediante HTTP loopback. La puesta en servicio LAN requiere conservar autenticación y TLS. La prueba CUDA queda pendiente en el MSI / GTX 1060.

## Benchmark de memoria 16N

La ejecución `47642931040` terminó correctamente y publicó únicamente métricas sanitizadas. Se revisó el log y la publicación del artefacto `15986008328`. El proxy de Cloud rechazó la descarga del ZIP y el acceso al host de descarga no fue aprobado, por lo que las cifras internas siguen pendientes de comprobación en este relevo. Se mantiene la decisión de descartar `memmap` por el aumento del pico de memoria total comunicado en el relevo. [Benchmark 47642931040 y artefacto 15986008328](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47642931040/artifacts/15986008328)

## Servidor y cola Windows — fase CODEX JAV

Referencia inicial `5c1989e8c7594e9d640886fb8c6eb713a778b85b`. El servidor compartido conserva la API y la cola secuencial. Para cada análisis Windows usa el Job Object con un límite predeterminado de 6 GiB de memoria comprometida. El Job termina al cancelar o al finalizar el proceso servidor. El reinicio recupera metadatos duraderos, marca los trabajos activos o en cola como interrumpidos y conserva los resultados completados. Solo se habilita descarga tras validar el ZIP, el manifiesto y el dispositivo efectivo.

### Puesta en marcha local

Usar Python x64 y las dependencias Dettato y QA de la ruta Windows, incluido `pywin32==311`. Desde la raíz del repositorio, crear un directorio dedicado con ACL protegida en un volumen NTFS local.

```powershell
$fm1Data = Join-Path $env:LOCALAPPDATA 'FM1Analyzer'
python fm1-music-analizer/hybrid/rpi4/backend_files.py $fm1Data
python -c "import pathlib,secrets,sys; p=pathlib.Path(sys.argv[1]); f=p.open('x',encoding='ascii'); f.write(secrets.token_urlsafe(36)); f.close()" (Join-Path $fm1Data 'token')
```

Crear `config.json` y la clave TLS dentro de ese directorio para que hereden la ACL. Usar un certificado de confianza para el cliente y con el nombre que se usará al conectar. Configuración de ejemplo con rutas ilustrativas y SHA del manifiesto fijado.

```json
{
  "bind": "127.0.0.1",
  "port": 8765,
  "token_file": "C:/ruta/FM1Analyzer/token",
  "data_dir": "C:/ruta/FM1Analyzer/jobs",
  "tls_cert": "C:/ruta/FM1Analyzer/server.crt",
  "tls_key": "C:/ruta/FM1Analyzer/server.key",
  "windows_job_memory_bytes": 6442450944,
  "engines": {
    "dettato": {
      "model": "C:/ruta/modelos/manifest.json",
      "sha256": "0aaffa4a736ec77bd4085903f7fa08aad3db5b5109b84266623bcee888fd9e52",
      "device": "cpu"
    }
  }
}
```

```powershell
python fm1-music-analizer/hybrid/rpi4/server.py --config (Join-Path $fm1Data 'config.json')
```

El directorio padre de los trabajos y los contenedores de configuración, token y clave deben ser privados. Se admiten ACL para la cuenta del servicio, SYSTEM y Administradores locales. Usar una cuenta de Windows dedicada con acceso al intérprete y los modelos. El servidor rechaza puntos de reanálisis y archivos privados con enlaces duros adicionales. La exclusión en Windows usa bloqueo de rango en `.service.lock`. Los temporales de metadatos se cierran y sincronizan antes del reemplazo. Las exportaciones se publican de forma exclusiva con enlaces duros en NTFS.

CPU es el valor predeterminado. Para solicitar CUDA, cambiar `engines.dettato.device` a `cuda` y reiniciar el servidor. Un error de CUDA deja el trabajo en `failed` y el diagnóstico queda en el registro autenticado. La prueba CPU de CI comprueba este fallo explícito.

### Evidencia y reanudación

El código probado corresponde a `2137a607c33e40ae35f4dc142a83ebe0879da2c8`. En Windows Server 2022 x64 pasaron diez pruebas unitarias, la inferencia directa y la prueba del servidor. El servidor rechazó la DACL pública, el enlace duro adicional y la junction del fixture. Exigió TLS, rechazó una identidad de certificado incorrecta y una API sin token válido. Dettato CPU produjo un evento sobre el WAV sintético y el cliente descargó JSON, CSV, MIDI e informe. Se comprobaron la exclusión entre dos servidores, la cancelación activa y en cola, la recuperación de un trabajo interrumpido y la persistencia del resultado completado. La solicitud CUDA falló de forma explícita con PyTorch CPU y sin publicar resultados. [CI Windows 47694869578](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47694869578)

La suite ligera Linux dio 145 PASS y cuatro omisiones previstas, tres por requerir Windows y una ONNX optativa. El arranque local de la entrada real del servidor en Linux respondió por HTTPS con 401 sin token y 200 con token. [CI Linux 47694869432](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47694869432)

Punto de reanudación tras auditoría. Validar en el MSI físico la instalación offline desde cero, CUDA en la GTX 1060 y acceso HTTPS LAN desde la tablet con el certificado de despliegue. Los resultados actuales corresponden a un runner Windows CPU y loopback.
