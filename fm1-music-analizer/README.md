# FM1 MUSIC ANALIZER

Motor experimental para extraer eventos de nota de una grabación. La entrada actual usa WAV mono o estéreo, hasta 60 segundos y con tempo conocido. La salida es un CSV con altura MIDI, inicio y final. Este módulo es independiente de **FM1 ANALIZER**, que investiga protocolos y compatibilidad del sintetizador.

## Plataforma oficial

Portátil MSI, **Windows x86-64**, 16 GB de RAM, NVIDIA GTX 1060 de 6 GB (Pascal `sm_61`), CPU y CUDA, funcionamiento offline. Raspberry Pi 4 y ARM64 dejan de ser objetivos; se retira el presupuesto experimental de 2,5 GiB. La [directiva de plataforma](docs/PLATAFORMA-MSI-WINDOWS-CUDA.md) define la transición y las validaciones pendientes. Codex adapta el backend; no se ha probado el MSI físico.

## Historial de compilaciones y ensayos

| Fecha UTC | Versión | Estado | Evidencia |
|---|---|---|---|
| 2026-12-02 | v2.77 | Candidata experimental; comparación v2.76, audio real y simulador FM1-GM | [Verificación independiente](docs/builds/v2.77-verificacion.md) |
| 2026-12-02 | v2.64 | Rescate aditivo experimental; 12 mezclas, 580 notas | [Ficha de la v2.64](docs/builds/v2.64.md) |
| 2026-12-02 | v2.63 multiumbral | Variante experimental; 12 mezclas, 577 notas | [Ficha multiumbral](docs/builds/v2.63-multiumbral.md) |
| 2026-12-02 | v2.63 | Experimental, validada localmente con audio sintético | [Ficha de la v2.63](docs/builds/v2.63.md) |

Para cada entrega o intento relevante, registrar fecha UTC, fuente de evidencia, cambios, artefactos, resultados, errores y próximo paso. Distinguir pruebas locales, CI, audio sintético y grabaciones reales. Conservar los intentos fallidos y no crear una versión de producto para un cambio solo documental.

## Validación externa

- [Prueba de diagnóstico con 17 grabaciones de bajo eléctrico](docs/builds/banco-externo-bajo-2026-12-02.md): no valida el motor para techno.

## Guion vigente: EXTERNAL INTELLIGENCE v1.0

La fase de investigación, comparación e integración externa queda incorporada al guion. Ver el [protocolo común, inventario de 12 fuentes y pruebas](docs/external-intelligence-v1.0.md). Se mantiene intacto el maestro y no se sustituye el motor propio sin una reserva independiente y pruebas de no regresión.

## Prioridad de desarrollo

1. **30 %: precisión musical**, altura, ataques, duración y reataques.
2. **25 %: separación instrumental**, bajo, melodía, percusión, acordes y voces simultáneas.
3. **20 %: patrones**, secuencias, arpegios y estructuras reproducibles en FM-1.
4. **15 %: timbres**, FM, ADSR, filtros, LFO y efectos.
5. **10 %: External Intelligence**, hipótesis nuevas y modelos compatibles con Pascal.

Objetivo: al menos 95 % tanto de precisión como de sensibilidad, aspirando al 100 % dentro de ámbitos verificables. Referencias aisladas de inferencia, reserva independiente, regresiones por identidad y `confidence:null` / `BLOCKED_FOR_SELECTION`. Última fase cerrada: [17A, corte 307](docs/PHASE17A-FINAL-307.md), separación diagnóstica desde la mezcla original de First Light. Se conserva el [corte 306 de la fase 16O](docs/PHASE16O-FINAL-306.md) como referencia.

## Línea paralela de timbre e instrumentos

Dot original: [T01, inteligencia externa](docs/timbre/T01-INTELIGENCIA-EXTERNA.md) y [T02, caracterización sonora](docs/timbre/T02-CARACTERIZACION-SONORA.md), cerradas para auditoría. Diagnóstico de rasgos, no identificación de fuente ni selección automática. [T03, matriz de los 15 firmwares](docs/timbre/T03-CAPACIDADES-FM1.md) y [T04, comparador experimental](docs/timbre/T04-RESULTADOS.md) publicados para auditoría. T04 no se habilita como recomendador. [T05, banco acústico de referencia](docs/timbre/T05-BANCO-SONORO-FM1.md): 16 renders de laboratorio verificados; T06 no ejecutada por falta de reserva independiente. DotJav conserva precisión musical, separación y patrones; CodexJav, ingeniería Windows/CUDA.

**[SloppyLoops / fm1-emu: informe y ZIP reproducible](docs/timbre/FM1-SLOPPYLOOPS-INFORME-P0.md)**. Captura WAV automática verificada en Linux con ocho firmwares. El informe enlaza el ZIP con código, pruebas e instrucciones. Windows en el MSI y la fidelidad al FM-1 físico siguen sin verificar.

Esta rama es documental. Los ZIP privados, las grabaciones, el código del motor y los enlaces privados no se publican aquí.

[FM1 DOCUMENTATION STANDARD v1.0](../FM1-DOCUMENTATION-STANDARD.md) · [Inventario del ecosistema](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/main/PROJECTS.json)

## Arquitectura común FM1 UNIVERSE

Consultar [mapa maestro](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/main/FM1-UNIVERSE.json) y [documentación](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/main/FM1-UNIVERSE.md) de `main` integrado antes de trabajar o representar relaciones. Fijar SHA, preservar IDs y etiquetar como obsoleta cualquier copia que no pueda actualizarse. No sustituir contratos técnicos, permisos, estados, telemetría ni aristas operativas de AUTO-RESOLVED. No reactivar módulos ni ampliar alcance por esta referencia.
