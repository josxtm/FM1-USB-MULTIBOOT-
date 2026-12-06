# 17C · Generalización de patrones · Corte 309-DOTJAV

**Resultado: ABSTAIN_CLOCK para patrones; evaluación de notas completada.** Dettato infirió **141 BPM** correctamente, pero el reloj común prerregistrado de 306, basado en Basic Pitch, estimó **115 BPM y no superó la puerta**. No se reemplazó retrospectivamente por los BPM del proyecto ni por el reloj de Dettato. No hay patrones nuevos validados, métricas de pasos inferidos ni práctica nueva para FM-1. **No equivale a detectar cero patrones.** `confidence:null` / `BLOCKED_FOR_SELECTION`.

[Protocolo previo](PROTOCOL-17C.md) · [Métricas y hashes](METRICS-309-DOTJAV.json) · [Receta y tests](README.md).

## Banco y admisión

Se usaron únicamente ocho compases del banco histórico [Acid Techno WIP](https://lmms.io/lsp/17008), autor Cyanomixer, [corte histórico 80](../DOT-TO-CODEX-HANDOFF.md#43-acid-lb302-80-reataques-del-mismo-tono-y-gates-cortos-en-una-producción-acid). Composición distinta de Tectonic y First Light, no reserva ciega. Es un tramo nuevo del mismo proyecto original y no una obra o dataset nuevo ni el máster comercial. El recorte abarca [24, 32) compases base cero; el bajo y el lead coinciden allí. Se congeló el primer render sin corregir niveles ni mover eventos. El control de reloj aislado da un inicio a −1,34 ms del previsto a 141 BPM frente a −293,13 ms a 140; no se transcribió ese aislado. Diferencia RMS relativa del segundo render en el recorte: 3,42×10⁻⁸, por lo que este segundo PCM **no** es idéntico ni se usó como entrada. Se reconstruyeron y sellaron 104 comandos graves y 48 melódicos para evaluar, no para inferir.

## Única evaluación final de notas

TP/FP/FN y porcentajes **precisión / sensibilidad** contra comandos dentro de cada banda. FP significa emisión sin pareja admisible con el comando de referencia, no falsa nota acústica global. «Completa» se refiere a inicio y final de comando; no certifica el final audible.

| Motor / banda | Altura e inicio: TP/FP/FN · P/S | Nota completa: TP/FP/FN · P/S |
| --- | --- | --- |
| Basic Pitch · grave | 35/23/69 · 60.34 % / 33.65 % | 9/49/95 · 15.52 % / 8.65 % |
| Basic Pitch · melódica | 9/19/39 · 32.14 % / 18.75 % | 9/19/39 · 32.14 % / 18.75 % |
| Dettato · grave | 39/0/65 · 100.00 % / 37.50 % | 29/10/75 · 74.36 % / 27.88 % |
| Dettato · melódica | 38/0/10 · 100.00 % / 79.17 % | 30/8/18 · 78.95 % / 62.50 % |

Se conservaron separadas la ruta kit (105 emisiones Dettato, sin puntuar) y una emisión tonal Dettato fuera de soporte físico. Basic Pitch no emite una ruta kit separada. 100 % de precisión de ataques Dettato en este ámbito no equivale a 100 % de cobertura: se omitieron 65 comandos graves y 10 melódicos.

## Patrones, abstención y práctica

| Banda | Pares de referencia 16 / 32 / 64 | Pares validados Dettato | Pares validados BP | Pasos omitidos / añadidos |
| --- | --- | --- | --- | --- |
| Grave | 0 / 3 / 1 | N/D | N/D | N/D |
| Melódica | 7 / 3 / 1 | N/D | N/D | N/D |

Las parejas de referencia son ventanas comparadas, no motivos distintos. El candidato de reloj BP no alcanzó ajuste de ataque 0,55 ni flujo 0,025 (observados 0,258 y 0,0103); no se abrió una segunda evaluación. Dettato sí admitió 141 BPM, pero eso **no verifica ninguna secuencia de pasos**. No se generó HTML, MIDI, archivo de práctica ni patrón inventado; Tectonic 304 sigue siendo el ejemplo manual ya válido. Una futura evaluación solo podría probar otro criterio de reloj si se congela primero y se autoriza como un encargo separado.

## QA y límites

- Una captura stock útil por motor sobre el mismo WAV; el primer arranque BP se detuvo **antes** de inferir por faltar mir_eval. Se instaló la dependencia (0.8.2) sin cambiar modelo, entrada, umbrales ni protocolo. Salidas y reloj sellados antes de abrir la referencia musical para evaluar.
- **27 tests PASS:** 10 de 304, 5 de 305, 6 de 306 y 6 del adaptador nuevo, incluido el caso de una omisión que se repite idéntica en ambas vueltas. No se repitió la inferencia ni se usó separador.
- Linux x86-64 CPU: BP 2.15 s / 250.6 MiB RSS, Dettato 74.89 s / 1562.9 MiB RSS. Tiempos de proceso de laboratorio, no medidas del MSI Windows/GTX 1060 ni del FM-1.
- Solo código, pruebas, documentación, hashes y métricas agregadas. Sin cambios en CodexJav, Dot original, PRACTICE, el maestro privado ni la PR #119.
