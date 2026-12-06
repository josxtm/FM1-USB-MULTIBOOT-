# Fase 16G · Omisiones compartidas (299–300)

**Encargo cerrado. Resultado experimental: FAIL.** No se alcanzó el objetivo de recuperar dos ataques en Neon Skyline. Ninguna identidad alterada y ningún corrector activado. `confidence:null` / `BLOCKED_FOR_SELECTION`. No se reabren 16D ni 16F.

## 299 · Diagnóstico por identidad

Fuente: [comparación 16F](PHASE16F-FINAL-296-298.md) y archivos de emisiones de los mismos WAV congelados, contrastados con hashes y recuentos de 16F. Usamos emparejamiento uno a uno por cardinalidad máxima en la referencia tonal. «Compartida» significa ausente de cualquier emparejamiento máximo de ambos motores, no el resultado de un desempate. Ninguna de las nueve omisiones compartidas tenía siquiera arista de ataque y altura dentro de tolerancia.

- **Neon Skyline, 8/123:** para los ocho ataques omitidos, ambos motores mantenían ya una nota iniciada antes de la misma altura. El patrón es compatible con ataques fusionados respecto de la referencia de comandos; no basta por sí mismo para demostrar un reataque acústicamente identificable. En Dettato, **4/8** tenían un ataque RAW compatible y **0/8** después de REPAIR. Para las otras cuatro, la identidad de ataque ya faltaba en RAW.
- **Tectonic, 1/174:** ambos emitían una nota a una o dos octavas de distancia cerca del ataque (≤50 ms), sin detección de la altura de referencia. No se puede atribuir a un error de octava ni a la misma fuente; no se aplica transposición.

[Resultados agregados y SHA de archivos](SHARED-ATTACK-OMISSIONS-EVIDENCE-299.json), SHA-256 `ac1d2e354b6ec1a098a5cdfbda630345734a9664d37257678a7b310eed686d52`. No se usan las identidades de la referencia para seleccionar entradas ni aplicar cambios.

## 300 · Único mecanismo: RAW-HELDOUT-REATTACK

**Hipótesis:** si el reparador une dos ataques de igual altura que RAW ya diferenciaba, comparar la capacidad predictiva de una trayectoria continua y de dos regímenes en el PCM original puede corroborar el nuevo ataque. Eso permite proponer una división que conserve el inicio anterior. No es un salto de fase, un detector de flujo local ni un cambio de umbral de los motores. Ya que el patrón de Neon es de ataques fusionados, no se añade una nota encima del mismo intervalo en conflicto.

Se recorren todas las emisiones tonales RAW con el margen fijado de 0,5 s. Solo se estudia un propietario GROUPED único con el ataque RAW a ≥90 ms de su inicio y ≥40 ms de su final y con un único RAW anterior a ≤50 ms del inicio del propietario, con límite entre −120 y +25 ms del nuevo ataque. Si pasa la comprobación PCM, el evento anterior conserva su ataque y toma el final RAW acotado al siguiente; el nuevo evento queda dentro del soporte previo del propietario. Ambos intervalos ≥55 ms, sin propuesta concurrente válida para el propietario. No se afirman Note Off observados.

Testigo: PCM original plegado a mono y remuestreado polifásicamente a 22.050 Hz. Ventanas Hann de 28 ms en 25 centros a 10 ms entre −120 y +120 ms del candidato, proyecciones en los seis primeros parciales. Compara log-amplitud (piso 10⁻⁵) predicha por cúbica continua frente a dos rectas, ajustando y midiendo en fotogramas alternos, en ambos sentidos. Cada parcial requiere pico ≥0,001 FS, caída de error cuadrático ≥25 % y valle central ≥2 dB frente a ambos extremos; deben cumplir ≥3 de los seis. Esto valida predicción local, **no independencia entre productores**. Parámetros sellados antes de puntuar (SHA-256 `086416ff0d56f722dadb2bc14b1a690f53a89256f63b879734f57d641b3c73d3`).

[Prototipo, CLI y 9 pruebas](phase16g/README.md): regímenes sintéticos, trayectoria cúbica sin corte, oportunidad válida estructural, propietario ambiguo, falta de RAW anterior, silencio, preservación del ataque y resultado intacto sin propuestas. No se evaluó otro motor de External Intelligence: un detector nuevo no era imprescindible para probar esta hipótesis de fusión, y los datos de Tectonic del [corte 230](TECTONIC-COMMON-230.md) ya registran una omisión común incluso al incluir YourMT3+ y v2.77.

## Comparación antes y después

| Banco y métrica | TP / FP / FN antes → después | Precisión | Sensibilidad | F1 |
|---|---|---:|---:|---:|
| Neon Skyline, ataque | 115/0/8 → 115/0/8 | 100,00 % | 93,50 % | 96,64 % |
| Neon Skyline, nota completa | 104/11/19 → 104/11/19 | 90,43 % | 84,55 % | 87,39 % |
| Tectonic, ataque | 144/16/30 → 144/16/30 | 90,00 % | 82,76 % | 86,23 % |
| Tectonic, nota completa | 144/16/30 → 144/16/30 | 90,00 % | 82,76 % | 86,23 % |

Altura exacta, ataque ±50 ms y, para completa de comando, final ±máx(50 ms, 20 % de la duración), con guardas y ámbitos históricos de 16F. En Tectonic el recuento no cubre toda la mezcla. Ocho emisiones de kit en Neon y una en Tectonic descartadas **solo de la puntuación tonal** y conservadas aparte. Cero ganancias y cero pérdidas de identidades en ambos bancos, porque no se aplicó ninguna edición. No es una certificación de ausencia de regresiones de una edición que nunca se aplicó.

| Entrada | RAW tonales | Evaluadas con PCM | De omisiones compartidas expuestas | Aceptadas | Tiempo del prototipo, s | RSS de proceso, KiB |
|---|---:|---:|---:|---:|---:|---:|
| Neon Skyline | 121 | 6 | 4 | 0 | 0,090 | 113312 |
| Tectonic | 220 | 0 | 0 | 0 | 0,037 | 95608 |
| Caesium, solo bombo | 0 | 0 | 0 | 0 | 0,017 | 113312 |

En **Neon**, 112 RAW quedaron fuera de margen o sin propietario y 3 por propietario ambiguo; los 6 restantes fallaron la comprobación acústica. No se probó solo donde se conocía el acierto: las seis operaciones salieron del recorrido completo, cuatro coinciden retrospectivamente con los ataques objetivo. En **Tectonic** se volvió a ejecutar Dettato stock con observador pasivo para disponer de los 220 RAW y del GROUPED **sin filtrar por etiquetas** como entrada (84,522 s y 1.610.384 KiB RSS). Sus recuentos históricos se reprodujeron; para la única omisión de octava no se postuló una división. El solo de bombo proviene del [corte 285](CAESIUM-KICK-INTERVENTION-285.md): cero oportunidades en RAW tonal, no prueba de abstención frente a candidatos difíciles que sí se expongan. Costes incrementales x86-64, no Raspberry Pi; el RSS incluye proceso y librerías, no es exclusiva de cada algoritmo. [Evidencia sellada](RAW-HELDOUT-REATTACK-EVIDENCE-300.json), SHA-256 `35776a87f2032e6eafabcd098c4515eb3814ea98e3f3685c30ccf80167628503`.

**Decisión:** conservar el diagnóstico y el QA; **no incorporar** el selector ni flexibilizarlo en estos bancos. No se valida con reserva independiente. Si hubiera una siguiente orden, el problema concreto que queda es distinguir nuevos ataques ocultos en una nota sostenida con evidencia realmente separable, no unir emisiones. Se termina tras 299 y 300, sin más tareas automáticas ni cambios en Codex, PR #119, maestro, PRACTICE o hardware.
