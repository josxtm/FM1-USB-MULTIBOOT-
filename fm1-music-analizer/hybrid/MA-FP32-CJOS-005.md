# MA-FP32-CJOS-005 · Dettato 2.0.1

Base de MSI [27be450](https://github.com/josxtm/FM1-USB-MULTIBOOT-/commit/27be450b29f77c21923a1f2659aadba1a57c7c6b). Viabilidad parcial de operadores. Sin habilitación Pascal. confidence:null, BLOCKED_FOR_SELECTION.

## Delta y reversión

[Inventario](fp32-evidence/audit.json) con las líneas originales, incluidos comentarios, tipos auxiliares y SHA antes/después. Los [26 hashes](fp32-source.json) coinciden con el paquete Linux instalado y las fuentes del wheel Windows de CJOS-004. Se exige el árbol exacto y no se copian pesos. El constructor [fp32_variant.py](fp32_variant.py) genera cuatro cambios en una copia efímera separada. Un proceso hijo resuelve esa copia antes de importar Dettato. Salir del proceso y eliminar el temporal revierte la selección. No hay parche global, modificación de configuración de pesos ni cambio de umbral.

- transcriber/core.py, grouper/core.py y drums/infer.py desactivan los tres contextos BF16, incluidos ambos usos de batería. El selector simulado cuda exige enabled=False.
- transcriber/model.py elimina la rama privada torch._VF.gru y los dos casts BF16 de entrada y pesos. Conserva la ruta nn.GRU FP32 existente. Se mantiene la firma de construcción incluso si gru_bf16 es verdadero. Se conservan los contextos ya desactivados de frontend, GRU, grouper/front y drums/model. El verificador AST rechaza BF16 o autocast activo residual en el árbol fijado.
- FP32 se refiere al cálculo que usaba BF16. Se preservan las acumulaciones y buffers FP16 de taps, conversiones NumPy FP16 de características, escalas y ventanas, y cuantización INT8 originales. Cambiarlos introduciría otro delta numérico y de memoria. El código de evidencia no requiere autocast BF16. No se modifican los decodificadores ni se interviene en la tarea de DOTJOS.

## Reproducción CPU Linux

Desde hybrid, usar el Python 3.12 de ma-dt con torch 2.6.0+cpu, Dettato 2.0.1, dos hilos OMP/MKL y un hilo OpenBLAS. Directorios de salida nuevos. Se utiliza únicamente el WAV sintético de 48 kHz de CJOS-004. Cada pareja se ejecuta en procesos separados.

```sh
python -B -m unittest discover -s tests -p test_fp32_variant.py -v
python -B fp32_compare.py control
python -B fp32_compare.py completo --model /ruta/weights/manifest.json
```

[Guardas](fp32-evidence/guards.txt) 4/4. [Control CPU](fp32-evidence/comparison.json) con semilla 505 y parámetros idénticos. Salidas FP32 finitas e idénticas en LaneGRU, Attention de evidencia, Block de agrupación, GRUBlock y SongAttention. Tres notas de mapas artificiales independientes coincidieron en identidad, inicio y fin. El control CPU stock ya calcula en FP32. No prueba la ejecución de kernels CUDA ni la precisión musical.

| Proceso | Tiempo control (s) | RSS pico (KiB) |
|---|---:|---:|
| Stock | 0.320352 | 241556 |
| Variante | 0.173504 | 242144 |

Una observación por proceso. Tiempo desde entrada al control, incluidas importaciones diferidas, características y construcción de bloques. RSS máximo del proceso Linux. El orden, las cachés y el tamaño impiden atribuir aceleración o extrapolar a canción completa, RAM del MSI o VRAM.

La tercera orden no pudo ejecutarse. El paquete privado MA-DETTATO-RECOVERY-002.zip de DOTJOS (SHA-256 fd1505ada9a28607123a2af9031fc5c1729261d4a4d0deb3efc70b6ccd5a63e7) no apareció en el espacio accesible, Drive ni Dropbox. La descarga oficial falló en CONNECT 403 y no se aprobó ampliar la red. No se infiere que los pesos falten en el almacén original. Recuperar el paquete autorizado y verificar su hash antes de extraerlo. La orden exige manifiesto de CJOS-004 y los ocho hashes originales antes y después, ejecuta el pipeline sin modificar y compara eventos no vacíos, identidad de pista, rol, instrumento, programa, altura, tiempos, duración, cuarentena y procedencia MIDI. Todo desacuerdo impide avanzar. No comparar con salidas de otro PCM.

## Validación futura condicionada en GTX 1060

1. Exigir primero paridad CPU completa, aprobación de la variante y autorización física nueva. Mantener el rechazo BF16 del preflight stock. No usar el comparador Linux como lanzador Windows.
2. En un proceso aislado Windows x64, reinstalar solo si falta el perfil cu124 verificado de [CJOS-004](WINDOWS-MSI-DEPLOYMENT.md). Verificar controlador, SM 6.1, código Pascal, proveedor, operador, RAM y VRAM con las guardas de CJOS-004. Preparar un lanzador exclusivo de variante que conserve todas las guardas salvo la exigencia de BF16 nativo para el árbol transformado verificado. El lanzador stock debe continuar bloqueado.
3. Preparar la copia con prepare en directorio temporal vacío y situarla primera en sys.path antes de importar dettato. Verificar ruta, hashes, autocast desactivado y parámetros FP32. Desactivar TF32, sincronizar y probar GRU, convolución, atención y FFT con entradas pequeñas. Abortar ante operador ausente, OOM, valores no finitos, BF16 activo o fallback.
4. Usar idéntico fixture, manifiesto, configuración y pesos. Exigir retorno de la rama de batería como en msi_probe. Medir con sincronización antes y después, registrar RSS, memoria CUDA reservada y asignada máxima y tiempo. Comparar contra CPU por identidad, tiempos y cuarentena. Conservar discrepancias sin ajustar umbrales. Salir y descartar la copia. Sin GO automático.
