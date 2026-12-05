# Fase 14 · cortes 203–205: auditoría atómica y finales RAW

05/12/2026 UTC · Auditoría 021 · `confidence:null` / `BLOCKED_FOR_SELECTION`. No se modifica la rama de Codex, la PR ni el maestro. No se publica PCM de terceros, pesos ni código privado. No se midió una mejora de F1 musical.

## 203 · CODEX-ATOMIC-REVIEW · PASS acotado a QA; no es un aplicador

Se fijó [Codex 338eb56](https://github.com/josxtm/FM1-USB-MULTIBOOT-/commit/338eb56ef3eaa6d36321aa87c37804c180dfc48f), PR #119 en borrador, y [CI 47509620258](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47509620258) SUCCESS. Se extrajeron los tests y documentación de **ese** archivo, sin cambiar el código. SHA del archivo: `dd90af1d215f6b53dfd98e6647392ed5f93a477f5d2ba699a49d01a788a0630e`. Suite local: 97 PASS, 1 prueba opt-in ONNX inicialmente omitida; las dependencias locales no son una reproducción del lock de CI. El opt-in se ejecutó después y pasó con Basic Pitch 0.4.0, ONNX Runtime 1.20.1 CPU y el modelo SHA `2c3c1d144bfa61ad236e92e169c13535c880469a12a047d4e73451f2c059a0ec`. Tres vectores de silencio nativo PCM16 muestran 0 no finitos en este ejecutor para 21.830 muestras (lote 1) y 43.844 (lotes 1/2), pero el hash del mapa de ataque global de 171×88 cambia entre lotes 1/2. El caso corto **no reprodujo** aquí los NaN que se habían medido en 199; tampoco prueba que hayan desaparecido en el otro ejecutor. No se decodifican notas en este diagnóstico, de modo que no se infiere un cambio musical. Siete comprobaciones adicionales de contrato, no una reserva musical:
 
1. Extender A de [0,10, 0,25) a [0,10, 0,40) mientras B ocupa [0,30, 0,45) en la misma pista y pitch: abstención.
2. La extensión y retirada de B juntas pasan **solo** a estado diagnóstico si el fixture aporta evidencia. No prueba que B sea falso.
3. Dos propuestas de recuperar p64 en [0,10, 0,40) y [0,35, 0,55) se abstienen las dos aunque no haya IDs de destino compartidos.
4. Si la segunda comienza exactamente en 0,40, las dos pasan a diagnóstico; la cuarentena MIDI sigue aparte.
5. Un campo auxiliar `previous` obsoleto no se valida contra el stock. El revisor no implementa compare-and-swap por valor anterior de la transacción.
6. Un reemplazo atómico que cambia pitch e inicio también pasa esa revisión geométrica. No se puede asumir que un `replace` genérico implemente las restricciones de `restore_end` sobre otros campos.
7. Si la cardinalidad de aciertos no cambia pero la referencia matched cambia, el auditor devuelve una identidad perdida y otra recuperada; una no compensa la otra.

El baseline de las seis pruebas de propuestas quedó sin mutar y ninguna permite aplicación automática. **Transferencia:** antes de reutilizar esta capa como previsualización ejecutable de 202, exigir revisión/identidades/valores anteriores y restricciones según subtipo; no convertir la coincidencia del hash de WAV/traza en autenticación ni convertir `diagnostic_proposed` en permiso de edición. La suite no demuestra aquí paridad musical de Dettato bajo todos los proveedores ni nuevos bancos.

## 204 · RAW-END-DIFFERENTIAL-RELEASE · FAIL como corrector

**Hipótesis nueva.** En una pista directa autenticada cuya voz está identificada, probar una firma de amortiguamiento **relativo** de parciales, calibrada en otras notas de la voz. La ganancia común no imita en principio la caída relativa de h2/h3 respecto a h1. No estimar por fase ni por energía sola. Entrada: par de candidatos de final RAW y REPAIR de la misma identidad y PCM directo. Salida: propuesta de devolver exclusivamente el final RAW, o abstención. No recibe la referencia de la nota en evaluación.

**Protocolo.** Calibración sintética de una voz aditiva, 16 ejemplos, seed 204600; desafío de 8×40, seed 204601. No es una reserva por productor ni una ejecución de Dettato. PCM 16 kHz, MIDI 40–54, candidatos separados ≥160 ms. Hann 40 ms en centros −90/−50/+30/+60/+90/+120 ms y amplitud previa de cada h1–h3 ≥0,002 FS. Para cada centro posterior, restar la media previa en dB de cada línea y después el cambio dB de h1 de los cambios h2/h3. Plantilla: mediana por casilla de los 16 ejemplos. Aceptación diagnóstica si RMSE RAW ≤2,5 dB, el límite REPAIR carece de firma (ausente o RMSE ≥6 dB), y no se supera 17 % de amplitud previa h1 en cortes de 25 ms de RAW+150 ms hasta REPAIR+150 ms. El candidato tardío correcto, notas con retorno, la ganancia común, el release distinto y la falta de procedencia deben conservar el stock. Dependencia: Python/NumPy 2.3.5; geometría y datos propios sintéticos. No se escribe la transcripción.

| Control (40 por fila) | Propone RAW |
|---|---:|
| Release temprano generado | 37 |
| REPAIR tardío legítimo | 0 |
| Cambio de ganancia común | 0 |
| Release lento no calibrado | 0 |
| Reataque posterior | 0 |
| Solo retorno de efecto, sin pista directa | 0 |
| Pista no verificada | 0 |
| Sostenido con atenuación interna por parcial que reproduce exactamente el PCM del positivo | 37 |

TP/FP/FN de la **decisión de prueba**, no de nota completa: **37/37/3**, precisión 50,00 %, sensibilidad 92,50 %, F1 64,91 %, cobertura 23,13 %, abstención 76,88 %. Coste observado ~0,37 s y ~29 MiB para los 320 casos y calibración (un hilo BLAS). No hay cifra de ganancia/pérdida musical; stock intacto. Los 40 pares con PCM idéntico son un control de observabilidad, no 40 falsos autónomos de una canción. La pista directa por sí sola no distingue el inicio del release del comando MIDI que lo produjo; el resultado tampoco marca el final audible. Sin aplicar a Neon ni a nuevas reservas: el corte ya falla antes de esa puerta. No repetir cambiando solo tolerancias.

## 205 · SUNVOX-SCOPE-TAP-ADMISSION · FAIL en este protocolo

Se comprobó si `sv_get_module_scope2` (SunVox 2.1.4d, API de visualización int16) podía aportar la pista síncrona exigida por 201/204, sin confundir un rerender aislado con la captura original. [Proyecto Immelmann de Jimsey](https://www.jimsey.org/assets/sunvox/lagrange-point/Immelmann.sunvox), ya usado en diagnóstico, no reserva nueva; [biblioteca oficial](https://www.warmplace.ru/soft/sunvox/sunvox_lib-2.1.4d.zip). Captura nativa 44,1 kHz, primer segundo sin normalizar, consultas inmediatamente después de cada callback (64, 512 y 2.048 frames, dos repeticiones), ambos canales del Output y del módulo ensayado. Solo a efectos de comparación se convirtió int16 a escala de 32768; no se alteró el original.

En cada tamaño, el PCM float32 del callback fue idéntico entre repeticiones; los 4 flujos de scope **no** fueron idénticos y no se alinearon a la salida. Los 12 cotejos del Output dieron correlación global máxima en valor absoluto entre 0,0874 y 0,3709, incluso buscando desfase; el bus float supera 1 FS y scope es int16. Recibir exactamente 44.100 muestras por canal no acredita su reloj ni su precisión. No se admite como toma directa en este modo. Este resultado no descarta que exista otro método para una captura DSP con reloj explícito; no se debe rescatar sumas o identidades a partir de estas muestras.

[Manifiesto de QA y hashes](PHASE14-EVIDENCE-203-205.json), SHA-256 `00c6f70b2490e8dd63ff473e189eb20d92cde0d104d6952c35d71c47b19c74e1`. Los 203–205 no añaden una aprobación musical. Registrar primero un testigo de la propia fuente con un reloj y procedencia verificables, o cambiar de mecanismo.
