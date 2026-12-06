# FM1 MUSIC ANALIZER · Plataforma oficial MSI Windows/CUDA

**Directiva permanente del propietario · 2026-12-06 UTC.** Vigente para FM1 MUSIC ANALIZER desde el cierre de la fase 16O. Sustituye la planificación de Raspberry Pi 4 y ARM64, no sus resultados históricos ni la plataforma de otros módulos.

| Aspecto | Objetivo oficial único |
|---|---|
| Equipo | Portátil MSI |
| Sistema / arquitectura | Windows x86-64 |
| Memoria del equipo | 16 GB de RAM; se retira el presupuesto experimental de 2,5 GiB |
| GPU | NVIDIA GeForce GTX 1060, 6 GB de VRAM, Pascal, capacidad de cómputo 6.1 |
| Procesamiento | CPU y CUDA; compatibilidad y paridad pendientes de prueba |
| Operación | Offline, con dependencias y pesos legítimos disponibles localmente |

Los 16 GB de RAM y los 6 GB de VRAM especifican la máquina objetivo; no son presupuestos íntegramente disponibles para la aplicación. Registrar picos reales de RAM y VRAM por separado, tiempo, versiones, modo de ejecución, hashes e identidades musicales. Los resultados Linux, Raspberry Pi y ARM64 se conservan como evidencia histórica o de laboratorio: no califican Windows/CUDA ni justifican desarrollo nuevo para ARM64.

## Responsabilidades y prioridades

Codex adapta el backend Windows/CUDA. Dot actualiza el guion, investiga y valida resultados; no modifica la rama de Codex, la PR #119, el maestro privado ni FM1 PRACTICE. No se publica contenido musical privado. Esfuerzo orientativo de Dot desde la siguiente fase:

| Peso | Línea |
|---:|---|
| 30 % | Precisión musical: altura, ataque, duración y reataques |
| 25 % | Separación instrumental: bajo, melodía, percusión, acordes y voces simultáneas |
| 20 % | Patrones: secuencias, arpegios y estructuras reproducibles en FM-1 |
| 15 % | Reconstrucción de timbres: FM, ADSR, filtros, LFO y efectos |
| 10 % | External Intelligence: modelos neuronales compatibles con el objetivo |

Objetivo mínimo: **95 % de precisión y sensibilidad** en un ámbito validado, con aspiración al 100 % donde sea físicamente verificable. No se rebajan las puertas de validación: referencias separadas de inferencia, reserva independiente, regresiones por identidad y métricas separadas de ataques y notas completas. Se mantienen `confidence:null` y `BLOCKED_FOR_SELECTION`.

## Admisión técnica, no certificación

- Solo investigar modelos nuevos con hipótesis técnicamente justificada, capacidad complementaria frente al baseline y control negativo. No incorporar un modelo con incompatibilidad Pascal conocida. Si falta evidencia, dejarlo en laboratorio y no declararlo candidato al perfil operativo.
- Fijar controlador, Windows, Python, framework, proveedor de ejecución, bibliotecas y binarios, pesos y licencias. Comprobar soporte efectivo del paquete concreto en `sm_61` y de todos los operadores usados; una ficha que diga «CUDA», un requisito nominal de Toolkit, o una detección del dispositivo no bastan. NVIDIA documenta la [GTX 1060 como capacidad 6.1](https://developer.nvidia.com/cuda/gpus/legacy) y la retirada del soporte de compilación offline y bibliotecas de Pascal en [CUDA Toolkit 13.0](https://docs.nvidia.com/cuda/archive/13.0.0/cuda-toolkit-release-notes/index.html). [CUDA 12.9](https://docs.nvidia.com/cuda/archive/12.9.0/cuda-toolkit-release-notes/index.html) orienta una preselección, no fija el stack ni demuestra que un paquete distribuido incluya Pascal.
- Validar el mismo PCM y parámetros en CPU y CUDA sin red; registrar proveedor utilizado y cualquier fallback. Comparar hashes donde se requiera igualdad exacta, tolerancias congeladas donde no, y pérdidas/ganancias por identidad. Registrar RAM y VRAM máximas, tiempo, límites y rollback. Sin acceso físico acreditado al MSI no se certifica rendimiento, compatibilidad del stack ni instalación offline en ese equipo.
- Estado de esta revisión: **PASS documental** tras verificar el diff remoto; **SKIPPED ejecución MSI/CUDA**, sin prueba física ni adaptación de backend en esta rama.

## Continuidad

La [fase 16O, corte 306](PHASE16O-FINAL-306.md) ya está cerrada: HTML privado de Tectonic entregado y comparación Basic Pitch/Dettato en First Light publicada. Se conservan 306 y los cortes anteriores íntegros, incluida la [matriz ARM64 histórica](RPI4-SCIENCE-MATRIX-15B.md). No se repiten inferencias ni se abre una fase nueva por este cambio documental.
