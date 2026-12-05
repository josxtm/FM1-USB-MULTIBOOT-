# PYIN-SUB-VOICE-272 · Alternativa monofónica para subgrave seco

**Fase 16C / Auditoría 031. PASS diagnóstico acotado y BLOCKED para selección.** Nueva evidencia: la trayectoria periódica monofónica independiente de los dos motores recupera altura y límites de soporte sobre una realización seca cuyo subgrave no se modeló entrenando redes. No usarlo para sustituir silenciosamente RAW/GROUPED ni como modo universal para mezclas.

## Método y alcance

- [pYIN, Mauch y Dixon](https://www.eecs.qmul.ac.uk/~simond/pub/2014/MauchDixon-PYIN-ICASSP2014.pdf): candidatos periódicos más HMM monofónico. Implementación [librosa 0.10.2](https://librosa.org/doc/0.10.2/generated/librosa.pyin.html), [ISC](https://github.com/librosa/librosa/blob/0.10.2.post1/LICENSE.md), sin pesos preentrenados; NumPy 2.2.6. Sin red exterior por bloqueo de conexiones Python. CPU x86-64; no certificación física ni de emparejamiento ABI ARM64.
- Solo PCM original de Stanley 268, mismo que BP/Dettato 271. Mono aritmético y `resample_poly(160,441)` a 16 kHz, f0 27,5–180 Hz, frame 2.048, hop 160, centrado, resolución 0,1 semitono, otros valores por defecto. Convertir f0 sonoro a MIDI redondeado y agrupar tramas consecutivas iguales sin rellenar huecos; conservar ≥8 tramas, decisión congelada. No emplea altura de referencia, stems, MIDI, intervalos verdaderos, contexto de otro motor o etiquetas de percusión. Xcalibur fuera del alcance monofónico/registro. Validación con el matcher y ambos relojes de 271, no usar las condiciones nominales como corrección especial.
- Negativos establecidos: silencio exacto del mismo tamaño y 12 ventanas de 269 con golpe donde no se inyecta nueva fuente tonal, aunque sí existe fuente tonal previa y fondo competidor. Se examina solape con [1,10–1,25] s y se distingue de un inicio nuevo ±50 ms.

## Resultados

| Medición en Stanley seco | pYIN TP/FP/FN | Precisión y sensibilidad |
|---|---:|---:|
| Altura + ataque | 19 / 1 / 1 | 95 % y 95 % |
| Nota completa con final **operativo** | 16 / 4 / 4 | 80 % y 80 % |
| Nota completa con final de **comando** | 3 / 17 / 17 | 15 % y 15 % |

20/20 alturas en centros anotados, que no equivalen a eventos completos. Contra BP stock: 13 ataques y 16 notas completas de soporte añadidos retrospectivamente, cero identidades BP perdidas en esos dos relojes, pero pYIN pierde las cinco notas completas de **comando** de BP. Contra Dettato RAW: cuatro nuevas identidades de ataque y una perdida; dieciséis nuevas completas en soporte y ninguna pérdida en ese reloj porque RAW tenía cero; en reloj de comando conserva dos, gana una y pierde trece. Son diferencias entre salidas comparadas, **no** una unión validada. Error mediano de final sobre los mismos 19 ataques: −14,15 ms contra soporte, +105,62 ms contra comando. No inferir un Note Off exacto a partir de pYIN.

Sin emisiones en silencio. Once de doce ventanas con bombo y fondo tienen un segmento sonoro estimado que las solapa, pero **cero inicios cerca del golpe** (±50 ms). El voicing no se puede atribuir a un instrumento ni certificar como inicio: proviene de una escena con fuente previa/competidora. No se demostró separación de bajo y bombo, ni preservación de identidades de RAW, ni generalización a otros productores/efectos.

Coste: 17,69 s en primera llamada de 9,98 s (incluye la inicialización de bibliotecas y JIT), 409,4 MiB RSS de pico de proceso; mediana 0,203 s después de calentar para WAV sintético de 2 s, no extrapolar a Raspberry Pi. Sin modelos pesados ni publicación de PCM. `confidence:null/BLOCKED_FOR_SELECTION`. Obtener una segunda reserva realmente monofónica/otro sintetizador y otra polifónica con negativos exhaustivos antes de considerar un testigo. **No declarar 95 % general:** solo alcance ataque+altura en una realización seca. Rollback: módulo no conectado, no hay cambio de producción.

[Evidencia 272](PYIN-SUB-VOICE-EVIDENCE-272.json), SHA-256 `3a698fb6c445e116a7d976a528bd49dd885e6dcc2d6698d70a6a61443ddff2ab`. Incluye hashes del protocolo y resultados, sin audio, notas privadas ni pesos.
