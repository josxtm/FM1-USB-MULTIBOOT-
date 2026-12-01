# Criterios de validación y seguridad

| Nivel | Evidencia aceptable | Alcance |
|---|---|---|
| 1. Enlace anunciado | URL play del catálogo que pasa el filtro del motor | No acredita página accesible. |
| 2. Página cargada | PAGE_LOADED_ONLY y respuesta observada | No acredita arranque. |
| 3. Frame observado | FRAME_RECEIVED / EMULATOR_FRAME_OBSERVED | No acredita audio. |
| 4. Control enviado | INPUT_SENT, selector y huellas antes/después | No acredita función musical correcta. |
| 5. Ejercicio | Todos los pasos aplicables con expectativas observadas | Motor actual mantiene NOT_EXECUTED. |
| 6. Física | Hardware, firmware, entorno, resultado y evidencia propia/externa | Motor actual mantiene NOT_EXECUTED. |

## Adaptadores existentes

| Firmware | Fuente auditada por motor | SHA de referencia |
|---|---|---|
| AMB-1 | https://charlesvestal.github.io/fm1-amb/emu/ | d6eb8b44e41e9da24b656cf3d1049a0e69a2b730 |
| LOOM-8 | https://charlesvestal.github.io/fm1-loom/emu/ | 36411706b9d1597b38a7a04e738f2eb01499e076 |
| SY1 | https://fenderberg.github.io/fm1-sy1/emu/ | 06341767b87ba3552aa5d4fe9ed76ad70dc68336 |

Los tres adaptadores comprueban URL publicada y URL final, selector de encendido y canvas; el frame se observa mediante las señales esperadas de la página. Solo envían FX/HOME virtuales y registran hashes. El SHA es de la referencia auditada, no una verificación criptográfica de la página remota en cada ejecución. La versión de catálogo no es detección de versión en ejecución. En otras páginas solo se observa carga.

## Restricciones no invasivas

El código intenta bloquear APIs MIDI, USB, serial, HID y Bluetooth mediante script inicial. Deshabilita descargas, bloquea service workers y filtra métodos de red a GET/HEAD/OPTIONS y URLs que pasen su comprobación HTTPS; aborta URLs FWSC. Estas medidas reducen riesgo, no son una garantía universal de aislamiento de red o de seguridad de contenido de terceros. Ejecutar solo en contexto autorizado y sin hardware asociado. No utilizar SAVE, REC, RESET, instalación ni controles no auditados. No conservar capturas de terceros, secretos o firmwares.

## Pruebas del motor

[test_emulator_qa.py](../test_emulator_qa.py) cubre filtro de URLs, orden de selección, plan e identidad de reanudación, resultados duplicados o incompatibles, reintento de lectura transitoria y rechazo de reenvío incierto. Los ensayos de recuperación usan mocks: no equivalen a navegación real. PR #86: 12 pruebas y sintaxis correctas, navegador omitido por condición del workflow. [Historial](HISTORY.md).

El resultado de una prueba debe separar PASS/FAIL/SKIPPED/NO ACREDITADO de los estados específicos del motor. No sumar observaciones históricas como nuevas pruebas ni dar por válido un ejercicio por un cambio de hash.
