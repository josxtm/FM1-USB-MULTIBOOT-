# NULLSAMPLE-PITCH-CLOCK-BP-288–289 · Altura nominal, trayectoria y pitch bend

**288: diagnóstico verificado. 289: FAIL como mejora, por pérdidas de puntos previamente correctos.** Fase 16D, 5 de diciembre de 2026 UTC. No hay cambio de producción.

## Hipótesis y protocolo

Una nota estable emitida por el transcriptor puede coincidir con la altura programada y no con el sonido instantáneo. La matriz de contorno de Basic Pitch podría aportar una trayectoria más fiel sin editar notas. Ambos conceptos se compararon sobre [la traza física del oscilador del 287](NULLSAMPLE-NATIVE-TRAJECTORY-287.md) y no sobre el MIDI convertido en verdad acústica.

[Nullsample (nullsample.maqsudjon.com)](https://huggingface.co/datasets/Maqsudjonpolatov/nullsample-multitrack/tree/3b22000b2f3dffc69b9d7654ca62e53f1b153754), licencia audio/partitura CC BY 4.0, semilla `NULL-0001`. MP3 de mezcla y bajo aislado decodificados por FFmpeg 7.1.5, 5.027.210 tramas por brazo. Se conservaron PCM idénticos al 286. Basic Pitch 0.4.0 (Apache-2.0), ONNX Runtime 1.20.1 CPU, SHA de modelo `2c3c1d144bfa61ad236e92e169c13535c880469a12a047d4e73451f2c059a0ec`, media estéreo y `resample_poly(1,2)`, solape 30, umbrales 0,5/0,3/duración mínima 11. Se sellaron las emisiones antes de leer la traza de evaluación. No se usaron stems ni referencias para modificar la inferencia de la mezcla.

## 288 · Presencia de altura en intervalos emitidos

En las 20 ventanas corroboradas se muestrearon +60 / +100 / +140 ms respecto del comando: 60 puntos. En cada instante se buscó una emisión válida con altura semitonal coincidente y cuyo intervalo contuviera ese instante. No es matching de ataques ni notas, ni se puede adjudicar una fuente a partir de una coincidencia en mezcla. En **34/60** casos difieren el target MIDI y la altura instantánea semitonal del oscilador.

| Ámbito | Alturas coinciden con soporte / sin soporte | Alturas distintas: ambas | Solo trayectoria | Solo comando | Ninguna |
|---|---:|---:|---:|---:|---:|
| Bajo aislado | 26 / 0 | 0 | 0 | 18 | 16 |
| Mezcla | 13 / 13 | 1 | 1 | 4 | 28 |

El control de coincidencia con trayectoria +5 semitonos dio 0/60 en ambos ámbitos. No sabemos cuántos de los positivos de mezcla pertenecen realmente al bajo. Hubo 111 emisiones en aislado y 510 en mezcla, ninguna fuera del soporte. Recursos x86-64: 2,72 s después de cargar para aislado y 4,00 s para mezcla; RSS máximo acumulado del mismo proceso tras cada brazo 933.672 y 1.639.708 KiB. No son mediciones de Raspberry Pi.

## 289 · Pitch bend original como evidencia lateral

Se releyeron las activaciones selladas del 288 y se habilitó solo `include_pitch_bends=True` con los mismos parámetros. **Los 111 + 510 eventos conservaron exactamente inicio, final, altura nominal y puntuación.** En cada posición se midió el bend nativo en tercios de semitono, retenido entre posiciones equiespaciadas como las que usa el exportador, y la vista acotada a ±2 semitonos (límite positivo del campo MIDI). Criterio: ±50 cents del trazo instantáneo, con mínimo de tres nuevos apoyos en aislado, cero pérdidas y nulo aumento del control +5. No se cambió la cuantización de los eventos ni se reescribió el MIDI.

| Ámbito | Puntos respaldados sin bend → con bend | Nuevos | Perdidos | Negativo +5 |
|---|---:|---:|---:|---:|
| Bajo aislado | 26 → 29 | 11 | **8** | 0 → 0 |
| Mezcla | 15 → 15 | 2 | **2** | 0 → 0 |

Bend sin recorte y vista limitada a ±2 dieron el mismo resultado en **estos puntos**, no una equivalencia universal ni validación de enrutamiento MIDI polifónico. El total mejora levemente en aislado pero introduce regresiones; conservar el control negativo y **no activar el método como corrector automático**, ni reajustar sus umbrales en este banco. RAM del reprocesado 289 no medida.

## Decisión y transferencia

El intervalo nominal se conserva inalterado; una candidata a trayectoria debe acompañarlo como campo separado con procedencia, cobertura y abstención explícitas. Para estudiar una mejora se requiere otro mecanismo y otra cadena, por ejemplo una trayectoria obtenida del PCM con ambigüedad cuantificada en mezcla, nunca inferida del comando. Las 60 sondas proceden de una obra y no equivalen a 60 notas, a precisión/sensibilidad o a un conjunto independiente. `confidence:null` / `BLOCKED_FOR_SELECTION`. Rollback: conservar desactivado el bend para selección y no convertir su vista diagnóstica en salida musical validada.

- [Evidencia 288](NULLSAMPLE-PITCH-CLOCK-BP-EVIDENCE-288.json) SHA-256 `b0e71a5b3748909f582afb22014874deb7448b6ee708210dfba90b2df893e910`; protocolo `5896f6f4c546f88090cfc4a8d2a87404dd0646e468a43750691c967e7ec448c4`.
- [Evidencia 289](NULLSAMPLE-BP-BEND-EVIDENCE-289.json) SHA-256 `950b19664e502779dbfb99b3531e8b20d8bb81aedd525af78372ac5580e04ad4`; protocolo `8ce5888b3f11ab87cbc2233c4fe57cf27fd6e0c6026e54bab645064e9ded1c61`.

Solo agregados y hashes. No se publican PCM, partitura, curvas individuales, activaciones ni pesos.
