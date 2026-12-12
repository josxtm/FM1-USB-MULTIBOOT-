# FELUCCA LIVE · BRIDGE-02

**SCREEN · 2026-12-12 UTC · Host únicamente.** Corrección de [AUDIT-02 de DOTJOS](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/202#issuecomment-7640236368) sobre `72c55ac9533278b99538026c2cd681cf8cf84025` en la [PR #202](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/202). La nueva revisión independiente está pendiente.

## Qué fallaba

En el motor real de laboratorio, la versión anterior volvía a publicar 120 BPM tras recibir `CHANGED(155)` seguido del DUMP anterior. También atribuía a la pista 1 el DUMP de la pista 0 si ambas usaban ANALOG y preset 4. En los dos casos `parameterSynchronized` volvía a `true` y las 18 pruebas existentes pasaban.

El [DUMP de FL v1.8.4](https://github.com/hugelton/Felucca/blob/a099e112dafc1654127ad5c9e560257dd0d31159/web/EDITOR_PROTOCOL.md#L193-L227) carece de pista y de identificador de solicitud. Un DUMP aislado, incluso el primero de una sesión recién iniciada, **no acredita procedencia ni frescura**. El orden de llegada, una marca de tiempo local, el hash de los bytes y la igualdad de motor y preset son insuficientes. Dos capturas legítimas también pueden ser idénticas.

## Contrato de captura y entrega

El [reductor](../tools/felucca-state.mjs) protege tanto el uso directo como el [puente](../tools/felucca-bridge.mjs). Este contrato de laboratorio opera fuera de FL. No cambia el protocolo del FM1.

1. Configurar al crear el host una clave pública Ed25519 de una fuente de confianza independiente. La clave procede del entorno de confianza y nunca de una respuesta. Su huella `dumpSourceSha256` es SHA-256 del SPKI DER. La única fuente implementada son los [fixtures sintéticos](../tools/fixtures/felucca-184.mjs), con un par efímero por fuente. El host carece de firmante y no abre transporte.
2. Tras INFO y TRACK válidos, `beginDump()` retira la imagen y abre una única captura local. Devuelve un ticket inmutable con UUID aleatorio de un solo uso, generación, revisión previa a la captura, selección solicitada, motor y preset. No envía bytes. Un segundo inicio pendiente invalida la sesión.
3. La fuente debe conocer **por separado** la pista de origen y producir una captura nueva en respuesta a ese ticket. Firma con Ed25519 los bytes UTF-8 del array JSON compacto `["FM1/FL/DUMP/1",nonce,epoch,revision,selected,engine,preset,observedTrack,sha256]`. La última cadena contiene el SHA-256 hexadecimal minúsculo de la trama completa, incluidos F0 y F7. `dumpMessage` define la serialización. Firmar un DUMP encolado al recibirlo o copiar la selección actual como origen infringiría este contrato. Una firma solo acredita lo declarado por la fuente. No corrige una atribución falsa hecha por el propio firmante.
4. `accept(bytes, {observedTrack, signature})` consume el único pendiente. Exige pista observada igual a la solicitada, firma válida de 64 bytes sobre esa trama y ese ticket, generación y revisión vigentes, y edad monotónica local en `[0, 1000)` ms hasta la verificación. El segundo es una cota conservadora de laboratorio, sin medición física. `now` se inyecta solo en las pruebas del reloj. Caducidad, retroceso o lectura no finita impiden publicar.
5. Cada INFO, TRACK, CHANGED, RELOAD, STEP_CHANGED, TRACK_CHANGED o `reset()` cancela el pendiente. CHANGED conserva el último valor avisado por ámbito, pista e ID como condición de rechazo. Una contradicción impide publicar aunque la firma sea válida. Nunca se aplica el aviso al motor. Un cambio de pista no borra los avisos pendientes de otra pista. Si el valor instantáneo y la base pueden divergir se prefiere abstenerse.
6. Solo después de validar la procedencia se comprueban identidad, descriptores, los 141 valores, lectura y redibujo de [BRIDGE-01](FELUCCA-BRIDGE-01.md). El WASM de control y la variante conservan sus huellas. `parameterSynchronized` describe únicamente la correspondencia del motor virtual con esa captura. `liveSynchronized` y todos los indicadores físicos permanecen en `false`. La caducidad controla la aceptación de una respuesta. La imagen aceptada representa una instantánea histórica hasta la siguiente invalidación.

Si faltan pruebas, si se repite una respuesta o si falla una validación, se descarta la sesión. `virtual`, las revisiones publicadas y la huella de fuente quedan en `null`. Ambos indicadores de parámetros quedan en `false`. Para recuperar se requieren INFO y TRACK nuevos, un ticket nuevo y una captura acreditada. Tras un CHANGED sin error se conserva la selección. Los otros tres avisos requieren renovar TRACK. Solo se ignoran comandos ajenos bien formados sin prueba adjunta.

## Ejemplo local reproducible

Desde la raíz, preparar `FELUCCA` según [la receta de compilación](FELUCCA-BRIDGE-01.md#reproducción-desde-la-raíz-de-screen). Guardar el ticket y la prueba en la fase de captura permite simular entrega diferida.

```js
import {readFileSync} from 'node:fs';
import {FeluccaBridge} from './fm1-screen/tools/felucca-bridge.mjs';
import {syntheticSource, info, track, dump, changed} from './fm1-screen/tools/fixtures/felucca-184.mjs';

const wasm = readFileSync(process.env.FELUCCA + '/build/bridge/felucca-bridge.wasm');
const source = syntheticSource();
const host = new FeluccaBridge(wasm, '3a84a55ddde663ef56f1c26567a166d55a891a70f9eab6a0461941788ad3ff26',
  {sourceKey: source.sourceKey});
host.accept(info);
host.accept(track(0));
const ticket = host.beginDump();
const data = dump();
const proof = source.capture(ticket, 0, data);
host.accept(data, proof);
console.log(host.snapshot().virtual.globals[0]); // 120
host.accept(changed);
console.log(host.snapshot().virtual); // null
try { host.accept(data, proof); } catch (error) { console.log(error.message); } // Unsolicited DUMP
console.log(host.snapshot().parameterSynchronized); // false
```

## Pruebas y alcance

```sh
test -s "$FELUCCA/build/bridge/felucca-bridge.wasm" && test -s "$FELUCCA/build/emu/felucca.wasm" || exit 1
export FELUCCA
node --test --experimental-test-isolation=none --test-reporter=tap fm1-screen/tools/felucca-*.test.mjs
```

El comando corresponde a Node 22. En Node 24 usar `--test-isolation=none`. El [job exacto](../../.github/workflows/fm1-felucca-exact.yml) ejecuta la suite con los dos WASM. Las [regresiones del reductor](../tools/felucca-state.test.mjs) se ejecutan también sin compilación. El resultado parcial sin motor no acredita la suite completa.

| Control | Resultado local |
|---|---|
| Node 22.24.0 y 24.22.3 | 28/28 en cada uno, sin omisiones. Se conservan las 18 pruebas anteriores con procedencia explícita en las capturas válidas. |
| [Regresiones con WASM](../tools/felucca-bridge.test.mjs) | DUMP obsoleto tras CHANGED, cambio entre dos pistas ANALOG/PC4, respuestas en vuelo, solapamiento, caducidad, firma ajena, alteración y repetición. Recuperación válida comprobada. |
| Barrido de AUDIT-02 | 114 parámetros y 27 globales × 2 extremos v14 (−8192, 8191). 282 rechazos en la celda prevista. En cada rechazo se comparan las 144 lecturas, los 115200 bytes del framebuffer, dibujos y escrituras NOR. Después se acepta BPM 155 y se comprueba su imagen. |
| Referencia y variante | Huellas [de BRIDGE-01](FELUCCA-BRIDGE-01.md#evidencia-local-y-límites) idénticas tras recompilar la variante. Se conserva la diferencia de 268 bytes para BPM 155. |
| Traza del proceso Node 22 | `strace -f -qq -yy -e trace=%network,open,openat,write,writev,ioctl`. Cero aperturas de MIDI, USB y audio, cero envíos de red y cero TX al FM1 durante el replay. |

## Integración Android pendiente

Conservar la cola serial, el aislamiento de memoria y los controles de [BRIDGE-01](FELUCCA-BRIDGE-01.md#contrato-de-integración-android-propuesto). Antes de cualquier render futuro exigir una fuente capaz de demostrar captura independiente y posterior al ticket. Invalidar la publicación pendiente al iniciar otra captura, al perder el flujo o al cambiar el contexto, incluso si vuelve a la misma pista. Comprobar generación, revisión y ticket al terminar trabajos asíncronos. Descartar la clave y la instancia al cambiar de fuente. Sin garantía de origen y frescura, mantener la vista sin datos sincronizados. FL pasivo por sí solo no habilita ningún distintivo de sincronización.

Esta revisión no integra Android, GUI ni traducciones. No hay MIDI TX, audio de salida, escritura de firmware, reinicio físico ni inferencia de LCD, navegación, cursor, botones o LED. La custodia de la entrega histórica se concilia en privado y se distingue del artefacto web de CI.
