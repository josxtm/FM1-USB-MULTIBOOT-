# FM1 ANALIZER

Laboratorio Android para investigar la pantalla LCD de 240 × 240 y las comunicaciones MIDI del M-VAVE FM-1. Application ID `com.josxtm.fm1analizer`, Android 10 o superior. Captura RX ONLY, inspección USB/BLE, reproducción offline y exportación de evidencias. El ensayo activo es opcional y se limita a la familia identificada de Atlatl.

1. Conecta el FM-1 y elige un puerto en **Conexión**.
2. Abre **Discovery Lab** para examinar las observaciones. Con Atlatl 1.2.5, puedes autorizar un ensayo LCD acotado.
3. Sella la captura y exporta el ZIP de sesión o su informe en **Informes**.
4. Para trabajar sin instrumento, importa una captura o inspecciona un archivo en **Firmware**.

Desde este directorio:

```bash
./gradlew :core:test :app:lintDebug :app:assembleDebug
python3 tools/synthetic_session.py FM1-SINTETICO.zip
```

- [Continuidad del desarrollo](docs/HANDOFF.md)
- [Especificaciones y diagnóstico de Atlatl](docs/PROTOCOL_SPECIFICATIONS.md)
- [Fuentes y atribuciones](docs/RESEARCH_EVIDENCE.md)
- [Genealogía](docs/FIRMWARE_LINEAGE.md)
- [Comprobaciones y pruebas físicas](docs/TEST_REPORT.md)
