# FM1 NEXUS — N4-R0 | QA del contrato temporal MA ↔ TRACK STUDIO
2026-12-24 UTC · DOTJAV · candidata 0.4.0-dev
Base N3-R0 03b3609237db059542014b1198582699dec36175, PR #280.
N1–N3 intactas. Ninguna integración real, admisión, firmware, música, MIDI,
inferencia o salida hacia dispositivos. N2-R1 sigue condicionado al responsable E05.

## Fuentes exactas y situación
- [Productor #119](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/119) HEAD histórico
  11f2a9a79dad46ec893cc629e13baecda4665cef; el candidato separado MA-EXACT-TIME-001
  es **d5cf7cb66f4b8f38c4ca704c723fcdf9ff820721**, no ese HEAD.
- [Informe del candidato](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/d5cf7cb66f4b8f38c4ca704c723fcdf9ff820721/fm1-music-analizer/hybrid/MA-EXACT-TIME-001.md).
- [Consumidor #61](https://github.com/josxtm/SEQTIK-ANDROID/pull/61), exacto
  84a7236822659262d2badafb15fb041be0eca1e5; contrato [RP03/RP04](https://github.com/josxtm/SEQTIK-ANDROID/blob/84a7236822659262d2badafb15fb041be0eca1e5/track-studio/rp/README.md).
- A05 [D01](https://github.com/josxtm/SEQTIK-ANDROID/issues/5#issuecomment-7843842019)
  y [D02.1](https://github.com/josxtm/SEQTIK-ANDROID/issues/5#issuecomment-7846515748).
- El consumidor completo sigue fijando productor histórico d847b6f y alcance
  synthetic-review. NEXUS no falsea ese pin, no llama a review().admit(),
  no abre RP05, no sustituye los responsables. No repetir RP03/RP04/V08,
  ni las 23 pruebas anteriores, ni el E2E virtual de DOTJOS.
- AGENTS.md, CONTRACT v2, FM1 UNIVERSE 1.8.0, DOCUMENTATION STANDARD y
  CENTRAL ARCHIVE 1.4 mantienen su ámbito. Sin nueva decisión de Dirección
  sobre NEXUS en la consulta inicial.

| Fuente recuperada sin cambios | Git blob | SHA256 |
|---|---|---|
| [exact_time.py](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/d5cf7cb66f4b8f38c4ca704c723fcdf9ff820721/fm1-music-analizer/hybrid/exact_time.py) | 6bffb527e7e35c253acbed0431e8b2fb5b33c9fa | 06084a76c92d167ed5092de7216ac9abe5792e3f60a117797635db3b58fd73fe |
| [clock.mjs](https://github.com/josxtm/SEQTIK-ANDROID/blob/84a7236822659262d2badafb15fb041be0eca1e5/track-studio/rp/clock.mjs) | 8d112742f287aff569a3d3565d4ffd0bff69c8cc | eeb7b70e11f77781d7abe591b501c162121821ebf68e17bc6786de0c70002283 |
| [json.mjs](https://github.com/josxtm/SEQTIK-ANDROID/blob/84a7236822659262d2badafb15fb041be0eca1e5/track-studio/rp/json.mjs) | b69cffad3a2b6ba83d818989bc0a9bf1589eb847 | 2b4807dc217da6afb2ad7b9723bcfdf832a088b97b016bc45e23d1149acb8fd2 |

## Función implementada
CLI local de diagnóstico de geometría temporal (no notas). Entrada estricta
fm1.nexus.scalar-clock/v1, clasificación SYNTHETIC_CLOCK_ONLY, hasta 64 casos;
cada caso contiene únicamente frames, rate, onset, end y duration. Los tres
últimos se representan como cadenas de lexemas numéricos JSON (duration puede
ser null), para no perder la precisión en el sobre. Geometría sintética
8–192 kHz y ≤30 s, sin archivo de audio. No acepta pitch, tracks, MIDI,
audio, ZIP de observaciones, permisos, anclas o proyectos.

Reutiliza el lector acotado de N1. Verifica los tres pines antes de usar código.
Python ejecuta accepted_times del productor **exacto**. Si rechaza, no se llama
al consumidor para ese caso. Si acepta, comprueba preservación racional y
entrega al parser/reloj original de #61 solo los lexemas emitidos. Se crea
una carpeta temporal descartable, dos módulos exactos y driver fijo; Node
local, sin shell, timeout 10 s, sin leer fuentes de usuario ni crear archivo
musical. Entorno local de confianza, no sandbox multiusuario. Se prueba el
comportamiento del reloj mediante una comprobación independiente con Fraction:
redondeo al frame más cercano con empate hacia arriba, residuos e igualdad
racional con FIN. No hay ancla acreditada; los únicos resultados nominales
del consumidor son BLOCKED_ALIGNMENT o FRAME_COLLAPSE.

Resultado SCALAR_DIAGNOSTIC_COMPLETE no es aceptación de un lote. Rechazos
esperados se informan por ordinal; una divergencia de proyección devuelve
DIVERGENCE (2). Entrada inválida REJECTED (2); falta de fuente, pin cambiado o
runtime no disponible BLOCKED (3). El diagnóstico no prueba la atomicidad
de importación ni validez stock de un archivo. No recuperar precisión perdida
antes del lexema. Siempre confidence:null, BLOCKED_FOR_SELECTION, admission:
NOT_GRANTED, RP05:BLOCKED_CONDITIONS y media_processing:NOT_EXECUTED.

## Reproducción
Copiar exactamente los tres archivos fijados (sin reformatear ni importar todo
el repositorio) a una carpeta autorizada. Mantener N1 en el checkout.
Python 3.12.16 y Node v24.24.0 Linux comprobados; solo biblioteca estándar.
~~~sh
python -B fm1-nexus/n4/timing_qa.py --workspace fm1-nexus/n4/evidence --sources /ruta/autorizada scalar-fixture.json
NEXUS_TIMING_SOURCES=/ruta/autorizada python -B -m unittest discover -s fm1-nexus/n4 -p 'test_timing_qa.py' -v
NEXUS_TIMING_SOURCES=/ruta/autorizada python -B -O -m unittest discover -s fm1-nexus/n4 -p 'test_timing_qa.py' -v
~~~

## Resultados propios
3/3 Git blobs y SHA256 coinciden. 19/19 nuevas pruebas por modo, mismas
pruebas normal/-O, no sumarlas como 38 diferentes. Controles de signo cero,
reexpresión exacta, empate de medio frame, colapso, duración informativa,
negativos, FIN excedido, exponente, orden, esquema, entradas ambiguas/límites,
fuentes ausentes/alteradas y entradas intactas. Ensayo de consola de 5 sondas
aritméticas publicadas, 3 aceptadas por guardia temporal, 3/3 coincidencias
racionales con reloj, 2 rechazos esperados antes del consumidor, cero
divergencias. Dos BLOCKED_ALIGNMENT y un FRAME_COLLAPSE se conservan.
No se ejecutan antiguos tests de exportación, RP ni datos reales. Las sondas
son escalares abstractos sin alturas, secuencias musicales ni audio.

## Puertas pendientes
GO diagnóstico escalar local. NO-GO ratificar RP01/RP05, admitir nuevo
exportador en #61, escribir observaciones, ejecutar inferencia, seleccionar
reconocedor, desplegar o fusionar. Para N4-R1: productor y revisión de
esquema aprobados, contrato consumidor que reconozca revisión exacta sin
falsear procedencia, recibo autorizado y vinculante, origen/geometría y
alineación acreditados, custodia, pruebas de admisión y rechazo atómicos de
la nueva combinación con datos admitidos. No copiar ni modificar el
importador de TRACK STUDIO. El siguiente paso independiente N5-R0 es un
catálogo descriptivo de capacidades y límites con pins y responsables,
sin registrar nuevos destinos CHO ni ejecutar operaciones externas.
