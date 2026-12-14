# TD-3-MO EMULATOR LAB
ID td3-mo-emulator | Estado: prototipo offline parcial; motor de circuitos pendiente de ejecución.
Banco headless independiente para el comportamiento analógico y digital del Behringer TD-3-MO. Sin GUI, HTML ni APK. No accede a hardware ni modifica firmware.
## Operación
Python 3.12+ (codec externo usa StrEnum). Desde este directorio:
```sh
python -m td3mo capabilities
python -m td3mo.reference fixtures/diagnostic.json diagnostic.wav diagnostic-report.json
python -m unittest discover -s tests -p test_virtual.py -v
python -m unittest discover -s tests -p test_reference.py -v
python -m unittest discover -s tests -p test_contract.py -v
```
El render de referencia es aproximado y no equivale al Acid-303 ni a un TD-3-MO calibrado. El informe contiene SHA-256 del WAV, eventos de gate y trazas MIDI. Memoria sintética de 64 slots; no reproduce datos de fábrica. Pruebas adicionales del codec original: `python -m unittest discover -s tests -p test_commander_adapter.py -v` (ejecutadas: 2 PASS, patrones sintéticos).
## Motor principal
```sh
sh tools/build_acid303.sh /ruta/checkout-acid303 /ruta/resultados
```
Script de upstream fijado por SHA; requiere checkout exacto o red para obtenerlo, compilador C++17 y sha256sum. No usa SDK de Akai ni GUI. El primer intento real se detuvo por DNS, no por compilador.
## Documentación
[Guion](ROADMAP.md) · [Arquitectura](ARCHITECTURE.md) · [Auditoría upstream](UPSTREAM-AUDIT.md) · [Historial](HISTORY.md) · [Incidencias](KNOWN_ISSUES.md) · [Fuentes](SOURCES.json).
Sin conexión MIDI/USB física, niveles CV calibrados, ROM propietaria o automatizaciones nuevas. No es un destino CHO habilitado ni modifica rutas de órdenes. Integración central propuesta por PR #244; aplicar FM1-DOCUMENTATION-STANDARD.md y políticas de archivo para futuros entregables privados.

## Native bridge and logical synchronization
- `td3mo.sync`: offline MIDI Clock/Start/Stop (24 PPQ), logical pulse traces at 2/24/48 PPQ and pitch target in octaves, gate/accent/slide. No calibrated volts or physical I/O.
- `td3mo.native`: request validator and local subprocess bridge to `tools/native_voice.cpp` (20 normalized upstream controls, F32LE). Explicit native binary required; no silent fallback to reference synthesis. `tools/build_acid303.sh` builds both harness and adapter from pinned clean checkout. `tools/acid303-manifest.json` pins minimal source blobs. Real build still blocked by source transfer; upstream AGPL obligations must be respected before redistribution. No native binary published.

## Sesión integrada offline
```sh
python -m td3mo.run fixtures/diagnostic.json output/session --backend reference
python -m unittest discover -s tests -v
```
El directorio debe ser nuevo. Devuelve audio.wav (PCM16 mono), trace.json (notas MIDI, reloj, Sync y controles lógicos) y report.json (identidad de backend, muestras y SHA-256). Admite steps normalizados o pattern_message_hex (trama SysEx completa de 123 bytes, no ambas). Con SysEx la opción triplet viene del patrón. El motor native exige --executable explícito, sin fallback; se identifica como external_native_unverified hasta acreditar la compilación. No hay acceso físico. Suite Python completa: 30/30 PASS; equivalencia de WAV/traza entre patrón sintético SysEx y pasos normalizados comprobada.

## TD3-DJ-001 · Interoperabilidad diagnóstica
[Auditoría, comandos y pines](docs/TD3-DJ-001.md) · [Matriz de panel y puertos](docs/TD3-DJ-001-MATRIX.md) · [Protocolo físico futuro](docs/TD3-DJ-001-CALIBRATION.md). La CLI `td3mo.interop` verifica una sesión existente, no ejecuta el motor ni envía datos. No hay perfil TD-3-MO admitido por FM1 Emulator Lab v1.
