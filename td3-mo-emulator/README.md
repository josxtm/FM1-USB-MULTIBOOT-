# TD-3-MO EMULATOR LAB
ID: td3-mo-emulator | Estado: infraestructura inicial, motor NO implementado.
Objetivo: banco headless compartido para reproducir comportamiento analógico y digital del Behringer TD-3-MO, sin GUI, HTML ni APK. Separado de TD-3 PRACTICE y del emulador FM1; interoperabilidad futura mediante adaptadores explícitos.
Base de arquitectura: main 11d3ecb6d285c854a27979e99fe929cd6a28c0ad, FM1-UNIVERSE v1.5.0 (blob JSON c223910f54b2c415b15cb1a4cdd63bc57e668bfa).
## Entrada y operación
Python 3.10+ estándar, desde este directorio:
```sh
python -m td3mo capabilities
python -m unittest discover -s tests -v
```
El comando solo declara capacidades; no produce sonido ni conecta hardware. Consultar ROADMAP.md, ARCHITECTURE.md, SOURCES.json, KNOWN_ISSUES.md y HISTORY.md.
## Límites
Offline por defecto. Sin USB/MIDI físico, firmware propietario, conexión CV real, automatizaciones nuevas ni importación de código externo hasta revisar licencias y SHA. No certificar fidelidad sin ensayo comparativo. Aplicar FM1-DOCUMENTATION-STANDARD.md y política de archivo para futuros entregables privados. No es un destino CHO habilitado ni modifica rutas de órdenes. Mantenimiento por ejecución autorizada.
