# FM1 MUSIC ANALIZER — Windows MSI x86-64

Fecha UTC: 2026-12-06. Plataforma objetivo: MSI Windows x86-64, 16 GB RAM, NVIDIA GTX 1060, 6 GB VRAM, Pascal SM 6.1; tablet Android por red local. Raspberry Pi y ARM64 pasan a histórico; no se han probado físicamente ni se borran sus resultados.

## Estado y límites

El motor admite selección explícita `--device cpu` o `--device cuda` para Dettato. CPU es predeterminado; CUDA nunca sustituye silenciosamente CPU ni modifica el umbral musical. La ruta CUDA comprueba runtime PyTorch anterior a CUDA 13, GPU disponible, capacidad mínima y código de compilación compatible con Pascal; exige VRAM libre y aplica una reserva conservadora al asignador de PyTorch. Este límite no cubre toda la memoria CUDA y no garantiza que canciones completas entren en 6 GB. Un error u OOM debe fallar sin publicar resultados incompletos. No se ha medido CUDA ni paridad en GTX 1060.

La prueba GitHub Windows prevista es x86-64 CPU, no una prueba física del MSI ni de GPU. La compatibilidad real depende del controlador y de que la distribución de PyTorch incluya código SM compatible; se comprueba en tiempo de ejecución, no se presupone. CUDA 13 no se admite. Basic Pitch sigue siendo la ruta ONNX parcial documentada; su CUDA no se declara validado.

**Backend y tablet: BLOCKED en Windows** hasta sustituir y probar por plataforma `fcntl`, `resource`, `prctl`, señales/grupos de procesos, permisos y diagnóstico `/proc`. No se recomienda ejecutar el servidor Linux sin adaptar, ni exponerlo por LAN. Mantener TLS y autenticación para la futura conexión; no desactivar el certificado. El servidor Linux, los datos de trabajos, Dot, PRACTICE y el maestro privado no se modifican por este cambio de plataforma.

**Instalación offline completa, GPU física y comparativa CPU/CUDA: BLOCKED/SKIPPED** hasta contar con dependencias Windows y pesos legítimos verificados y pruebas específicas. No se exige ahora al usuario intervención en hardware. `confidence:null`, `BLOCKED_FOR_SELECTION`; no se publica una versión maestra ni se activa ningún corrector rechazado.

## MA-MSI-CJOS-004 · F06 · preparación virtual

Base `11f2a9a79dad46ec893cc629e13baecda4665cef`. Alcance Dettato 2.0.1. No se toca el motor, la selección musical, la investigación de percusión ni el servidor. CPU es la vía candidata. GPU Pascal bloqueada por la política conservadora de compatibilidad que se explica abajo. `confidence:null`, `BLOCKED_FOR_SELECTION`.

### Paquetes Windows

En Linux se descargaron wheels CPython 3.12 win_amd64 y universales. Cada perfil contiene 42 comunes de PyPI y un torch 2.6.0 del índice PyTorch correspondiente. Se cotejaron los 42 SHA con PyPI JSON y ambos torch con los enlaces SHA-256 del índice oficial. [CPU](windows-cpu.json) y [CUDA](windows-cu124.json) documentan nombre, tamaño, licencia declarada, avisos disponibles y hashes. Los locks [CPU](windows-cpu.txt) y [CUDA](windows-cu124.txt) son entradas de pip con hashes. Preservar todos los avisos y revisar las licencias de componentes incluidos, especialmente CUDA y cuDNN de NVIDIA. La licencia BSD de torch no concede por sí sola derechos sobre esas DLL. El expediente de código no redistribuye binarios ni modelos.

Desde esta carpeta, en máquina de preparación con Python 3.12 y packaging, elegir cpu o cu124. Los comandos PowerShell siguientes materializan una carpeta transferible. Comprobar el código de salida de cada comando antes de continuar.

```powershell
$p = 'cpu'
python -m pip download --only-binary=:all: --platform win_amd64 --python-version 312 --no-deps --require-hashes --extra-index-url "https://download.pytorch.org/whl/$p" -r "windows-$p.txt" -d "wheels-$p"
python msi_wheels.py "wheels-$p" $p
```

En Windows x64 con Python 3.12, runtime VC++ x64 y carpeta local NTFS privada, sin red, usar un venv vacío por perfil. Copiar antes los wheels, este árbol y los pesos autorizados de [DETTATO-MANIFEST.json](DETTATO-MANIFEST.json) junto a su manifest.json idéntico. El pipeline comprueba los ocho archivos. No mezclar perfiles ni cambiar el proveedor ante un error.

```powershell
$p = 'cpu'
py -3.12 -m venv ".env-$p"
$py = ".env-$p\\Scripts\\python.exe"
& $py -m pip install --no-index --find-links "wheels-$p" --require-hashes -r "windows-$p.txt"
& $py -m pip check
& $py msi_wheels.py "wheels-$p" $p
& $py msi_backend.py cpu C:\Private\MSI C:\Private\weights\manifest.json
```

Exigir directorio de trabajo ya existente, de acceso exclusivo del usuario y sin redirecciones. Resultado nuevo en cpu/ con WAV, ZIP y summary.json. Si existe, elegir otra raíz. Para retirar el ensayo basta conservar el informe y retirar los venv y directorios de ensayo propios. El workflow Windows existente se adaptó solo en la rama aislada. Necesita red para preparar entradas y suficiente RAM. No se disparó CI.

### Guardas y límites

- La entrada nativa es estéreo PCM16 a 48 kHz, dos segundos, tono y transitorios deterministas. SHA-256 `ec2d5c4bf81b07c683e099a7de69b3422c0c667746d6f80462e450b605877143`. Dettato exige fuente de al menos 40 kHz para batería. La prueba Windows observa el retorno efectivo de DrumTranscriber con 88200 muestras a 44,1 kHz y modelo elegido, incluso sin golpes. Solo tras validar integridad e identidades se renombra el directorio temporal.
- Se admite RAM visible desde 15 GiB para el equipo nominal de 16 GB, con 11 GiB libres y límite de compromiso del Job de 10 GiB. Valores de seguridad propuestos, sin calibración en MSI. Reutiliza cuda_device.configure (reserva 512 MiB, mínimo libre 1536 MiB, asignador hasta 80%). El perfil cuda requiere cu124, GTX 1060 SM 6.1, 6 GiB visibles, código compatible, operador y sincronización. Una fracción del asignador no limita toda la VRAM.
- Dettato 2.0.1 usa autocast BF16 en drums/infer.py, transcriber/core.py y grouper/core.py, y conversión explícita de GRU en transcriber/model.py. SM 6.1 carece de BF16 nativo. Se rechaza emulación mediante is_bf16_supported(including_emulation=False). Es una decisión preventiva, no un fallo medido en GPU. Sin sustitución por FP16/FP32 ni fallback. Para una eventual paridad autorizada exigir mismo WAV, hashes de modelos y parámetros, y contrastar los archivos de eventos y cuarentena. Paridad no ejecutada.
- rpi4/server.py y release_manager.py usan flock y permisos POSIX. worker.py depende de prctl y RLIMIT_AS, server.py de killpg, /proc, cgroups y temperatura Linux. msi_backend.py sustituye para este ensayo el bloqueo por msvcrt, memoria por GlobalMemoryStatusEx y ciclo de vida por Job Object, proceso suspendido antes de asignar, terminación al cerrar y timeout. No equivale al servidor completo. Pendientes ACL y puntos de reanálisis de toda la ruta, aislamiento del servicio, telemetría térmica, actualizador, cancelación nativa, limpieza tras muerte y pruebas de TLS/autenticación. Ningún listener ni cambio de red.

### Evidencia

[Registro](MSI-004.log). 4/4 guardas previas y 9/10 del delta, un skip Windows. CPU Linux real, lectura, remuestreo y características de batería reales con módulos de predicción simulados. Simulación de proveedor, memoria y Job Object. Verificación estática de 43/43 wheels por perfil. No se ejecutaron Windows, GPU, instalación Windows, inferencia con pesos ni paridad. Para repetir únicamente las guardas usar unittest discover -s tests -p test_msi.py -v en el entorno CPU y test_cuda_device.py por separado. El proveedor de pesos no está incluido en la preparación offline.
