# DESIGN-001 · F04 · Melodic Techno · R1
**GO_MOCKUP_READY_FOR_F05 / NO_GO_F06_UNTIL_OWNER_ACCEPTANCE.**
Base INIT-001 (commit 482988538e0a0425267a8708375a10ae68cccabf, ZIP SHA256 7a4b4d70fe52013e18b179f19316475b824b0a53179752caa5ca801663f23bcd), V0.17 #290. No repetir F01–F03. 
## Resultado
12 PNG (seis páginas × dos ediciones), 300 dpi de metadato de raster; tablet 3200×2000 px (16:10), phone 1560×3376 px (relación 390×844, vertical). Tamaño final ZIP: 2.791.384 B, SHA256 59099e4dafb7435e5550fa4349eee9590bff02ac5477ad2d2922a6078d4913b8. Exactamente 12 PNG y nada más, CRC y hashes verificados.
- Identidad nueva: fondo papel marfil #F7F5EE, tinta #172B39, acento petróleo #076B65, dorado de portada, tarjetas blancas y colores de instrumento normalizados de F03. Tipografía Noto Serif/Bold para titulares, Noto Sans/Bold para lectura y respaldo DejaVu para símbolos técnicos (♭ y checks). Composición de libro no STUDIO LAB: no panel FM1, no HTML, no run/log. Portada usa ilustración geométrica original; 5 interiores claros.
- Misma información docente en ambos perfiles, construcción independiente en una o varias columnas, no rotación ni reducción del tablet. A 390 px de ancho, textos principales ~15–16 px lógicos, titulares ~24,5 px; validación visual en escalado de imagen, no hardware físico.
| Pág | Tema | Gráfico y fuente |
|---:|---|---|
| 01 | Portada | Arte vectorial procedural geométrico, original, no medición |
| 02 | Fundamentos | GR-001, 100/200 Hz, ventana 20 ms, 2/4 ciclos, 10/5 ms; señal modelo |
| 03 | Ritmo | GR-005, mismos eventos/velocity/accent/gate, tempo 126 BPM; phone 2×8 pasos, valores equivalentes |
| 04 | Síntesis | GR-015 esquema ADSR adaptado a preset INIT propuesto, A5/D90/S0,35/R60, gate 119 ms; comparación corte 900/450 Hz no escuchada |
| 05 | Análisis musical | GR-011 patrón gráfico, nuevo ejemplo básico armónico C menor i–VI–III–VII; voicings/MIDI correctos, no transcripción ni cita de canción |
| 06 | Taller | GR-024 adaptado a 8 compases, estados y variación, notas/velocity/gate, criterios reales esperados; no ejecutado |
## QA diferencial F04
- 12/12 se generaron, fueron decodificados y verificados contra dimensiones previstas, 12 hashes únicos y 12 CRC; comprobación de límites tipográficos y de ajuste de párrafos durante render.
- Comparación en láminas a 800×500 por tablet y 390×844 por phone, inspección de las 12 páginas; se corrigieron símbolos técnicos no soportados, superposición de etiqueta en portada phone, posición de rótulos del ADSR, separación de bloques en taller, ancho del gate y rótulo de esquema. Re-render final e inspección de muestra de taller tablet a 1200×750. No declarar prueba de pantalla física. 
- Contraste y jerarquía visual: texto oscuro sobre papel claro; roles por color y etiqueta; figura de ritmo refluida, acorde por fila phone, parámetros 2 columnas en teléfono frente tabla tablet. No maqueta escalada: mismo contenido fuente (render-report.json), ambas variantes.
- Verificación matemática: 60 000/126=476,190 ms; /4=119,048 ms; /8=59,524 ms. A+D=95, cierre 119, +60=179 ms < 238,095 ms entre contratiempo y próximo kick. Nota C2=36; A♭1=32; E♭2=39; B♭1=34. C4/E♭4/G4=60/63/67; A♭/C=60/63/68; E♭=63/67/70; B♭/D=62/65/70. Original de enseñanza, no análisis de grabación. 
- QA01–QA04 acotadas a muestra editorial; QA05 audio real, QA06 PDF final, QA07 enlaces y QR finales, QA08 independiente/aceptación no ejecutados. Drive: relectura independiente exacta, visibilidad privada sin permisos nuevos; link por canal privado, no publicarlo.
- Sin PDF, F06, audio, CODEX, Dropbox, cambios de permisos, merges ni coste. F05 requiere aprobación explícita; correcciones sólo diferenciales. 
## Reproducción
Script src/render.py (Python 3, Pillow, fontTools y fuentes Noto/DejaVu). Consume GRAPHIC-CATALOG.json de INIT, sin red ni ejecución musical. Genera PNG y render-report.json; SHA256SUMS-PNG.txt lista 12 hashes. PNG se conserva privadamente en Drive, no se adjunta binario a GitHub.
