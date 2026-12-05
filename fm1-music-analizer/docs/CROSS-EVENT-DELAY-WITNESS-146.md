# CROSS-EVENT-DELAY-WITNESS-146 — transferencia de un retardo entre alturas

**Fase 14 · FAIL como veto · sin activación.** Distinto de 113: el filtro no se ajusta al par candidato. Tres pares de otras alturas, separados en el tiempo, deben explicar un retardo común y predecir la forma de onda estéreo del candidato. La correspondencia no demuestra el origen del evento.

## Hipótesis y protocolo congelado

Entradas: PCM estéreo y eventos del motor (altura y ataque); sin MIDI, stems separados ni duración de referencia durante la decisión. Salida: par observado, desplazamiento y residuo, o abstención. La decisión original del motor permanece intacta. Se simula borrar eventos compatibles solo para medir el riesgo.

1. Remuestrear a 8 kHz con polifase. Calcular primera diferencia y generar diez bases causales: una directa y cuatro Butterworth de orden 2 a 360/750/1500/2400 Hz por cada enrutamiento, directo y con canales permutados.
2. Proponer pares de igual altura entre 110 y 650 ms. Elegir tres pares de otras alturas separados al menos tres semitonos y 240 ms entre ventanas de pares, con diferencia de retardo de hasta 2 ms. Analizar una ventana de 6 ms antes a 95 ms después. Abstenerse si faltan anclas, soporte, RMS mínimo de 0,00015 FS o energía fuera de la línea espectral dominante.
3. En las anclas, buscar ±12 muestras y ajustar un único filtro no negativo; normalizar cada par por su RMS y regularizar con factor 1e-5 escalado por la norma de las bases. Exigir residuo relativo RMS máximo 0,15, norma del filtro ≤1,8 y máximo 0,23 al validar cada ancla con los pesos de las otras dos. El desfase se buscó con las tres anclas: la validación por exclusión examina los pesos, no el desfase.
4. Sin reajustar con el candidato, exigir residuo ≤0,13 en el total y ≤0,20 en cada mitad. Abstenerse ante varios orígenes compatibles. Este residuo no es una probabilidad.

Criterio previo: cobertura ≥75 % para el retardo fijo y **cero** vetos incorrectos o identidades perdidas. Solo superar ese criterio abriría una reserva independiente. Plan SHA-256 `a8db9c59d37004610c516589665820e0e5a6eaa75cc5242a8e8c9f01de3be1b0`.

## Resultados

Controles procedurales a 16 kHz, semilla 741463, 16 casos por familia y candidatos proporcionados por construcción, no inferidos:

| Familia | Objetivos compatibles / 16 |
|---|---:|
| Retardo filtrado fijo | 8 |
| Misma ruta con una repetición de realimentación | 8 |
| Filtro del objetivo distinto al de las anclas | 0 |
| Eco aislado sin los tres pares auxiliares | 0 |
| Reataque con distinta articulación | 0 |
| Eco con reataque superpuesto, señal ordinaria | 0 |
| Eco con reataque superpuesto, señal débil probada | 0 |
| Modulación de amplitud del repetido | 0 |
| Evento impreso deliberadamente, PCM idéntico al del eco fijo | **8** |

Como discriminador sobre los 144 objetivos predefinidos: **16 TP / 8 FP / 48 FN**, precisión 66,67 %, sensibilidad 25 %, F1 36,36 %. No es F1 de transcripción. Borrarlos habría quitado ocho identidades intencionales bajo la etiqueta de ese control. El par de la primera tarjeta, eco frente a nueva impresión intencional, tiene el mismo SHA-256 de PCM f32le `8b05c771a3da4394252fe21b422ea18c7ebf093f734b56b09ceee1abbd411ae4`; no se puede inferir la intención ni el Note On original de ese PCM. No deben usarse esos pares para calibrar confianza.

Sobre los WAV y detecciones congelados de **Settel, InnerRecreation**, L seco y E con retardo filtrado, no hubo nuevos vetos: 15/15 pares de GROUPED en cada brazo no tenían anclas suficientes. E-RAW: 19/19 pares sin anclas, 33 eventos dentro del WAV, 32/1/0 en ataque y nota completa. L-RAW y ambos GROUPED: 32/0/0 en ambas métricas tonales de comando. Las cuentas no cambian. Matriz uno-a-uno: altura MIDI exacta, inicio ±50 ms y final ±máx(50 ms, 20 % de duración). El protocolo no juzga el final audible. E es un efecto inducido, no una producción nueva.

## Reproducción y alcance

- [Manifiesto agregado](CROSS-EVENT-DELAY-WITNESS-EVIDENCE-146.json). **SHA-256 del manifiesto: 9c8ffaef54bc5d373b646ca5f4e7901fdb57ef737f800523a7260bd8c00eebaf.** Contiene parámetros, SHA de ejecutores y del PCM, costes, controles y resultados. Los vectores propios se identifican por hash; no se publican PCM, código privado ni pesos.
- DSP local Python 3.12.16, NumPy 2.3.5 y SciPy 1.17.0, BLAS de un hilo. 144 corridas de QA en 9,78 s y pico de proceso 131 MiB. Evaluación de una etapa nativa sobre 8,10 s ya inferidos: 27–34 ms; no incluye Dettato.
- Referencia de render [Settel/LMMS, Artistic 2.0 y receta del corte 112](RESTORE-RAW-END-COHERENT-112.md); procedencia del contraejemplo [corte 113](RESTORE-RAW-END-COHERENT-112.md). La licencia de DSP es la de NumPy/SciPy (BSD de 3 cláusulas); los resultados propios no redistribuyen el proyecto de Settel.
- Estado de reserva nueva: **SKIPPED**, puerta de desarrollo no superada. El ajuste compartido reduce la ambigüedad de ataques ordinarios en este control, pero ni su cobertura ni la intención del evento quedan resueltas. No bajar umbrales sobre este banco ni inferir retardos comerciales. Usar solo como control de QA si procede. `confidence:null` y `BLOCKED_FOR_SELECTION`. No se modifican PR #119, maestro privado ni salidas originales.
