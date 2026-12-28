# EMU-SOUND-003 · Catálogo sonoro STOCK · R1

**Recuperación parcial.** Un WAV privado verificado de Felucca 1.8.4. V15 y Tether 1.2 pendientes de recuperar. Se indexan nueve casos históricos de STOCK y siete contenidos PCM distintos por SHA-256. Se pudo medir uno de los siete.

[Directiva](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/276#issuecomment-8154181960) · [Rectificación de antecedentes](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/276#issuecomment-8154146759) · [Exclusividad STOCK](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/276#issuecomment-8154166369) · [Índice técnico y contrato de datos](catalog.json)

| Firmware | Fuente | Dictamen de recuperación | Uso en SEQTIK STUDIO |
|---|---|---|---|
| Felucca 1.8.4 | USB IN, 44100 Hz | VERIFIED_PRIVATE_WAV · 1 de 3 contenidos. Señal activa en mezcla con panel y MIDI. | Referencia técnica privada. Sin identificación de instrumento aislado. |
| V15 | Tap DAC, 44118 Hz | BLOCKED_MISSING_PCM · 0 de 2. Capturas sin caracterizar. | Sólo índice. El control de actividad USB PCM24 de otro motor no se aplica a STOCK. |
| Tether 1.2 | USB IN, 44100 Hz | BLOCKED_MISSING_PCM · 0 de 2 contenidos en 4 casos. | Sólo índice. El mismo hash bajo entradas diferentes no acredita silencio ni respuesta a las notas. |

## Evidencia contrastada

- [#227](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/227) y [acceptance.json](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/a6fe2754533471ecc95afaf357eb27645cbbb367/fm1-practice/knowledge-base/emulator/headless/evidence/EMU-CJ-002/acceptance.json). El SHA de PCM16 oficial corresponde a official16. No se hallaron bytes de ese caso. La captura recuperada es distinta pese a tener el mismo tamaño.
- [EMU-CJ-003](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/ec7ea14f3c18e4c8ec4b75cd1da2f06454b3bbee/fm1-practice/knowledge-base/emulator/headless/evidence/EMU-CJ-003/README.md) y [results.json](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/ec7ea14f3c18e4c8ec4b75cd1da2f06454b3bbee/fm1-practice/knowledge-base/emulator/headless/evidence/EMU-CJ-003/results.json). Se filtró por el ejecutable STOCK 0.6.0 SHA-256 `dcd6016abb2c8166e919ff9b4742543f04b1df916c568b5fe80afdf1774302b6`. En 9/9 casos se cotejaron petición canónica, firmware, hash de recibo, manifiesto, formato y referencia de artefacto. CAPTURE_VERIFIED describe la ejecución histórica. El estado actual depende de la disponibilidad de los bytes.
- [OPT-NATIVE-PILOT-002, acta de aceptación](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/233#issuecomment-7767669974). Las raíces A y B del 16 de diciembre contienen el mismo PCM y los mismos siete archivos entre sí. Son ejecuciones históricas con la misma solicitud, no un control de reposo y una toma activa. Coinciden con native-felucca-184 en petición y PCM. La procedencia recuperada es la copia de OPT, sin atribuir al ZIP CJ-003 un archivo que no lleva.
- Las búsquedas cubrieron el área FM1 de Dropbox, ambos Drive conectados y expedientes relacionados. Los JSON de los dos ZIP CJ coinciden byte a byte con GitHub. Se comprobaron CRC y listas SHA256SUMS. No se encontró en Drive otra copia accesible de los PCM pendientes. Los enlaces de custodia quedan fuera del repositorio.

| Expediente | Bytes del ZIP | CRC · miembros | SHA internos | SHA-256 ZIP |
|---|---:|---:|---:|---|
| EMU-CJ-002 | 1998883 | 15/15 | 14/14 | `6263d08253cf3b8c8c1817a54c3b9894a9d253a5a43ceaac8ae96519b47f5ea3` |
| EMU-CJ-003 | 2086572 | 73/73 | 72/72 | `2964e0202e17e3d73fb15c6d0357c49eb6e17811c3cd815aeeb6692cbea0699a` |
| OPT-NATIVE-PILOT-002 | 765713 | 46/46 | 45/45 | `2e4de9c96649032caee03da0d1b1de590aed92a69d9e5ba37e44cf68a57bd874` |

**Diferencia entre recibos.** El SHA del recibo CJ-003 es `a871321ffb33a0e6240e4dfbe78b28a7bef10c569585842ca6d2d9dd9da3f312`. El de OPT A/B es `03bfebee68a9f7e999eec2bd892897fa81b8768f82ba28b2039532ea292b1912`. Se verificó la igualdad de los manifiestos JSON como datos, con distinto orden serializado, y de los recibos salvo la referencia al manifiesto. Ambos hashes se conservan. Los recibos carecen de firma de autoridad.

## Índice de capturas

Estéreo PCM16 little endian. Cada fila conserva el caso original aunque comparta contenido. Las claves completas están en [catalog.json](catalog.json).

| Caso | Panel | Eventos de nota solicitados | Bytes PCM | Cuadros | SHA-256 abreviado | Bytes localizados |
|---|---|---:|---:|---:|---|---|
| official16 | No | 4 | 429936 | 107484 | `db4abb81b2129ffe` | No |
| native-felucca-184 | Sí | 2 | 429936 | 107484 | `b740cc7e9f6727e5` | Sí |
| native-felucca-184-no-panel | No | 2 | 429936 | 107484 | `e3287ba68100b4f0` | No |
| tether-standalone | Sí | 0 | 426948 | 106737 | `4f5dede267fa5c78` | No |
| tether-standalone-no-panel | No | 0 | 426948 | 106737 | `bd3f8ba802cee2e5` | No |
| native-tether-12 | Sí | 2 | 426948 | 106737 | `bd3f8ba802cee2e5` | No |
| native-tether-12-no-panel | No | 2 | 426948 | 106737 | `bd3f8ba802cee2e5` | No |
| native-v15 | Sí | 2 | 494116 | 123529 | `20478810af24d233` | No |
| native-v15-no-panel | No | 2 | 494116 | 123529 | `08ae1b64ecf6457c` | No |

**Localización de pendientes.** La referencia de cada caso se encuentra en EMU-CJ-003, en `receipts/<caso>/run/manifest.json`. En el directorio de ejecución original se buscaría `run/usb.raw` para Felucca y Tether o `run/frames/audio.raw` para V15. El ZIP de recibos no contiene estos miembros. No se conoce una ubicación accesible de las seis cargas PCM restantes. Conservar su estado sin regeneración.

## Felucca · conversión offline y medición

Se encapsularon los 429936 B en memoria como RIFF/WAVE PCM formato 1, dos canales de 16 bits, 44100 Hz, 176400 B/s, alineación 4. Sin normalización, remuestreo, relleno ni recorte. Se verificaron la cabecera por campos, la reapertura, los 107484 cuadros y la igualdad exacta del bloque data. El WAV entero de 429980 B coincide con el histórico y con la segunda descarga privada de Dropbox. Se conservó la copia existente sin duplicarla.

- PCM y data SHA-256 `b740cc7e9f6727e5ff553c0a8e9ec36f344f247e0d58bc6a66860f716c9b9e64`
- WAV SHA-256 `e63460f8c2d9f2b0f3451857b61f214448326e0fb3a8f1929387b0137cc32e94`
- Duración de la señal capturada 2,437279 s. El guion duró 2800 ms virtuales. 2436 paquetes, 0 vacíos y 0 underruns según recibo. Origen temporal absoluto sin acreditar.

| Canal | Pico absoluto | Pico dBFS | RMS lineal | RMS dBFS | Media en unidades PCM | Muestras en extremos |
|---|---:|---:|---:|---:|---:|---:|
| L | 13172 | −7,916 | 1354,724 | −27,672 | 0,881 | 0 |
| R | 13098 | −7,965 | 1287,088 | −28,117 | 0,716 | 0 |

Medición sobre todos los cuadros por canal. Referencia dBFS de 32768, RMS como raíz de la media cuadrática, extremos −32768 y 32767. L y R difieren en 60967 cuadros. Hay señal activa. No se efectuó escucha, atribución por voz ni validación de calidad perceptual. El guion incluye panel, SysEx y nota USB. No permite inferir causalidad exclusiva de la nota ni latencia absoluta.

## Contrato de intercambio propuesto · SEQTIK STUDIO y MUSIC ANALIZER

1. **SEQTIK STUDIO** indexa por case_id y request_sha256, conserva perfil, firmware, procedencia y tipo de estímulo. Deduplica el contenido por hash PCM, fuente, frecuencia, canales y bits sin fusionar casos. Sólo VERIFIED_PRIVATE_WAV habilita referencia técnica en custodia autorizada. Mantener el WAV fuera de bancos de instrumentos y del proyecto distribuible.
2. **Intercambio privado** mediante referencia autorizada independiente del índice público. Comprobar SHA-256 de archivo y de data, canalización estéreo, formato, tasa, longitud y cuadros antes de aceptar. Rechazar cualquier discrepancia. No renombrar DAC como USB. Sin bytes verificados, wav y analysis permanecen nulos.
3. **MUSIC ANALIZER** devuelve métricas por canal vinculadas a case_id, pcm_sha256 y wav.sha256, con revisión del análisis, unidades y ventana. ACTIVE_MIX describe el contenido medido. UNCHARACTERIZED indica falta de medición, nunca silencio. Un origen temporal nulo impide asignación automática a eventos de la secuencia. Sin modificación de proyectos ni integración desplegada.

**Cierre.** CODEXJAV, un agente, coste adicional 0 €. Lectura, cotejo y conversión offline. Sin repetir pruebas de ejecución, sin firmware, workflows, cambios operativos, permisos ni merge. CUSTOM 0.6.1 en STAND BY. GHA R1 no se utilizó para generar capturas.
