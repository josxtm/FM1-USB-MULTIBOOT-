# TD3-CJ-001 · Acid-303 headless

**Resultado local del 14 de diciembre de 2026 UTC.** [WAV de diagnóstico](audio.wav) · [Informe de sesión](report.json) · [Mediciones](qa.json) · [41 pruebas superadas](tests.log).

El motor ejecutado fue la voz original de [Acid-303 de sd88me](https://github.com/sd88me/mpc-vst-acid303/tree/a4b6d227000abaac707228fcf0f5f448b2519a92), basada en Lemus. Se usó el [adaptador C++ existente](../../tools/native_voice.cpp) sin cambios. Base del laboratorio `891eacdd465ad21ab5b5cd6796ba437070cb77ea`, rama `feat/td3-mo-codexjos-native`. Debian 13 x86-64, Python 3.12.14, Git 2.56.1 y GNU g++ 14.2.0 con `-O3 -std=c++17`. [Licencia AGPL-3.0 y créditos](../../UPSTREAM-AUDIT.md).

## Reproducción

Ejecutar los [comandos del laboratorio](../../README.md) desde `td3-mo-emulator/`. Para cotejar los archivos publicados y repetir la sesión con una segunda compilación local, continuar en el mismo directorio.

```sh
python3 tools/verify_acid303.py third_party/acid303
(cd evidence/TD3-CJ-001 && sha256sum -c SHA256SUMS)
cmp evidence/TD3-CJ-001/audio.wav output/session/audio.wav
cmp evidence/TD3-CJ-001/report.json output/session/report.json
cmp evidence/TD3-CJ-001/qa.json output/qa.json
sh tools/build_acid303.sh third_party/acid303 output/rebuild
cmp output/build/native_voice output/rebuild/native_voice
cmp output/build/tbtest output/rebuild/tbtest
cmp output/build/df.log output/rebuild/df.log
python3 -m td3mo.run fixtures/native.json output/rebuilt-session --backend native --executable output/rebuild/native_voice
diff -rq output/session output/rebuilt-session
python3 -m tools.qa_acid303 output/rebuild/native_voice > output/qa-repeat.json
cmp output/qa.json output/qa-repeat.json
```

El [manifiesto](../../tools/acid303-manifest.json) coincidió en 9/9 blobs, incluidos los avisos y la licencia. Las [huellas del build](build.sha256) identifican los dos ejecutables locales y los registros originales. No se distribuyen ejecutables. En este entorno coincidieron los binarios, las muestras, el WAV, la traza y los informes de dos compilaciones. Cada proceso inicializa una voz nueva, sin semilla configurable. Otra arquitectura, compilador o biblioteca matemática puede cambiar los hashes. El tiempo de CPU de [tbtest time](time.log) varía incluso entre repeticiones locales y queda fuera de la comparación.

## Resultados

- **Patrón de diagnóstico.** Cuatro repeticiones a 120 BPM. 96 000 muestras a 48 kHz, dos segundos, pico F32 de 0,233407 y pico PCM16 de 7648. Cero recortes. Las entradas por pasos y por SysEx sintético dieron el mismo audio y traza. La [sesión](report.json) contiene las huellas SHA-256 de la petición, ejecutable, F32LE, WAV y traza.
- **Respuesta de 20 controles.** Se añadió al patrón un ataque sin acento y notas agudas. Se varió un único parámetro por vez con los demás en sus valores predeterminados. [QA](qa.json) registra los 43 renders por orden de posición, 0 y 1 para los controles normalizados y binarios, 0, 1 y 2 para `accentSweep`, `sweepSpeed` y `muffler`. Cada posición de un mismo control produjo una huella distinta. La diferencia RMS entre señales extremas varió de 0,000805 en `sweepSpeed` a 0,197677 en `overdrive`. La regresión exige más de 0,00001 y una desviación relativa máxima del 1 % respecto a esta ejecución. Con `devilFish=0`, variar conjuntamente sus doce extensiones dejó intacto el audio.
- **Tono.** Con filtro abierto y una nota sostenida se midieron cruces ascendentes por cero tras omitir 250 ms. MIDI 36 dio 65,406 Hz y MIDI 48 dio 130,816 Hz. Al aislar el suboscilador de MIDI 48 se midieron 65,406 Hz. Tolerancia de regresión de 0,1 Hz para estas señales.
- **Pruebas del propio motor.** [tbtest df](df.log) midió 104 y 611 ms para acercarse al 1 % de una octava en los extremos de slide. Los tres picos de su ensayo de estrés fueron finitos. Ese ensayo usa una nota y volumen predeterminado. El cuadro siguiente usa otro patrón y volumen máximo.

### Saturación y estabilidad

Prueba de un segundo por combinación. Volumen, overdrive, FM, resonancia, acento y suboscilador a 1, con `accentSweep=1`. Cada celda indica **pico F32 / muestras con módulo mayor que 1**. Las tres frecuencias produjeron audio finito de longitud exacta.

| Hz | Muffler 0 | Muffler 1 | Muffler 2 |
|---:|---:|---:|---:|
| 44 100 | 2,4132 / 11 299 | 1,4877 / 8155 | 0,9339 / 0 |
| 48 000 | 2,4136 / 12 296 | 1,4876 / 8875 | 0,9338 / 0 |
| 96 000 | 2,4159 / 24 614 | 1,4876 / 17 772 | 0,9338 / 0 |

A 48 kHz con muffler 0, 60 repeticiones a 60 BPM alcanzaron el límite de 120 s. Se observaron 5 760 000 muestras finitas, pico 2,4655 y 1 150 053 muestras fuera de escala. El puente conserva la señal F32. La conversión a WAV limita a ±32767 y contabiliza el recorte. La regresión verifica cada muestra PCM16 del caso de un segundo. **Reducir el volumen antes de exportar** si el pico excede 1.

Estas medidas verifican la respuesta del software en los casos indicados. No cubren todas las combinaciones, equivalencia de circuito con el TD-3-MO, calibración eléctrica ni comportamiento en tiempo real. Sin hardware, firmware, ROM ni transporte físico.
