# FM1 MUSIC ANALIZER — Windows MSI x86-64

Fecha UTC: 2026-12-06. Plataforma objetivo: MSI Windows x86-64, 16 GB RAM, NVIDIA GTX 1060, 6 GB VRAM, Pascal SM 6.1; tablet Android por red local. Raspberry Pi y ARM64 pasan a histórico; no se han probado físicamente ni se borran sus resultados.

## Estado y límites

El motor admite selección explícita `--device cpu` o `--device cuda` para Dettato. CPU es predeterminado; CUDA nunca sustituye silenciosamente CPU ni modifica el umbral musical. La ruta CUDA comprueba runtime PyTorch anterior a CUDA 13, GPU disponible, capacidad mínima y código de compilación compatible con Pascal; exige VRAM libre y aplica una reserva conservadora al asignador de PyTorch. Este límite no cubre toda la memoria CUDA y no garantiza que canciones completas entren en 6 GB. Un error u OOM debe fallar sin publicar resultados incompletos. No se ha medido CUDA ni paridad en GTX 1060.

La prueba GitHub Windows prevista es x86-64 CPU, no una prueba física del MSI ni de GPU. La compatibilidad real depende del controlador y de que la distribución de PyTorch incluya código SM compatible; se comprueba en tiempo de ejecución, no se presupone. CUDA 13 no se admite. Basic Pitch sigue siendo la ruta ONNX parcial documentada; su CUDA no se declara validado.

**Backend y tablet: BLOCKED en Windows** hasta sustituir y probar por plataforma `fcntl`, `resource`, `prctl`, señales/grupos de procesos, permisos y diagnóstico `/proc`. No se recomienda ejecutar el servidor Linux sin adaptar, ni exponerlo por LAN. Mantener TLS y autenticación para la futura conexión; no desactivar el certificado. El servidor Linux, los datos de trabajos, Dot, PRACTICE y el maestro privado no se modifican por este cambio de plataforma.

**Instalación offline completa, GPU física y comparativa CPU/CUDA: BLOCKED/SKIPPED** hasta contar con dependencias Windows y pesos legítimos verificados y pruebas específicas. No se exige ahora al usuario intervención en hardware. `confidence:null`, `BLOCKED_FOR_SELECTION`; no se publica una versión maestra ni se activa ningún corrector rechazado.
