# MilkyGoose: ablación por voz y localización de la pérdida de bajo · cortes 249 y 255

**Resultado causal acotado: la melodía sola basta para que Dettato pierda todos los ataques observados del bajo, incluso cuando la banda fundamental conserva energía.** Cambiar únicamente el nivel total mediante amplificación del bajo aislado no reproduce la pérdida. No se identifica una capa neuronal concreta ni se valida un corrector.

## Realización y prueba congeladas

Recuperar los tres stems del [245](MILKYGOOSE-ADDITIVE-RENDER-245.md); verificar los SHA antes del recorte de 496.125 muestras estéreo a 44,1 kHz. B = bajo, P = pad, M = melodía. Sumar cada combinación en ese orden, float64, multiplicar una sola vez por 0,25 y convertir a float32. En Bpm las dos voces competidoras tienen peso 0,5 antes de la suma; B permanece fijo. B_RMS amplifica solo B por `RMS(BPM)/RMS(B)`, sin saturación (pico 0,348 FS). Es un control del nivel global, no un sustituto de la mezcla. Verificar los dos WAV históricos exactos (B, BPM). Referencias: nueve comandos de bajo de [246](MILKYGOOSE-CAUSAL-CONSENSUS-246-247.md) corroborados; ni los tiempos ni los stems se usan para inferir. Ventana de ataque ±50 ms e igual semitono, final tolerado max(50 ms,20 % del gate). No calcular FP o F1 exhaustivos con esas referencias.

Reproducir ambos motores stock, ORT 1.20.1 BP 0.4.0 y Dettato 2.0.1/Torch 2.7.1+cpu, 2/1 hilos y pesos locales. Registrar WAV y PCM, preprocesamiento 16 kHz, afinación, representación HCQT, mapas de ataque y trama, RAW/REPAIR/GROUPED. En ambos carriles, contar picos de ataque anteriores al NMS con umbral stock 0,25/0,30 en la ventana de referencia. Los valores son activaciones, no confianza. Ensayos en x86-64, no validación para ARM64.

| Brazo | Ataques RAW de bajo | Picos Dettato sobre umbral | Mediana de máximo local Dettato | Ataques Basic Pitch |
|---|---:|---:|---:|---:|
| B | 8/9 | 9/9 | 0.901 | 9/9 |
| B_RMS | 8/9 | 9/9 | 0.888 | 9/9 |
| BP | 3/9 | 3/9 | 0.229 | 9/9 |
| BM | 0/9 | 0/9 | 0.069 | 9/9 |
| BPM | 0/9 | 0/9 | 0.019 | 9/9 |
| Bpm | 2/9 | 2/9 | 0.133 | 9/9 |
| P | 0/9 | 0/9 | 0.000 | 1/9 |
| M | 0/9 | 0/9 | 0.000 | 0/9 |
| PM | 0/9 | 0/9 | 0.000 | 1/9 |

P, M y PM no contienen el bajo: sus coincidencias son solo controles de atribución, no aciertos. De los ocho ataques conservados en B, al añadir solo P se conservan tres, al añadir solo M no queda ninguno. Los dos que reaparecen con ambas competidoras atenuadas están entre los tres conservados con P. Los ocho se mantienen en B_RMS. Al menos para estas pistas, la pérdida no se explica solo por nivel RMS total. No se ha disociado aquí timbre, fase, contexto ni estructura armónica.

## 255: representación intermedia

Reproducir el módulo HCQT stock (ventana larga 2.048 muestras; fundamental entre canales armónicos) verificando el SHA de audio exacto que entró a la red por brazo. Para cada referencia, tomar la ventana stock con centro más cercano y medir mediana de la potencia logarítmica del carril fundamental de 50 a 150 ms después del comando. En B+M, el menor delta de los nueve carriles frente a B fue **−0,011 dB**; en B+P+M, **−0,062 dB**. Los nueve conservan energía en la banda incluso cuando no queda un solo pico de ataque sobre umbral. Esta comprobación no mide aislamiento de fuente ni prueba que la información de ataque siga separable dentro del HCQT completo, pero excluye la explicación simple de pérdida de energía del canal de fundamental durante el sostén. El fallo observado está en los mapas de ataque o antes de ellos, no en la generación de eventos RAW ni en REPAIR.

BRACKET-250 produjo cero propuestas en las dos mezclas de referencia de desarrollo (MilkyGoose BPM y Tectonic); una completa en el brazo contrafactual Bpm no se traslada al original ni acredita generalización. El control de eco exacto sigue siendo un falso positivo y la hipótesis se mantiene descartada como corrector. Rollback: conservar las salidas stock. [Agregado 249–251](FM1-15D-CAUSAL-EVIDENCE-249-251.json) SHA-256 `3125eb8cac563c223999ee54f05146f6c2f487422c8b0f6b27cb2085ccccb59c`; [agregado HCQT 255](MILKYGOOSE-FRONTEND-EVIDENCE-255.json) SHA-256 `a60ed2702a40b04196fbc0b320c19d1a5cb7647eb7766d87d1402067cb68a11a`. Licencias de proyecto y pesos, geometría, dependencias, recursos y hashes como 245–247 y JSON. Solo evidencia sanitizada. `confidence:null/BLOCKED_FOR_SELECTION`.
