# STUDIO CAPTURE — candidato funcional offline (R1)

**2026-12-25 UTC · DOTJAV · EMU-STUDIO-FUNCTIONAL-RESTORE-002 · NO EJECUTABLE DE FIRMWARE.** [Alcance A–E](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/276#issuecomment-8065639775). Conserva SOP [d4b9625f](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/d4b9625fb2fafdd095d3430099d54177c781780a/docs/module-coordination/fm1-studio-lab-emulator-sop.md), FM1-DOCUMENTATION-STANDARD y el original. Inventario main consultado en `4723660deea399a58a010f844fc499abb5aceaad` (FM1-UNIVERSE.json blob `d72c3a46886098a4e37eabdfd6abc38ab0f491a0`). No se crea nuevo destino ni módulo central.

## Función y límites

`studio_capture.py` solo procesa bytes: PPM P6 240×240 → PNG RGB8, decodificación PNG limitada a ese formato nativo (filtros PNG 0–4), rechazo explícito de CRC, tamaños, formato, divergencias RGB y hashes. Timeline con indices sucesivos, reloj nominal de 16 ms, referencias a cambios consecutivos y unicidad de hashes separadas. Marcadores intencionados dentro de ventana y marcadores adicionales explícitamente separados. Inspección del subconjunto de tokens de panel históricamente observado, no traductor general de gestos ni productor de comandos. No certifica mapa físico; el signo se registra como signo de token, no como sentido físico independientemente observado. Recibo de metadatos anclado por pines externos; no certifica aislamiento/procedencia del ejecutor. No motor, shell, RPC, E05, NEXUS, colas, credenciales, red ni nueva capa de aislamiento. No lee rutas de consumidor en el núcleo. El arnés histórico acepta solo un ZIP con tamaño y SHA exactos, lo lee sin extraer ni ejecutar contenido; verifica pines de los miembros seleccionados y no imprime comandos, secuencias, audio, binarios ni capturas.

`profile.json` es un descriptor **informativo deshabilitado**, no registro de admisión, launcher ni permiso. El PIN del launcher histórico es referencia de procedencia, no validación para uso actual; el launcher futuro permanece `null`. No se añade ni modifica ningún mecanismo de aislamiento. Ante entradas sin pin, incompatibilidad, marca fuera de ventana, recibo erróneo o registro incompleto se rechaza; incluso los datos coherentes devuelven `execution_allowed:false`, `admission:NOT_GRANTED`, `live_status:UNKNOWN`, `provenance:NOT_ATTESTED`. Esto no asegura o certifica una sesión de emulación. No confundir firma, integridad, estado live y autorización. Los límites de lectura offline son defensivos y no son las cuotas H03 del anfitrión futuro.

## Pruebas ejecutadas

Python 3.12.16; sin dependencias externas. En este directorio:

```text
python3 -B -m unittest -v test_studio_capture
python3 -OB -m unittest -v test_studio_capture
python3 -B historical_parity.py /ruta/autorizada/expediente-original.zip
python3 -OB historical_parity.py /ruta/autorizada/expediente-original.zip
```

F01 1, F02 11, F03 11, F05 14: **37/37 PASS normal y -O**, mismas pruebas. F04: dos recorridos históricos NAV y FINAL, doce pares seleccionados: PPM original y PNG original con bytes de RGB iguales, nueva codificación PNG con paridad RGB. 2.297 filas de timeline, 109 cambios consecutivos, 30 marcas programadas + una marca adicional de observación (logo) y 117 tokens de panel (sin interpretación musical/publicación de secuencia), verificados contra metadatos y pines de los miembros; informe idéntico normal/-O. Solo muestra, no reiteración 446 pares ni validación de artefactos no seleccionados. Las capturas son de archivo, no nuevas. `parity.json` conserva únicamente referencias agregadas/hashes de imágenes, sin images ni artefactos privados. La prueba de F03 no interpreta notas o melodías, solo estructura/orden/ventana/release y signo del control ya suministrado. Fixtures de colores sintéticos identificados como datos de prueba, nunca LCD de firmware.

F06, F07 y F08 **NOT_EXECUTED**. H01–H06 siguen pendientes de admisión efectiva de anfitrión. No se repiten preflights. No ejecutar firmware, ni crear nueva guía o promover candidato. No hay hook ni opción que arranque motores. Candidato reversible retirando esta rama/directorio, sin efectos sobre otros módulos.
