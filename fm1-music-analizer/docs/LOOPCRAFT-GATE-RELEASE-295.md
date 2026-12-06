# LOOPCRAFT-GATE-RELEASE-295

**Fase 16D · 6 de diciembre de 2026 UTC.** En el [corte 294](LOOPCRAFT-BASS-CAUSAL-CLOCK-294.md), suprimir una nota dejaba un residuo que se extendía más allá de la siguiente. Aquí se preserva el ataque y se adelanta únicamente su Note Off, para separar el comienzo de la respuesta al gate de la desaparición tardía de esa diferencia.

## Diseño

[First Light de LoopCraft, revisión `fee5a3c`](https://github.com/storytold/loopcraft/tree/fee5a3c42c7bf7a46cdf9516befbe07ae5b1ac20), obra original de sus autores incluida en el proyecto MIT o Apache-2.0. Compilación con Rust 1.95.0 y lockfile original; receta en [292–293](LOOPCRAFT-FIRST-LIGHT-292-293.md). No se redistribuyen WAV, proyecto, MIDI ni código. La pareja de control nativa conservó los SHA de mezcla, inserto bajo y MIDI del corte 292.

Seis eventos iniciales de la primera exposición del patrón Bass, ventanas congeladas antes de renderizar. En cada proyecto independiente, `note.set` en canal 5, patrón 2, índice 0–5, `len=24` frente a 48 ticks, 96 PPQ, 126 BPM. Esto adelanta el Note Off 119,05 ms sin alterar ataque, altura, velocidad ni ganancia. Al repetirse el patrón, el MIDI confirma tres cambios de duración, ningún otro evento modificado y ningún comando añadido. Solo se puntúa antes de la segunda exposición. Dos controles independientes por variante, con WAV/MIDI exactos entre ellos.

Cuatro salidas: mezcla nativa, Bass en solo sin cambios, Bass en solo sin limitador de máster, Bass en solo sin el limitador y sin los dos efectos de su inserto (compresor y distorsión). Se usan `mixer.removeEffect` en máster 0 ranura 0, e inserto 4 ranuras 1 y 0 donde aplica. En el último brazo “seco” significa sin esos efectos; se conservan el filtro y la envolvente del sintetizador. No hay normalización, reasignación de notas ni cambio de referencia para favorecer un brazo.

Criterio fijo: dos canales PCM16 44.100 Hz, 1.344.000 tramas por render; diferencia entera por encima de 2 LSB en alguno de los canales. Exigir prefijo exacto hasta 10 ms antes del Note Off corto, primer residuo no antes de −10 ni después de +50 ms de ese Note Off y 100 ms limpios antes de la siguiente repetición del patrón. Un límite del residuo tras el inicio siguiente no se admite como final local de la nota. La cola del residuo no equivale por definición a cola audible ni a final de gate. Las variantes son contrafactuales para evaluación únicamente.

## Resultados

Todos los pares de control fueron bit a bit reproducibles y conservaron el MIDI. Las tres geometrías del bajo no tienen el mismo WAV, como se esperaba al retirar efectos; tampoco se confunden con stems aditivos. **6/6 por salida:** el primer cambio supera 2 LSB una muestra antes del Note Off acortado (−0,023 ms, compatible con la discretización del reloj). El prefijo pasa y la diferencia desaparece antes de la repetición del patrón en los seis casos; el último residuo invade el ataque siguiente en todos.

| Salida | Último límite exclusivo respecto del Note Off largo | Final local admitido |
|---|---:|---:|
| Mezcla nativa | +369,456 a +485,918 ms | 0/6 |
| Bass en solo, nativo | +375,510 a +491,542 ms | 0/6 |
| Bass sin limitador de máster | +373,129 a +489,841 ms | 0/6 |
| Bass sin limitador ni efectos de inserto | +125,646 a +125,760 ms | 0/6 |

Comparación pareada: retirar solo el limitador adelanta el último residuo **1,701–35,646 ms**; retirar además los efectos de inserto lo adelanta **247,369–364,081 ms adicionales**. Esto aísla un efecto del conjunto compresor/distorsión sobre el residuo a este umbral; no adjudica un efecto individual, ni determina si el acortamiento del residuo se debe a estado, ganancia o ambos. Incluso en el último brazo queda por encima de 2 LSB **6,712–125,669 ms después del siguiente comando**. No usarlo como anotación del final audible.

Tiempo x86-64: 73,636 s de render y control para las tres rutas (programas en serie); análisis 2,043 s, 228.712 KiB RSS, Python 3.12.16/NumPy 2.3.5. No se modificaron motores, ni se hizo una nueva prueba de transcripción o ARM64.

## Decisión

- **PASS como testigo causal de la respuesta al gate** en este proyecto. El inicio de la diferencia permite comparar dos duraciones controladas; no recupera el Note Off de una mezcla sin la intervención.
- **FAIL como referencia de final local.** No reemplazar anotaciones, ni usar la diferencia como entrada del detector. Exposición de seis comandos elegibles, cuatro salidas emparejadas, una sola cadena; no son 24 eventos independientes.
- **BLOCKED** para entrenamiento y selección, `confidence:null` / `BLOCKED_FOR_SELECTION`. Buscar siguiente banco con productor y sintetizador no relacionados, reloj verificable y espacio entre eventos. Mantener el negativo y no mover el umbral para este banco. Rollback no aplica.
- [Evidencia agregada](LOOPCRAFT-GATE-RELEASE-EVIDENCE-295.json), SHA-256 `98f36e3cda8f23008050ff93c20b795706579d561fd408790ef782ad63f13fce`.
