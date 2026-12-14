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
El render de referencia es aproximado y no equivale al Acid-303 ni a un TD-3-MO calibrado. El informe contiene SHA-256 del WAV, eventos de gate y trazas MIDI. Memoria sintética de 64 slots; no reproduce datos de fábrica. Pruebas adicionales del codec original: `python -m unittest discover -s tests -p test_commander_adapter.py -v` (pendientes de ejecutar en el runner).
## Motor principal
```sh
sh tools/build_acid303.sh /ruta/checkout-acid303 /ruta/resultados
```
Script de upstream fijado por SHA; requiere checkout exacto o red para obtenerlo, compilador C++17 y sha256sum. No usa SDK de Akai ni GUI. El primer intento real se detuvo por DNS, no por compilador.
## Documentación
[Guion](ROADMAP.md) · [Arquitectura](ARCHITECTURE.md) · [Auditoría upstream](UPSTREAM-AUDIT.md) · [Historial](HISTORY.md) · [Incidencias](KNOWN_ISSUES.md) · [Fuentes](SOURCES.json).
Sin conexión MIDI/USB física, niveles CV calibrados, ROM propietaria o automatizaciones nuevas. No es un destino CHO habilitado ni modifica rutas de órdenes. Integración central propuesta por PR #244; aplicar FM1-DOCUMENTATION-STANDARD.md y políticas de archivo para futuros entregables privados.
