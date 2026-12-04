# BASELINE-OPPORTUNITY-CENSUS-117: congelar oportunidades sin mirar la referencia

04/12/2026, Fase 14 científica. **PASS censo ciego. BLOCKED admisión a una validación de recuperación.** No se ejecutó ni se afinó un corrector. No se leyó ningún evento MIDI ni nota de piano roll de los proyectos; solo se comprobó la estructura y la presencia de medios. Sin cambios en Codex ni el maestro. `confidence:null/BLOCKED_FOR_SELECTION`.

## Procedencia y protocolo

Dos producciones originales de **un solo productor**, John Oestmann: [airstream_crater, LMMS](https://johnoestmannmusic.com/airstream_crater/) y [DDA02, Ardour](https://johnoestmannmusic.com/dda02/); el autor declara las publicaciones CC0 / dominio público. Cadena y arreglos diferentes, no dos productores independientes. Se descargaron sus WAV publicados y sesiones y se verificaron hashes. Tomar exactamente 14 s a partir del 40 % de cada WAV, sin usar audición, referencia o rendimiento para escoger la ventana. Preservar nivel y estéreo; conversión exacta PCM24 a float32 antes del motor. El plan de corte y de oportunidad se congeló antes de inferir.

Dettato 2.0.1 stock, CPU Torch 2.7.1, observador exacto auditado en 9de9b21, con vínculos reconstruidos y cotejados internamente. Comparar solo el baseline congelado. Definición temporal 112: mismo pitch e inicio RAW/GROUPED dentro de 25 ms, RAW dentro de soporte de edad ≥125 ms y prolongación 70–450 ms; se cuentan por separado los conflictos con otra nota de la misma altura. El recuento atómico es solo geometría de dos hipótesis RAW relacionadas (incluida una baja por puntuación) y soporte del WAV. No demuestra qué hipótesis es musicalmente correcta. No extrapolar a ventanas no examinadas.

| Control estructural del baseline | airstream_crater | DDA02 |
|---|---:|---:|
| Emisiones tonales RAW / REPAIR / GROUPED | 138 / 130 / 123 | 61 / 68 / 67 |
| GROUPED tonal dentro del WAV | 121 | 67 |
| Oportunidades temporales clase 112 | 8 | 0 |
| De esas, sin solape conflictivo de la misma altura | 7 | 0 |
| Misma geometría temporal en notas de 75–125 ms (solo exploratorio) | 1 | 0 |
| Grupos con inicio y fin dentro de ±2 ms del RAW | 21 | 3 |
| Bajas por puntuación RAW / con otra nota solapada | 8 / 1 | 3 / 0 |
| Parejas que pasan la geometría 115 | 0 | 0 |

En airstream_crater hay ocho oportunidades estructurales útiles para intentar una validación de finales cuando se corrobore la referencia. **No son ocho errores**, ni un resultado de recuperación. Dos salidas agrupadas quedan fuera del fragmento; se conservan en traza, no se usan como musicales válidas. DDA02 tiene cero de esa clase en la ventana examinada: sirve para observar no intervención sobre ese ámbito, no sensibilidad de rescate. Actualmente ninguno de los dos fragmentos admite afirmar precisión, F1 o final audible.

## Estado de las referencias

- **airstream_crater:** el paquete fuente tiene un solo proyecto, preparado en LMMS 1.3.0-alpha.1.102+g89fc6c9; contiene once pistas de sampler y no incluye sus nueve audios necesarios. Comprobé los nombres y CRC de ocho audios en el [paquete público MechSounds de marzo de 2026](https://johnoestmannmusic.com/mechsounds/). Falta `TNL-GNRATR02.wav`, que apuntan dos pistas, y no está demostrada identidad de los ocho audios con sus versiones de 2024. Fuentes/medios no se renombran para forzar coincidencia y no se silencian pistas del estreno para certificarlo. Priorizar validar versión de LMMS, muestras y render alineado antes de extraer una verdad de referencia.
- **DDA02:** el ZIP de 281.940.715 bytes verifica CRC completo. Hay 15 referencias MIDI en la sesión, de las que 14 resuelven a un archivo asociado único y una está marcada vacía sin fichero; dos referencias audibles asociadas únicas. Presets y procesamiento requieren verificar enlaces de samplers, transporte y plugins: samplv1, Vitalium, Ami Sampler, Cardinal, QDelay, REEV-R y ecualizador. Hay regiones/buses compuestos. No leer un nombre de archivo MIDI como prueba de tiempos correctos ni suponer que un render alternativo reproduce el WAV publicado.

Siguiente: conservar estas ventanas congeladas y la selección por **oportunidad de baseline**, no por F1 ni por reacción del nuevo algoritmo. Elegir otro productor además de Oestmann. Preparar renders/partes aisladas con determinismo y estructura verificadas, y mantener comandos y finales acústicos separados. Verificar entradas y el mínimo de controles negativos antes de ejecutar cualquier variante. Con este corte no se añade ninguna regla, no se puntúa ni se reemplazan motores.

[Manifiesto sanitizado](./BASELINE-OPPORTUNITY-CENSUS-117.json), SHA `3ad2f24672d7cff540d669b8ec2e77ae2c4cd1200661c36f1f0d6b5914d3ee58`. Python 3.12, NumPy 2.2.6, SciPy 1.17.0, Torch 2.7.1 CPU, modelos locales Dettato v2.0.1. Solo se publica censado agregado, procedimiento y hashes; no se publican WAV, proyecto, muestras, modelos, anotaciones ni trazas.
