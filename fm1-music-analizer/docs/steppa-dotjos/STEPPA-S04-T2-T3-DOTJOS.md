# STEPPA-S04-DOTJOS-T2-T3 · verificación de host, MIDI Maker y STEMS

8 de diciembre de 2026 UTC. **Verificación estática PASS.** T2 integral: **BLOCKED_HOST_WINDOWS_X64 / BLOCKED_RIGHTS**. T3 integral: **BLOCKED_STEMS_SAMPLE / BLOCKED_RIGHTS**. Sin audio generado, instalación, Win64, plugins ejecutados, hardware, corpus S05 ni acceso a reserva. No es validación del motor. El equipo disponible es Linux x86_64 (kernel 6.18.64), sin Windows conectado, Wine, PowerShell ni validador VST3 instalado. La plataforma objetivo sigue siendo **MSI Windows x64, GTX 1060**; no se sustituye por otro host.

## Procedencia fijada

| Entrega | SHA |
|---|---|
| [#142 registro maestro](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/142) | `0fcd1a39203b2badab77b77d26947100c0228ecc` |
| [#144 contrato científico y formatos DotJav](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/144) | `be1bb79d7c0f270bfe93f54f03846897427c0568` |
| [#145 R1 CodexJav](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/145) | `b72227daf2e60f85c6dc7009d2aeaa08fcc41c5a` |
| [#147 auditoría independiente DotJav](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/147) | `81267ce4e1b504a3cb3a5d5fb743f276312324e7` |

### Documental contrastado con bytes

Se consultó en memoria el [ZIP Windows STEPPA 1.0 de DanZai](https://danzaimusic.com/firmware/steppa/plugins/STEPPA-1.0-Windows-plugins.zip), 17.116.242 bytes, SHA-256 `a59afbd1a0bbfc3ce58522a5fe609ca23fda189497656853ad20c25edfd1a9c0` (coincide con #144). `ZipFile.testzip()` sin error. Se comprobó `PE\0\0` a `e_lfanew`, máquina AMD64 `0x8664`, PE32+ `0x20b`, en los tres binarios `Contents/x86_64-win/*.vst3`. Directorio Certificate Table (0,0): no se encontró Authenticode **embebido**, no se evaluó firma de catálogo, comportamiento o seguridad.

| Binario | SHA-256 |
|---|---|
| STEPPA | `a185a22aaba99d4355072338b9796ca9d80109ec365fed0a9150c83debba0cf4` |
| DRUMS | `0da719ffce505d133587b01bea422680a97b88fd917c1daaff04efde62c87cf3` |
| DRUMS FX | `f099273ae5448dcefe38730b17a7ec17386b2134b5c5f0c10fe438fbb6da67ad` |

Se verificaron HTML público y binarios WASM embebidos (extraer Base64 con prefijo `AGFzbQ`, comprobar cabecera WASM y SHA-256); las huellas coinciden con #144.

| Activo | Bytes | SHA-256 |
|---|---:|---|
| [MIDI Maker HTML](https://danzaimusic.com/firmware/steppa/plugins/midi-maker/) | 583.601 | `dafe405815ac0d7e5a7894a89d34d012390a70f4e02e53ff973365fda6097e3c` |
| MIDI Maker WASM | 431.713 | `594c55f88cd98934971cad09b779cd9aac784d9d35fa8b9900302484819ddfb8` |
| [STEMS HTML](https://danzaimusic.com/firmware/steppa/stems/) | 1.503.233 | `3107389de30e1606226111e7eb18b91f1b72148a43432923175f5436d6bebb81` |
| STEMS WASM | 1.097.695 | `48c5952c0373cb1516d9a0054cc0f3b9c2c77e3bb75ebb9dccef43dfb91385dd` |

El HTML y WASM no prueban funcionamiento offline ni render. Los dos SMF Maker históricos se citan como evidencia de DotJav, no se reejecutaron aquí. No se suprimen los diez pares candidatos a metadatos de su SMF original; una máscara externa requeriría perfil aprobado, procedencia y ejecución autorizada. El formato interno de `.steppajam` no queda validado por extensión o interfaz gráfica. Los sitios muestran «All rights reserved». OFL 1.1 en el ZIP se refiere a Barlow, no a la licencia global de los plugins. [SDK VST3](https://github.com/steinbergmedia/vst3sdk) y plugins son activos separados. Descarga pública, gratuidad y hashes no conceden por sí solos permiso de uso para corpus, entrenamiento, redistribución, publicación o comercialización. No se publicó ni ejecutó material del titular. Falta acreditar alcance y evidencia de permisos por activo/finalidad.

## T2 · siguiente ensayo autorizado

Un único FL Studio x64 fijado según el [flujo oficial DanZai](https://danzaimusic.com/firmware/steppa/plugins/), host y plugins autorizados, receta/proyecto y estado de plugin sellados. STEMS no sustituye al host. Enrutar el mismo SMF original a los plugins STEPPA/DRUMS según receta, no duplicar DRUMS FX como tercera rama de instrumentos: es efecto de entrada. Abrir la misma sesión, sin red, con dos arranques limpios; fijar BPM de host, bloques y buses, PDC, preroll, cola y [Trim PDC silence](https://www.image-line.com/fl-studio-learning-content/fl-studio-online-manual/html/fformats_save_export.htm). No descontar PDC dos veces. Acreditar entrega real de Note On/Off, CC y bend a los plugins, offsets y mapa de parámetros ([nota oficial VST3](https://steinbergmedia.github.io/vst3_dev_portal/pages/FAQ/Communication.html)); ver eventos en piano roll no demuestra recepción. Medir dos anclas independientes inicio/fin por bus, residual ≤2 ms, longitudes, formato y desviación real, SHA tanto de archivo como PCM. Sin traza o licencia, diagnóstico y no admisión. No confundir los dos masters descritos por el fabricante con equivalencia al hardware.

## T3 · siguiente ensayo autorizado

Usar solo JAM auténtico propio y autorizado, desde archivo, sin FM-1 ni WebMIDI; no iniciar Send. Dos exportaciones limpias offline con mismos flags de loops, cola y modo. Empezar por AUTO y marcar SONG incompleto si el archivo contiene solo su número; comparar Bass joined/split. Formato anunciado 44,1 kHz/24 bit/estéreo, inicio común, opción cola 2 s (88.200 frames adicionales esperados a esa frecuencia; comprobar), efectos por stem y master posiblemente no lineal. Verificar bytes RIFF/PCM, roles, longitudes, anclas por bus cuando se pretenda ground truth, SHA-256 WAV y PCM, clipping, huecos y variabilidad. MIX menos suma de stems solo como diagnóstico; no obligar igualdad. El determinismo anunciado no se midió. Si falta activo, permiso o procedencia, **BLOCKED**, sin sustituto sintético que se haga pasar por real.

**Rollback:** no activar host ni promover archivos a corpus sin aceptación y permiso; no se han cambiado producto, plataforma, SDK, motor ni pesos. Las únicas publicaciones son documentación/huellas propias. No se contactó a titulares ni se anexaron ZIP, HTML de terceros, WAV, MIDIs o JAM.
