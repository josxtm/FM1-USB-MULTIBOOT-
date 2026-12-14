# TD3-CJ-002 · Validación de v0.1.0-RC1

**14 de diciembre de 2026 UTC.** Validación local en Debian 13 x86-64. [Instalación y comandos](../../docs/LINUX-RC1.md) · [Registro de ejecución](validation.log) · [Huellas de evidencias](SHA256SUMS).

| Revisión ensayada | Python 3.12.14 | Python 3.12.14 con `-O` | Fallos y omisiones |
|---|---:|---:|---:|
| [Candidata de PR #248](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/248) | [78/78 en 13,599 s](base-normal.log) | [78/78 en 13,784 s](base-optimized.log) | 0 |
| RC1 con diez regresiones nuevas | [88/88 en 14,579 s](normal.log) | [88/88 en 16,183 s](optimized.log) | 0 |

- Base `5f9ca9c6f455c83b9aa3e16db20684e39206d48d`, árbol Git del módulo `64b7652931203563c9b30b3fc0bab2491ffd4927`.
- Código RC1 `afa7c7af084646b02e72fbce9765a3b1b8a7d4fe`, árbol Git del módulo `c90c8e49702b3fc54b876ebe120ce69a3308cfb9`. Rama `feat/td3-mo-codexjos-validation`. Las evidencias y la documentación se añadieron después.
- Se comprobó que los 78 nombres de pruebas de la base están presentes en cada ejecución final. Las pruebas nuevas incluyen una matriz de 4802 secuencias MIDI de cuatro pasos, errores de entrada y recibos, y comparación muestra a muestra de la exportación protegida.

## Entradas y alcance

Se recompiló Acid-303 original `a4b6d227000abaac707228fcf0f5f448b2519a92` con GNU g++ 14.2.0 y el adaptador C++ existente. Nueve blobs verificados. Los [ejecutables iniciales](base-build.sha256) y [finales](build.sha256) tienen los mismos SHA-256. El registro [df](df.log) coincidió, los tiempos de CPU [inicial](base-time.log) y [final](time.log) variaron. Se mantienen los [créditos y obligaciones AGPL-3.0](../../UPSTREAM-AUDIT.md). No se distribuyen ejecutables ni fuentes externas nuevas.

Las [dependencias de prueba](../../docs/TD3-DJ-001.md) se leyeron con Git desde sus commits y se verificaron por SHA-256 antes de cargarlas. El motor puro LINK `0f46056aa9df9de41c968295cf115b80001d48a5` validó mensajes y enrutamiento en memoria. El planificador FM1 Emulator Lab `ec7ea14f3c18e4c8ec4b75cd1da2f06454b3bbee` aceptó el ejemplo Felucca como plan y rechazó el perfil TD-3-MO y el sobre local, tal como exige su contrato v1. No se modificaron consumidores. Sin ejecución de firmware, calibración, dispositivos físicos ni integración USB del sistema.

## Relectura nativa sin compilación

El [WAV](../TD3-CJ-001/audio.wav) y el [informe](../TD3-CJ-001/report.json) regenerados coinciden byte a byte con TD3-CJ-001. Se incorpora la [traza completa](trace.json) que faltaba. Desde `td3-mo-emulator/` y con un directorio de destino nuevo se puede repetir la verificación sin ejecutar ningún DSP.

```sh
(cd evidence/TD3-CJ-002 && sha256sum -c SHA256SUMS)
mkdir -p output
mkdir output/receipt
cp evidence/TD3-CJ-001/audio.wav evidence/TD3-CJ-001/report.json evidence/TD3-CJ-002/trace.json output/receipt/
python3 -m td3mo.interop output/receipt fixtures/native.json \
  --expected-report-sha256 1dc2f52c65ddc28fb5c632cb96826fcdf302c160fdd42a9c1888e88eedb72811 \
  --expected-executable-sha256 25e4c3f2ebcf6bd4cfb7e9f4c215e1f5f61612bb22b7efc77e51f68b782bebd0 \
  > output/receipt-interop.json
cmp output/receipt-interop.json evidence/TD3-CJ-002/native-interop.json
```

[Resultado de interop](native-interop.json) con estado `OFFLINE_FIXTURE_VERIFIED`. Se obtuvieron 96 000 muestras mono a 48 kHz, pico PCM16 de 7648, cero recortes, 114 mensajes MIDI lógicos, 96 pulsos Sync, 16 estados de control y cero intentos de transmisión física. La sesión y la salida de interop coincidieron entre Python normal y optimizado. Las [huellas de ambas sesiones](sessions.sha256) incluyen la referencia aproximada por separado. La referencia y la voz original comparten la traza y producen WAV diferentes.

La verificación del recibo coteja pines externos, WAV, metadatos y traza. La comprobación de los bytes del ejecutable se hace en el procedimiento de compilación. El recibo no contiene el flujo F32 completo ni permite reconstruir la parte de la señal que excedía la escala PCM.

## Estabilidad, saturación y tiempo de ejecución

[Antes](before.json) y [después](after.json) se midieron con [el mismo procedimiento](../../tools/benchmark_native.py), usando el mismo ejecutable y temporizador monotónico. La medición abarca creación del proceso nativo, síntesis, conversión y escritura de la sesión. En la base se usó el medidor de esta PR con el código de sesión original, sin la opción de protección. Las mediciones se hicieron durante el desarrollo y se confirmaron los hashes con la compilación final.

| Caso | Base | RC1 | RC1 protegida |
|---|---:|---:|---:|
| Mediana de cinco diagnósticos de 2 s | 0,345 s | 0,303 s | Sin medir |
| Una sesión de estrés de 120 s | 16,318 s | 13,830 s | 13,035 s |
| Muestras recortadas en esa sesión | 1 150 053 | 1 150 053 | 0 |
| Pico absoluto PCM16 | 32 767 | 32 767 | 32 112 |

El estrés utilizó los ocho pasos de QA, 60 repeticiones a 60 BPM, 48 kHz y muffler 0. Las tres ejecuciones produjeron 5 760 000 valores F32 finitos y la misma huella F32, con pico 2,465517. La exportación protegida aplicó ganancia 0,397483. Los tiempos dependen de la carga del equipo. Una sola toma larga por variante no establece una ventaja sistemática ni una garantía en tiempo real.

Se repitió `python3 -m tools.qa_acid303 output/validation/build/native_voice > output/validation/qa.json`. La comparación con [QA de TD3-CJ-001](../TD3-CJ-001/qa.json) fue idéntica, SHA-256 `d1ca15e395aea38cf5a8129f967b04011fc8ae32133bd91c4440ae3cb321b123`. Incluye los 20 controles, afinación y estrés a 44,1, 48 y 96 kHz. No se infiere fidelidad física. Sin publicación de release estable.
