# FM1 SCREEN · FELUCCA 1.8.4 · AUDIT-01
**Dictamen:** PASS del renderer virtual y de la custodia; puente pendiente de entrega verificable; sincronización física no evaluada.

## Alcance e identidad
- Informe auditado: `fm1-screen/docs/FELUCCA-184-VALIDATION.md`, blob `fd3e6f4a77ba68308a99d835753a62aa2722eaa8`.
- [CI 48899683877 / job 150387209003](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/48899683877/job/150387209003), revisión `da4afcd06846923f6fd0ff6393a090e39795bbd4`. [Original 16582133359](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/48899683877/artifacts/16582133359): **398.979 bytes**, CRC PASS en 10 entradas, SHA-256 `e4d993e61fdf8299b55620345ef22b02470fac97c84ac74b0de26bc6e28620d8`, coincide con Actions.
- El [tag oficial v1.8.4](https://github.com/hugelton/Felucca/releases/tag/v1.8.4) resuelve a `a099e112dafc1654127ad5c9e560257dd0d31159`, el mismo commit que declara el ZIP. `firmware/src/felucca.c` en ese commit declara v1.8.4. Submódulos consignados en el manifiesto CI: BSP `9670b5d34082700d0a7413eb6264abe1756c0ece`; Engines `9a304aac5b2c29b14f38b8c7777f2dea5531bb92`.
- `felucca.wasm`: **806.310 bytes**, SHA-256 `d4a73d499656b319d1cd88fd9b0fe2f5adc719cce3da59a6ad22e26f5d8b4f3b`; coincide con el manifiesto y ambos JSON. Compilador registrado: Emscripten 3.1.74, `1092ec30a3fb1d46b1782ff1b4db5094d3d06ae5`. Se cotejó el binario entregado y su procedencia registrada; no se reconstruyó ni se declara reproducibilidad de la compilación.

## Reproducción del framebuffer
Se ejecutó dos veces en procesos Node v24.24.0 el [probe original fijado al SHA de CI](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/da4afcd06846923f6fd0ff6393a090e39795bbd4/fm1-screen/tools/felucca-wasm-probe.mjs), con WASM original, sin dispositivos. Inicialización, borrado NOR virtual, master 700, arranque virtual y 1.024 llamadas de 128 muestras. Cada ejecución y cada JSON coincidieron byte a byte con su original respectivo. Los cuatro frames miden **115.200 bytes**, 240 × 240 × 2, SHA-256 `be958ccdd96fa929898101e6677192c0f6732683456668be04d62c7009378642`. Dibujos 4 → 105; reloj de audio virtual 44.100 Hz. No es una prueba de dos estados musicales diferentes.
  
**Orden de bytes: alto primero en el volcado RAW.** El [worklet original](https://github.com/hugelton/Felucca/blob/a099e112dafc1654127ad5c9e560257dd0d31159/web/emu/worklet.js#L116-L120) lee palabras con Uint16Array; el [visor original](https://github.com/hugelton/Felucca/blob/a099e112dafc1654127ad5c9e560257dd0d31159/web/emu/index.html#L405-L421) intercambia los bytes antes de extraer RGB565. Inspección visual A/B: alto–bajo conserva la pantalla oscura, el indicador azul y los textos grises; interpretar los mismos bytes al revés produce verde y magenta. El fondo dominante contiene `21 04` (36.086 píxeles): 0x2104 correcto, 0x0421 en el control invertido. No inferir el orden de otros transportes a partir de este volcado. Lámina derivada A/B (no original): SHA-256 `6f8e6fa56aedd13fa19abecca91cfc7724cf34d95d3e6b71c4559f087eb72e3d`.

Reproducción desde una extracción de solo lectura (ejecutar desde el directorio de extracción; `probe.mjs` es el archivo fijado arriba; salidas a una carpeta aparte):
```sh
sha256sum felucca.wasm frame.rgb565 replay.rgb565
cmp frame.rgb565 replay.rgb565
node /ruta/probe.mjs felucca.wasm /tmp/audit-frame.rgb565 > /tmp/audit-probe.json
cmp frame.rgb565 /tmp/audit-frame.rgb565
cmp probe.json /tmp/audit-probe.json
```
Decodificar cada par `a,b` con `p=(a<<8)|b`; canales de 5/6/5 bits en posiciones 11/5/0. Usar `p=(b<<8)|a` solo como negativo. Esta operación no altera los originales.

## Custodia
**VALIDATED_DUAL**. Se recuperaron los ZIP de Almacén Central y Dropbox, se recalculó tamaño, CRC y SHA-256 y se compararon byte a byte con Actions. MASTER FILE INDEX rev. 36 releída, entrada única. No se repaquetó, no se publicaron binarios ni enlaces privados.

## Puente CODEXJOS y LCD físico
**Puente: pendiente de publicación identificable por SHA.** AUDIT-01 no certifica el puente ni implementa cambios. Para su revisión: fijar SHA y CI, anclar binario y formato de píxel al WASM auditado, verificar geometría y los dos vectores originales, incluir byte invertido, trama truncada/fuera de orden, pérdida, desconexión y reconexión. Acreditar explícitamente procedencia de la imagen, cobertura vigente por sesión, y cero intentos/bytes TX en las pruebas pasivas. No atribuir paridad del estado FL, ni activar un transporte sin autorización.
  
**LCD físico: no evaluado.** El renderer arranca con NOR virtual en blanco y solo observa su memoria interna; ni el contador de dibujos ni el reloj virtual proporcionan un reloj, un estado o una trama del equipo real. La verificación física requiere captura pasiva con procedencia y secuencia del propio dispositivo, o evidencia óptica sincronizada si no hay salida acreditada. Medir geometría/color y latencia con una referencia temporal común; distinguir imagen congelada de cobertura válida tras una pérdida. No se midieron latencia, cadencia, sincronía, reproducción de estado real ni paridad óptica. Cero pruebas físicas y cero envíos a dispositivos; ningún cambio de Android, firmware o puente.
