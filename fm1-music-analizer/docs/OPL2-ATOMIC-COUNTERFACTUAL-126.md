# OPL2-ATOMIC-COUNTERFACTUAL-126 · un reataque no revela por sí solo el final precedente

**2026-12-04 · Fase 14 · PASS en el contrafactual de PCM idéntico; BLOCKED para certificar independencia acústica o restaurar automáticamente.** Desarrollo sobre el caso ya conocido de [122](MONODREAM-OPL2-PAIRED-122.md) y [124](STEM-INTERVENTION-END-124.md), no reserva nueva.

## Intervenciones y trazabilidad

Con el patch OPL2 aislado de [chilling, monodream](https://lmms.io/lsp/23543), se selecciona el caso ya documentado de la extensión incorrecta del reparador y el siguiente comando contiguo de igual altura. Plan SHA-256 `b333b225e9786d408ed6fc899874977e93aeda7dbc39eda38cca361f98fbe202`. El comando original contiene dos gates de 48 ticks, sin hueco. Partiendo de copias independientes, sin tocar el proyecto ni las referencias originales:

- **A:** ambos comandos originales.
- **E:** alargar el primer gate 24 ticks (81,08 ms) conservando exactamente el comando de reataque.
- **S:** retrasar solo el segundo ataque 12 ticks (40,54 ms), sin variar su longitud.
- **X:** aplicar E y S a la vez.
- **H:** fusionar ambos gates en un comando sostenido de 96 ticks, conservando el fin nominal original del segundo.

LMMS 1.2.2 fijado como en 122; renders estéreo f32 a 44,1 kHz, dos ejecuciones correctas por variante. Reconstitución del PCM de A y del bombo idéntica a la congelación de 122, incluida su suma f32, sin aceptar un archivo solo por el nombre. Todas las variantes tienen prefijo, hasta 20 ms antes del segundo comando, idéntico al original. Una segunda lectura mide la mezcla con idéntico bombo sumado al mismo tiempo y ganancia.

## Hallazgo reproducible y límite

**E y A son bit a bit idénticos en todo el bloque PCM** (2.316.800 tramas), en las dos repeticiones; SHA-256 `2e45948ef610117ef65de164b2b6cc5efb179aaf0de475a9d5a242f0e9cda17d`. Por tanto, en este par, dos duraciones del primer comando difieren 81,08 ms sin una muestra distinta si se preserva el reataque. No existe un criterio basado solo en este PCM que elija entre ambas duraciones. No se afirma que la prolongación concreta de Dettato sea idéntica o correcta, ni que todos los patches se comporten así.

**H** sí modifica el audio del entorno del segundo ataque (diferencia RMS 1,649× el RMS original), y se repite exactamente. Este contraste confirma que fusionar las notas no conserva la onda, pero **no** que el final precedente sea recuperable. La hipótesis de que se puede confirmar ambos campos de tiempo por la misma evidencia queda rechazada para E/A.

**S** no se repite exactamente: 377 tramas distintas entre las dos ejecuciones, entre −4,58 y +4,08 ms del segundo comando original y diferencia de 0,03540039 FS como máximo. Por ese motivo se bloquea, según el plan, la certificación del factorial `X−E−S+A`. La magnitud exploratoria, publicada para ambos renders sin elegir uno, es 0,404–0,437× RMS del original en la ventana [−20,+160] ms. No tratar esto como estimación estable. E, X y H sí repitieron exactamente. El bombo idéntico no rompe la igualdad A/E.

## Transferencia

No promover reparación ni fusión automática. Conservar la atribución de **inicio del segundo evento**, **final de comando del primero** y **fin operacional de su audio** como variables separadas. Un reataque observado puede proteger el segundo ataque, no certificar por sí solo un final previo, y un caso físicamente indistinguible obliga a abstenerse salvo procedencia externa suficiente. No se ejecutaron motores en variantes ni se alteraron sus TP/FP/FN de producción.

[Manifiesto](OPL2-ATOMIC-COUNTERFACTUAL-126.json) con las dos ejecuciones de los cuatro brazos, hashes correspondientes y parámetros. NumPy 2.3.5 y SciPy 1.17.0 para verificar PCM. Proyecto Creative Commons (by) según LSP, sin versión declarada; no se comparten audio, proyecto, MIDI ni pesos. `confidence:null/BLOCKED_FOR_SELECTION`.
