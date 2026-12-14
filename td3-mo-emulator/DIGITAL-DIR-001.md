# TD3-DIR-001 — Núcleo digital independiente
Fecha: 2026-12-14. Base: 891eacdd465ad21ab5b5cd6796ba437070cb77ea.
## Entrega
- VirtualDevice amplía VirtualBank: 4 consultas (modelo, nombre, versión sintética 2.0.1, configuración), 9 comandos de configuración y lectura/escritura de patrones. Basado en Commander DESIGN.md fijado a e5b0d9ab3e1cfdc69e684ebe1078202277b5a7a4, evidencia física de tercero, no propia. Config inicial sintética, no valores de fábrica. Identidad de protocolo no implica ejecución del firmware.
- Banco completo 64 x 123 bytes = 7872 bytes. Importación transaccional, validación de direcciones y duplicados, preservación de payload. Snapshot JSON con SHA-256 de contenido (integridad, no autenticación), configuración y banco; guardado exclusivo mediante hard link local, sin sobrescritura, requiere filesystem compatible. No se archivan datos de usuario ni se envía MIDI físico.
- MidiInput: entrada de mensajes completos (no parser de flujo/running status), notas monofónicas, prioridad, accent por umbral, transposición, legato/multitrigger provisional, bend lógico, CC74, CC120/123 y transporte por fuente DIN/USB lógica. Configuración capturada al crear el receptor, no se actualiza automáticamente. Clock se cuenta, no gobierna aún el secuenciador. No hay MIDI Thru, USB del SO, síntesis en directo, tracks ni panel exacto. Los comportamientos de borde requieren medición.
## Uso
Desde td3-mo-emulator, Python >=3.12:
~~~python
from td3mo.device import VirtualDevice
from td3mo.midi_input import MidiInput
from td3mo.virtual import frame
d = VirtualDevice()
d.exchange(frame(0x1b, bytes([2])))
m = MidiInput(d.config)
m.receive([0xfa], 'midi_usb')
m.receive([0x90, 36, 110], 'midi_usb')
d.save('snapshot-new.json') # ruta nueva, padre existente
restored = VirtualDevice.load('snapshot-new.json')
assert restored.export_bank() == d.export_bank()
~~~
## Evidencia
Python 3.13.5, reconstrucción exacta de virtual.py (blob a0d84fdf71c3e5f94162168039769845cd5eab33).
Ejecutado: python -m unittest discover -s tests -v en árbol local mínimo, 16 PASS, 0 FAIL, 0.017 s. Incluye 10 DeviceTests + 6 InputTests; no reejecución conjunta de los 30 tests históricos. Fuentes Git verificadas: device.py c0834a7e54687afe9d2c9bf39b3c2a019f18a9af, test_device.py 1e9bde9ba25c1f83b5fffaa9928e40b497b7050c, midi_input.py 1d58029a45e8b47e41a7904a1eae95a3fe4e7928, test_midi_input.py 02c24cab3a48ed5dc2703d9d08e81dc1753b757e.
Sin pruebas físicas, CI, motor nativo ni cambios en ramas de agentes. La suite completa deberá ejecutarse tras integración. F04/F05 avanzan; F07/F08/F10 abiertos. Track Mode experimental pendiente; no se inventa una superficie SysEx. Sin automatizaciones nuevas.
