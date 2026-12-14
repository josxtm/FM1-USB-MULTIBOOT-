# TD3-DJ-001 · Matriz del TD-3-MO Silver
Fuente primaria [Behringer, QSG 0718-ACE](https://cdn-media.empowertribe.com/2251d4ea26614274a76df921aceda403/QSG_BE_0718-ACE_TD-3-MO_WW.pdf), numeración del panel pp. 18–23, operación pp. 38–45, especificaciones pp. 66–67. Parámetros DSP normalizados no equivalen a recorrido físico. **D**: documentado, no implementado aquí; **S**: dato lógico reproducido; **A**: aproximación en el render de referencia. Ninguna fila supone validación física.

| Nº QSG | Elemento | Función y alcance en el laboratorio |
|---|---|---|
| 1 | Tune | Afinación física del VCO. La nota de entrada fija un objetivo matemático, no modela el recorrido ni el offset del mando. D. |
| 2 | Cutoff | Corte VCF; A, control normalizado. |
| 3 | Resonance | Énfasis del filtro; A, sin acreditar autooscilación, estabilidad ni ganancia equivalentes. |
| 4 | Envelope | Profundidad sobre el VCF. D. |
| 5 | Decay | Caída de envolvente del panel principal. D en el adaptador; no equiparar a Note Off ni a un ADSR completo. |
| 6 | Accent (mando principal) | Intensidad de los pasos acentuados; S para bandera/velocidad sintética, D para ley del mando. |
| 7 | Soft Attack | Ataque de notas no acentuadas. D. |
| 8 | Gate LED | Indicador de gate y estado Poly Chain; sin LED virtual. D. |
| 9 | Decay Normal y Accent y sus LED | Ajustes y señalización separados de la envolvente VCF normal/acentuada. D. |
| 10 | Filter Tracking | Seguimiento del filtro respecto a altura. D. |
| 11 | Overdrive | Nivel VCO hacia VCF, distinto de Muffler tras el VCA. D. |
| 12–13 | Sub Osc, Sub Osc Level | Activación y selección de nivel. A únicamente mezcla sub continua del modelo; no tres curvas ni conmutación física. |
| 14 | Tempo | Reloj interno. S para planificación BPM, no posición física, oscilador ni jitter. |
| 15 | Waveform | Sierra inversa, pulso, u OFF de VCO principal; puede quedar señal sub o resonancia según el ajuste. A: la referencia solo expone booleano de onda; no OFF equivalente. |
| 16 | Track/Pattern Group | Pistas 1–7 y grupos I–IV; I→1–2, II→3–4, III→5–6, IV→7. S: direcciones de patrón sintéticas; D: pistas físicas y grupos de pista. |
| 17 | Mode | Track Write/Play y Pattern Play/Write. S: replay de pasos, no máquina de estados del panel. D: edición y encadenado de pistas. |
| 18 | Slide Time | Ajuste de tiempo de glide. S: evento y objetivo de altura, D: ley física, diferencias por fuente/intervalo. |
| 19–20 | Sweep Speed, Accent Sweep | Velocidad relativa y modo del barrido de acento. D. No es un LFO. |
| 21 | Filter FM (mando) | Realimentación de audio desde el VCA hacia frecuencia del VCF, distinta de la entrada de audio y de la FM externa. D. |
| 22–23 | Volume, Muffler | Nivel de salidas y dos respuestas de suavizado/recorte más OFF. D. |
| 24 | Accent (pulsador manual) | Fuerza acentuación mientras se sostiene; no es el botón de edición A. D. |
| 25–26 | Patchbay | Véase desglose de cada jack. Ninguna forma eléctrica sintetizada. |
| 27 | D.C./Bar Reset/Clear | Inicio/fin de pista o borrado según contexto. D, no ofrecer borrado físico. |
| 28–29 | Pitch Mode, teclado 13 notas | Entrada de alturas y selectores 1–8; S para notas de patrón ya introducidas, D para interfaz. |
| 30–31 | Time Mode LED y botón | Entrada Note/Tie/Rest; S para pasos normalizados; LED y edición D. Un tie no resucita un gate cerrado. |
| 32–35 | Back, Start/Stop, Function, Normal LED | Navegación, transporte, retorno al modo normal e indicador. S: Start/Stop de traza; demás D. Back y Write/Next intervienen en ajustes de Sync. |
| 36–37 | Transpose Down/Note/Step y Up/Tie/Triplet | Transposición por octava y edición temporal/longitud; triplete es opción provisional en software, no paridad certificada. |
| 38–39 | Accent/Pattern A y Slide/Pattern B | Selección A/B y banderas del paso en modo Pitch. S: flags y banco; D: pulsaciones y LEDs. |
| 40 | D.S./Write/Next/Tap | Grabación en pista, avance y entrada por tapping; D. No confundir tapping de patrón con maestro MIDI. |
| 41 | Audio Out | Mono no balanceado de nivel de línea. El texto de panel indica TS, la ficha de especificaciones indica TRS; **no resolver por inferencia**. A: WAV mono, no emulación de jack. |
| 42–43 | MIDI OUT/THRU y MIDI IN | DIN de 5 pines; entrada musical/reloj y salida/paso según configuración. S: mensajes completos simulados; D: interfaz DIN, arbitraje, salida exacta por modo y latencia. |
| 44 | USB tipo B | USB-MIDI bidireccional class-compliant. S: bytes lógicos comunes, no USB device, descriptores, enumeración, endpoint/cable virtual ni audio USB. |
| 45–46 | Power y DC In | Alimentación ajena al software. La QSG consultada no es coherente en tensión (12 V en el texto de panel y 9 VDC en tabla); verificar serigrafía de la unidad y usar solo el adaptador original verificado. No medir/intervenir aquí. |

## Patchbay y tipos de señal

Las cifras son **nominales de la QSG**, no mediciones, tolerancias absolutas ni permiso de conexión. TS 3,5 mm salvo auriculares. No usar LINE IN del grabador para medir señales CV/Gate ni conectar dos salidas; no deducir protección, máximo de Sync o forma de pulso de un umbral.

| Puerto | Dirección y dominio | Referencia nominal QSG | Proyección y hueco |
|---|---|---|---|
| Filter In | Entrada de audio al filtro | −6 a +6 V | No hay buffer de audio externo; no confundir con FM. |
| Filter FM In | Entrada de modulación externa del filtro | 0 a +12 V según tabla; no deducir acoplamiento ni forma de onda | Ausente; medir modulación con portadora controlada, no asumir que es un sumador de señal audible. |
| Filter CV In | Entrada de control de frecuencia de filtro | 0 a +12 V | Ausente; pendiente función de transferencia y polaridad operativa. |
| Accent In | Entrada de control del acento | 0/+12 V nominal | Solo bandera lógica; pendiente prioridad frente a panel/secuenciador/MIDI y umbral real. |
| Slide In | Entrada de control de glide | 0/+3,3 V nominal | Solo bandera/objetivo lógico; no trasladar a MO el comportamiento Gate del Devil Fish. |
| Gate In | Entrada de disparo/estado | 0/+3,3 V nominal | Sin interpretación de flanco, umbral ni retardo. |
| CV In | Entrada de altura | +1 a +5 V | No convierte octavas a voltios; pendiente punto de origen, tracking e interacción con secuenciador. |
| Sync In | Entrada de reloj externo | QSG indica >2,5 V; **máximo no acreditado** | Solo lista de instantes de pulsos; no emula entrada física, flancos, ancho, arranque ni pérdida de reloj. |
| Accent Out | Salida de control del acento | 0/+6 V nominal | Bandera lógica de estímulo. |
| Gate Out | Salida del gate | 0/+12 V nominal | Tramo booleano, sin tensión ni ancho físico. |
| CV Out | Salida de altura | +1 a +5 V, 1 V/oct nominal | Objetivo relativo a MIDI 36 en octavas; sin voltaje real, conversor ni glide medido. |
| Filter Out | Salida de audio del filtro | ±400 mV nominal | No hay stem pre-VCA; WAV solo referencia mono. |
| Phones | Salida auriculares TRS 3,5 mm | No equivalente digital | Sin impedancia ni amplificador simulado. |

## Modos, relojes y fronteras

- **Pattern**: QSG describe 4 grupos × (8 A + 8 B) y hasta 16 pasos por patrón. La ficha comercial menciona 250 patrones de modo inconsistente; no inferir memoria direccionable de esa cifra. El banco sintético solo contiene 64 slots volátiles, sin pistas, ROM ni datos de fábrica. Pattern Write y Track Write no son la misma operación; Track compone ocurrencias de patrones, con orden/edición propios. El campo `bars` del prototipo repite el patrón incluso si no dura un compás.
- **Reloj**: fuente seleccionable INT/MIDI/USB/TRIG. Los rótulos de frecuencia de la QSG son 1PPs, 2/24/48 PPQ; mantener el primer rótulo literal hasta caracterizarlo. El prototipo genera 2/24/48 PPQ lógicos y, separadamente, MIDI Clock 24 PPQN con Start/Stop. No infiere Continue, SPP, retransmisión o retención de reloj del hardware. A 120 BPM y 48 kHz los ticks MIDI están a 1.000 muestras; el stop se emite en el final de la ventana.
- **Slide/Accent**: scheduler provisional conserva gate para el deslizamiento saliente cuando sigue otra nota; orden Note On→Note Off a tiempo igual en glide de distinta altura. Mismo pitch ligado no codifica un segundo ataque MIDI. Se distinguen velocidad MIDI de prueba (80/110), flag y resultado acústico, sin asumir umbral real. El manual comercial cita filtro por CC, no se asigna número de CC ni interpretación de coincidencias de marca.
- **Poly Chain**: [Behringer](https://www.behringer.com/en/products/0718-ACE) documenta hasta 16 voces enlazando unidades, no polifonía interna de un único TD-3-MO. Falta acreditar orden de reparto, robo de voces, note-off, tratamiento del reloj, desconexión y mezcla de variantes. No simulado y no usar en rutas de LINK por defecto.
