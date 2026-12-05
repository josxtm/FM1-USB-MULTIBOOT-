# TECTONIC-RAW-END-ADMISSION-259 | El render nuevo no admite una resta causal

05/12/2026 · Fase 15D. **BLOCKED para contrastes causales de fin en la mezcla original.** El WAV histórico congelado de Tectonic sigue siendo válido como entrada de evaluación. Dos renders nuevos con el mismo proyecto y la ruta de muestras resuelta no coinciden entre sí ni con ese PCM. No se usaron para sustituir el histórico, convertir un final de comando en final audible ni ajustar un corrector.

## Qué se comprobó

El corte 253 localizó tres finales RAW prematuros en Tectonic. La siguiente prueba predefinió comparar cada nota intacta, omitida y acortada, para medir si su contribución acústica continúa tras el fin RAW. Antes de toda intervención se exigió que el render íntegro se repitiera muestra por muestra. Si el mismo proyecto cambia sin intervención, su resta no identifica la contribución de una nota.

Mismo [proyecto LMMS de Farbro](https://github.com/LMMS/lmms/blob/94363be152f526edba4e884264d891f1361cf54b/data/projects/demos/Farbro-Tectonic.mmpz), [crédito y licencia CC BY, versión no indicada](https://github.com/LMMS/lmms/blob/94363be152f526edba4e884264d891f1361cf54b/data/projects/demos/LICENSES.TXT). LMMS 1.2.2, código GPL-2.0-or-later, AppImage fijada; salida float32 estéreo a 44,1 kHz, recorte de frames [604.800, 1.209.600). Dos procesos con HOME limpio, Qt sin pantalla y SDL dummy, calidad `-x 1`. Desde un directorio con las muestras de serie disponibles en la ruta relativa `samples`, ejecutar `AppRun render <proyecto> -a -s 44100 -x 1 -o <archivo.wav>`. El control sin resolver la ruta de la forma de onda también se registró, sin reclamar que fuera un render válido.

Se compararon muestras y huellas PCM, no metadatos de cabecera. Después del fallo de la repetición, se ejecutó **una prueba separada de procedencia**, sin presuponer aditividad: dos renders por copia, una dejando las pistas tonales 7–9 y otra solo el charles 15, activas con su configuración original; silenciar los demás instrumentos sin eliminar buses ni automatizaciones. Ninguna de las dos copias es el original publicado.

| Comparación en el recorte | Frames distintos de 604.800 | Pico absoluto de diferencia | RMS de diferencia |
|---|---:|---:|---:|
| Dos renders completos con ruta resuelta | 585.574 | 0,092163 FS | 0,001410 FS |
| Renders completos resueltos contra el histórico | 604.600 / 604.763 | 0,092174 / 0,062343 FS | 0,001477 / 0,001456 FS |
| Dos renders tonales 7–9 | 604.779 | 0,031100 FS | 0,000799 FS |
| Dos renders de charles 15 | 18.631 | 0,052859 FS | 0,001180 FS |

Excluir el charles no hace determinista esa cadena tonal. El brazo separado de charles también discrepa. Esto no identifica qué plugin o estado de síntesis causa cada diferencia, y no demuestra aditividad de los brazos. Tampoco es solo un sello de tiempo RIFF. No se han restado renders de notas omitidas ni acortadas. El orden musical permanece intacto y no se calcula un cambio de F1.

La repetición de Dettato sobre el WAV **histórico** produjo 220 RAW y 170 GROUPED totales de traza (incluidas las emisiones que luego filtra el ámbito de evaluación). Se localizaron los mismos tres casos por altura, ataque y tiempo de comando: faltaban entre **200,53 y 202,93 ms** hasta el final de comando. Al comparar solo los dos re-renders **sin intervención**, ninguna de las 123 ventanas locales de 220 muestras entre el final RAW y el de comando superó RMS 0,0001 FS (máximo **0,0000586 FS**). Esto acota el ruido de repetición observado en esas ventanas; no es una corroboración de que la nota continúe, ni autoriza a eludir la admisión bit a bit del ensayo. Una hipótesis futura podría medir pares nulos y pares intervenidos en varias repeticiones, con bandas y ventana predefinidas y resultados separados del histórico. No se ha ejecutado ese diseño.

## Transferencia

**Reproducir la admisión, no incorporar un corrector.** Si una futura cadena conserva capacidad de render determinista, fijar también la correspondencia PCM con la entrada que vaya a evaluar o declarar una realización nueva con todas las métricas separadas. Mientras tanto, para `RECOVER-PREMATURE-RAW-END` conviene usar otra cadena determinista con referencias secas y procesadas, en lugar de relajar la puerta de esta. Ni una resta de dos renders distintos ni un tiempo de comando establece el final acústico. El PCM 223/230 congelado y sus notas siguen sin cambios.

[Manifiesto y evidencia agregada](TECTONIC-RAW-END-ADMISSION-EVIDENCE-259.json), SHA-256 `14360fdc90011e9d1fc18674b6d5463bb91c4a25fb8b3bd61d40854db52c121e`. Comparador NumPy 2.3.5 / SciPy 1.17.0, x86-64, métrica de recursos en manifiesto, sin rendimiento físico ARM64. `confidence:null` y `BLOCKED_FOR_SELECTION`. PR #119 y maestro privado intactos.
