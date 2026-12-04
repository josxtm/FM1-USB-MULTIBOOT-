# CODEX-STAGE-PARITY-110: auditoría independiente de las correcciones de Fase 13

04/12/2026. Revisión exacta [9de9b21, PR #119 en borrador](https://github.com/josxtm/FM1-USB-MULTIBOOT-/commit/9de9b2101c30757aa8a1c43b6eb522ba2f7f53e0), [CI 47416449723](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47416449723) SUCCESS. Corrí también **77 pruebas ligeras** y el vector opt-in original del observador. Ninguna escritura en la rama de Codex ni modificación del maestro. Mantener `confidence:null/BLOCKED_FOR_SELECTION`.

| Componente | Evidencia propia | Estado |
|---|---|---|
| WAV estructural | Ocho WAV admitidos: cinco codificaciones con PCM equivalente, control 1,25 sin recorte y dos WAV nativos. Seis negativos rechazados, incluidos tamaño de data fuera de RIFF, media trama, truncamiento y NaN/±Inf. | PASS, RIFF de un solo data; no RF64 |
| Evaluador Neon | Rechaza los eventos fuera de WAV incluso etiquetados percusión, el recuento incorrecto y el híbrido con CSV no preservado. Admite BP144, Det123 y el híbrido regenerado BP144. | PASS dentro de las comprobaciones implementadas; no acredita finalización de inferencia ni verifica toda la exportación |
| Procedencia BP | En cuatro entradas, la SHA del PCM mono realmente cargado corresponde al loader stock; notas y amplitudes coinciden exactamente con y sin instrumentación y la función queda restaurada. | PASS en esos casos localmente, no cambiar resampler |
| Dettato | 123 salidas idénticas a una inferencia stock anterior, incluidas 8 etiquetas de percusión; 115/115 vínculos de REPAIR coinciden con el enlace independiente. | PASS Neon; FAIL comparador con cuarentena documentada en control |
| PHASE-COH-RELEASE-79 | Once controles de ganancia y 1.526 emisiones de tres motores revisadas en cuatro capturas congeladas: igualdad exacta frente a la referencia en valor y abstención. | PASS de paridad, no activo |

## Observador y alcance de todas las emisiones

Inferencia nueva de Dettato 2.0.1 CPU, Torch 2.7.1, PCM Neon inalterado; reloj retocado 1,0. 121 RAW, 115 REPAIR y 115 GROUPED tonales, elementos y orden confirmados contra el registro anterior. Con el índice exacto que emite el observador se corroboran las siete prolongaciones de 205–272 ms y cuatro descartes correctos atribuidos en el corte 108, no solo el total. Hay dos RAW fuera de duración antes de REPAIR, ninguno fuera en GROUPED. Incluyendo las ocho emisiones percusivas no sustentadas (bus digitalmente silencioso), Dettato puntúa inicio 115/8/8 y completa 104/19/19, frente a la métrica tonal 115/0/8 y 104/11/19. Los controles no certifican percusión o instrumento a partir de una etiqueta.

**Límite comprobado (control sintético, no hallazgo en la inferencia Neon):** la salida directa de Dettato puede contener un final fuera de WAV. El comparador actual enfrenta esa lista completa con `events.json` después del filtro y reporta FAIL aun cuando el evento faltante está exactamente en `rejected-events.json`. En el control de 123 válidas más una fuera de soporte, reproduje el falso desajuste 124/123. El comprobador de referencia verifica por separado las filas elegibles y todas las cuarentenas (incluido índice y motivo) con el mismo límite de muestras/frecuencia; preserva 123, acredita el único rechazo y detecta un índice de rechazo incorrecto. No ignorar los rechazos ni interpretar el FAIL bruto como cambio de detección.

Control adicional real a 16 kHz: silencio válido de una segunda produjo cero notas con y sin traza, con los enlaces vacíos resueltos y los hooks restaurados.

## PHASE: paridad exacta e identidades

Mismos WAV oficiales [EGSet12 v1](https://zenodo.org/records/11406378) (CC BY 4.0, guitarra grabada, no electrónica ni corpus para ajuste), capturas 01/04/07/10, 48 kHz estéreo y conversión conocida promedio/2³¹ y polifase 1/3 a 16 kHz. Mismas listas congeladas de notas de BP/Dettato/v2.77 de la evaluación histórica, sin reejecutar su inferencia. Las referencias intervienen después de proponer y el motor no altera notas stock. Mecánica: comparar exactamente valor de final o abstención, no solo F1. Se cierran las diferencias de 20 µs que quedaban en dos eventos del corte 84. Tres finales propuestos, todos en la toma 01, 3/1.526, **tres ganancias y ninguna identidad perdida** (base y salida puntuadas con mir_eval). Los once controles de señal escalada también coinciden exactamente, incluidos los seis niveles bajos que antes discrepaban. No equivale a protección general de finales ni validación sobre mezclas electrónicas.

| Motor | Completa TP/FP/FN antes → después | Identidades ganadas / perdidas |
|---|---|---:|
| Basic Pitch | 221/199/176 → 221/199/176 | 0 / 0 |
| Dettato | 285/102/112 → 287/100/110 | 2 / 0 |
| v2.77 | 159/560/238 → 160/559/237 | 1 / 0 |

## Procedencia y alcance del ZIP

En Neon, stock SoXR `soxr_hq` 48→22,05 kHz conserva las 144 notas y el PCM mono previamente fijado. El WAV diagnóstico convertido por SciPy 147/320 conserva 146 y declara correctamente que su loader ya no remuestrea la entrada de 22,05 kHz. Comprobé también los dos WAV Thomasso nativos 44,1 kHz (solo y con bombo), ambos 66 emisiones exactas frente al loader estándar en el mismo entorno. Es equivalencia de observación, no elección de preprocesado ni precisión por instrumento.

Pruebas negativas adicionales del evaluador: acepta un CSV con rol/motor cambiado pero misma altura/inicio/final y un MIDI vacío en un ZIP **no híbrido**. La métrica basada en JSON no cambia. No certificar toda la entrega con ese veredicto; el control independiente de columnas y lectura/recuento de MIDI admite los tres ZIP coherentes y rechaza los dos incoherentes. Esto no resuelve el solape de voces MIDI del corte 109 ni autentica la inferencia. No se repitió MIDI-TICK-COLLAPSE porque el exportador es idéntico.

[Manifiesto sanitizado](./CODEX-STAGE-PARITY-110.json), SHA `e110c679b6b49e3d01e879a562fd62a370bd5db9b4f232826f4c126b4c766b48`. Python 3.12, NumPy 2.2.6, SciPy 1.17.0, Librosa 0.10.2.post1, SoXR 0.5.0.post1, ONNX Runtime 1.20.1, Basic Pitch 0.4.0, soundfile 0.13.1, mir_eval 0.8.2, mido 1.3.3; modelos locales con licencia declarada en sus repositorios. No se publican PCM, proyectos, listados por nota ni pesos. **Transferencia:** pruebas y contrato de dos etapas, no habilitar PHASE, correcciones por puntuación, cambio de resampler ni selección automática.
