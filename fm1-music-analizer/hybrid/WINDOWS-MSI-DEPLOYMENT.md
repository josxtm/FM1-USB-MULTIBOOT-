# FM1 MUSIC ANALIZER — Windows MSI x86-64

Fecha UTC: 2026-12-06. Plataforma objetivo: MSI Windows x86-64, 16 GB RAM, NVIDIA GTX 1060, 6 GB VRAM, Pascal SM 6.1; tablet Android por red local. Raspberry Pi y ARM64 pasan a histórico; no se han probado físicamente ni se borran sus resultados.

## Estado y límites

El motor admite selección explícita `--device cpu` o `--device cuda` para Dettato. CPU es predeterminado; CUDA nunca sustituye silenciosamente CPU ni modifica el umbral musical. La ruta CUDA comprueba runtime PyTorch anterior a CUDA 13, GPU disponible, capacidad mínima y código de compilación compatible con Pascal; exige VRAM libre y aplica una reserva conservadora al asignador de PyTorch. Este límite no cubre toda la memoria CUDA y no garantiza que canciones completas entren en 6 GB. Un error u OOM debe fallar sin publicar resultados incompletos. No se ha medido CUDA ni paridad en GTX 1060.

La prueba GitHub Windows prevista es x86-64 CPU, no una prueba física del MSI ni de GPU. La compatibilidad real depende del controlador y de que la distribución de PyTorch incluya código SM compatible; se comprueba en tiempo de ejecución, no se presupone. CUDA 13 no se admite. Basic Pitch sigue siendo la ruta ONNX parcial documentada; su CUDA no se declara validado.

**Backend y tablet: BLOCKED en Windows** hasta sustituir y probar por plataforma `fcntl`, `resource`, `prctl`, señales/grupos de procesos, permisos y diagnóstico `/proc`. No se recomienda ejecutar el servidor Linux sin adaptar, ni exponerlo por LAN. Mantener TLS y autenticación para la futura conexión; no desactivar el certificado. El servidor Linux, los datos de trabajos, Dot, PRACTICE y el maestro privado no se modifican por este cambio de plataforma.

**Instalación offline completa, GPU física y comparativa CPU/CUDA: BLOCKED/SKIPPED** hasta contar con dependencias Windows y pesos legítimos verificados y pruebas específicas. No se exige ahora al usuario intervención en hardware. `confidence:null`, `BLOCKED_FOR_SELECTION`; no se publica una versión maestra ni se activa ningún corrector rechazado.

## Relevo CODEX JAV — integridad del manifiesto

Base `11f2a9a79dad46ec893cc629e13baecda4665cef`, rama de trabajo `feat/fm1-music-analizer-codexjav`. En Windows Server 2022 x86-64, la instalación y la verificación de pesos pasaron. La inferencia se detuvo con `ValueError: model or manifest SHA-256 mismatch`: el manifiesto con CRLF produjo `3ead2fa3628eaa1f52996caa909386e4948f87db3a59389cc202f145e12e353c`. [CI 47644068806](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47644068806)

La regla `-text` en `.gitattributes` se aplica únicamente a `fm1-music-analizer/hybrid/DETTATO-MANIFEST.json`. Git conserva los bytes del blob y el SHA-256 fijado `0aaffa4a736ec77bd4085903f7fa08aad3db5b5109b84266623bcee888fd9e52`. En un checkout de prueba con `core.autocrlf=true`, se reprodujo el hash CRLF antes de aplicar la regla y se comprobó el hash original y la igualdad byte a byte después de aplicarla. El pipeline conserva la comprobación del manifiesto y de los pesos.

Punto de reanudación: ejecutar `gh workflow run fm1-windows-engine.yml --ref feat/fm1-music-analizer-codexjav` y comprobar el SHA de la ejecución y el resultado del job `windows-cpu`. La adaptación del backend comienza tras el PASS de esta prueba.

El primer reintento verificó el SHA original e infirió una nota con Dettato CPU. La generación del resumen falló con `PermissionError: [WinError 32]` al eliminar el temporal abierto. El escritor cierra ahora el temporal tras sincronizarlo, publica con el mismo enlace duro exclusivo y limpia en caso de éxito o error. La prueba local comprueba publicación, rechazo de sobrescritura y limpieza. [CI 47691903988](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47691903988)
