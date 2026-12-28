# FM1 DOCK F03.05 · FX DSP R1

**NO-GO** por comportamiento indefinido reproducido en CRUSH. Ocho efectos superan ambos bancos. Auditoría virtual de [DOCK v1.2.0](https://github.com/joakimeriksson/fm1-dock/tree/859f94a8efa8e7261e910ccb53dc173446d187ea) sobre Linux x86-64 con FM1-EMU STOCK 0.6.0. Base de auditoría 379cbe39e2c32d1d1d3be8b8ed0acdc242504062. Se reutilizan las fijaciones de [52224710443](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/52224710443). Ejecución DSP y emulación en el entorno Linux de trabajo. Actions verifica evidencias, recalcula las diferencias de audio y publica. La integridad del expediente y la aceptación del DSP son decisiones independientes.

## Resultados

Errores RMS normalizados respecto a seco con el efecto activado, tras reiniciar y tras apagar. La última columna es el peor porcentaje de bloque comunicado por DOCK en las dos sesiones. Los tres primeros casos corresponden a TRIO chorus, flanger y delay.

| Caso | Nativo | EMU | ON | Reinicio | OFF | Peor % |
|---|---|---|---:|---:|---:|---:|
| fxtrio0 | PASS | PASS | 0.53647 | 0.51127 | 0.00000 | 3.7 |
| fxtrio1 | PASS | PASS | 0.37283 | 0.42719 | 0.00000 | 3.7 |
| fxtrio2 | PASS | PASS | 0.50274 | 0.50274 | 0.00000 | 3.7 |
| fxchorus | PASS | PASS | 0.54547 | 0.54615 | 0.00000 | 2.7 |
| fxflanger | PASS | PASS | 0.45039 | 0.44139 | 0.00000 | 2.7 |
| fxdelay | PASS | PASS | 0.30216 | 0.30216 | 0.00000 | 1.7 |
| fxphaser | PASS | PASS | 0.28045 | 0.06926 | 0.00000 | 4.0 |
| fxtremolo | PASS | PASS | 0.30886 | 0.32619 | 0.00000 | 1.1 |
| fxdrive | PASS | PASS | 1.08802 | 1.08802 | 0.00000 | 2.1 |
| fxcrush | FAIL | PASS | 0.09389 | 0.09389 | 0.00000 | 1.3 |
| freeverb | PASS | PASS | 0.40556 | 0.40556 | 0.00000 | 9.2 |

## Procedimiento y alcance

- Banco C11 con GCC 14.2, ASan y UBSan, tests/fx_host.c sin modificar, 256 cuadros, 44,1 kHz, entrada int16, salida int32. Se reutilizan las aserciones de tests/fx_dsp_test.py. Los 196 casos registrados incluyen 11 variantes, tonos diferentes por canal, impulso, silencio, barridos discretos de controles juntos y por separado, bypass exacto MIX 0 o DEPTH 0 en TREMOLO y ruido de rango completo durante 3 s seguido por 7 s sin entrada. Las comprobaciones originales son adicionales.
- En evidence/native se incluyen WAV de escucha a 16 bits, métricas calculadas antes de recortar, SHA256 de las salidas int32, componente continua, L−R, fracción por encima de 32767, cola y ganancia por bin a 110, 440, 2310 y 8820 Hz. Estas cuatro mediciones son puntuales y dependen de la modulación. Silencio inicial exacto, DC de fábrica menor de 200 unidades, pico hasta 2^20 según host y RMS final menor que el máximo de 10 unidades o 25 % del inicial. Máximo de realimentación normal de FREEVERB con ROOM 100 y DAMP 0. ROOM 101 desde silencio comprueba la entrada cerrada, queda sin probar congelar una cola en curso.
- En evidence/emu se incluyen 23 sesiones con WAV USB estéreo, capturas PNG del panel, consola, log DOCK y secuencia temporal de teclas. Instalación virtual de los .dock oficiales con tryit en flash aislada sobre la imagen vacía, SINE interno y ADC silenciado. Secuencia OPTIONS adaptada de tests/emu_test.py. Misma tecla 21 entre 1900 y 2250 ms y repetición seca entre 3900 y 4250 ms. Se ajusta un parámetro por módulo y también MODE en TRIO. Se exige coincidencia HFX1 con el objetivo, el registro activo recuperado en RAM después del reinicio con la misma flash y el registro OFF con valores conservados. La primera nota tras reinicio precede al apagado. Cero overruns, strikes y underruns USB observados.
- Ventana de 800 ms desde el primer cruce de 100 unidades, ajuste de ±48 cuadros, diferencia RMS relativa superior al 1 % en ON y reinicio, inferior al 3 % en OFF. No se exige igualdad de fase del LFO tras reinicio. Sin pruebas de larga duración, hardware ni equivalencia perceptual. No se cambia DOCK, SEQTIK ni el firmware. F03.06 queda fuera.
- [Fichas y restricciones](FICHAS.md) y [resultados individuales resumidos](summary.json). Cada result.json aporta cabecera y huella del módulo, controles y métricas. Las huellas de herramientas y firmware están en evidence/inputs.log.

## Incidencias

1. **CRUSH FAIL**. Con BITS 8, RATE 4, MIX 100 y el tono de fábrica del banco, GCC UBSan detiene modules/fxcrush/crush.c 32 columna 52 al desplazar −1 a la izquierda. Repetición idéntica en evidence/native.log con REPLAY 1. La ejecución diagnóstica con recuperación de shift confirma también la línea 33, canal derecho, en evidence/resume.log. Es comportamiento indefinido de C11, distinto del aliasing deliberado o del recorte de amplitud. La interrupción del proceso provoca después None y TypeError en las aserciones originales. Los controles funcionales concluyen al continuar el diagnóstico. Sin corrección al original. Exigir operación definida en ambos canales y repetir CRUSH con UBSan estricto antes de aceptar.
2. En modo GNU los nombres internos y0 e y1 de TRIO colisionan con math.h. Reproducido en evidence/gcc-gnu.log. Se seleccionó C11 estricto en el anfitrión. Sin hallazgos ASan en las rutas ejecutadas. Detección de fugas deshabilitada por los buffers que conserva el host hasta salir.
3. PHASER con retorno 100 alcanzó 42689 en el ensayo original, con 0,004 % de valores sobre 32767. Dentro del margen int32 previo a MASTER. FLANGER deja 9 unidades RMS al final del estrés, aunque arranca en silencio exacto. DELAY y TRIO delay conservan cola a los 7 s con retorno 85 %. No se certifica extinción completa.

## Reproducción

Verificar el ZIP con sha256sum -c sobre su .sha256. Tras extraerlo, ejecutar `sha256sum -c SHA256SUMS` y `python3 audit.py` para releer capturas. Para repetir solo F03.05 copiar los scripts de nivel superior a un directorio limpio y ejecutar `bash reproduce.sh` en Linux x86-64 con gh autenticado, Git, GCC con sanitizadores, Python 3, NumPy, Pillow y dependencias de fm1-live (ALSA, udev, GL, xkbcommon). El script devuelve error al final si hay FAIL. La versión consolidada recupera el diagnóstico de shift en CRUSH sin ocultarlo. El banco estricto usado antes de la recuperación queda en evidence/strict.py, con su JSON original en evidence/strict-crush.json. La reanudación únicamente ejecutó el bloque pendiente del banco original y la matriz de CRUSH. No se incluyen binarios de terceros ni volcados de memoria.
