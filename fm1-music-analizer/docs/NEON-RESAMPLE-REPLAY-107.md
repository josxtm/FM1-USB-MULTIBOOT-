# NEON-RESAMPLE-REPLAY-107: la discrepancia 144/146 viene del remuestreo

04/12/2026, Fase 12 científica. **PASS en reproducción y diagnóstico causal. FAIL en comprobación independiente de límites de eventos. BLOCKED selección automática.** No se escribe en la rama de Codex ni se modifica el maestro.

## Revisión y criterios

Auditoría de solo lectura sobre [Codex fb92abc](https://github.com/josxtm/FM1-USB-MULTIBOOT-/commit/fb92abcb7033cc4048e02af872a7556beb0da9e6). [CI 47405982197](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47405982197) verde; 64 pruebas ligeras también pasaron localmente. No se repitió el render de Neon. Se reutilizaron PCM fijado y proyecto Vibez `1d2c708ffedfbe03256e1cc9003c57be417cdfcd`. Los 123 comandos (84 bajo, 24 acordes, 15 lead) coinciden exactamente, incluido orden, con el banco congelado independiente. Hay 216 disparos de percusión en el proyecto; el bus de batería a 48 kHz es silencio digital exacto al no tener un kit. Métrica tonal: asignación uno a uno, altura exacta, 50 ms de ataque; duración de comando con tolerancia máx. de 50 ms o 20 %, no final audible. Los conteos de todos los pares se cotejaron con mir_eval.

## Una variable: remuestreador

Sobre el mismo WAV de 1.486.451 tramas a 48 kHz, se cambia **solo** el remuestreador 48.000→22.050 antes del mismo modelo ONNX (SHA `2c3c1d144bfa61ad236e92e169c13535c880469a12a047d4e73451f2c059a0ec`). Promedio mono, dos rutas f32 de 682.839 muestras, mismos cortes/solapamiento y decodificador Basic Pitch 0.4.0 con mínimo de 11 frames. En cada ruta se comprueban lotes de 1 y 8: ambos dan el mismo inventario de notas. La diferencia RMS es 0.00046782 a escala de entrada (no son muestras idénticas).

| Preprocesado | Eventos | TP/FP/FN ataque | TP/FP/FN completa | Verificación exacta |
|---|---:|---|---|---|
| Librosa 0.10.2.post1, `soxr_hq` (ruta de Codex) | 144 | 88/56/35 | 30/114/93 | pipeline WAV real, runner global y lotes 1/8 coinciden |
| SciPy 1.16.3, `resample_poly(147,320)` (ruta científica anterior) | 146 | 88/58/35 | 30/116/93 | las 146 ternas reproducen exactamente el artefacto histórico |

Comparten 135 ternas exactas de altura, inicio y fin; hay 9 exclusivas de SoXR y 11 de polifase. No equivale simplemente a quitar dos eventos: también cambian tiempos o candidatos. Se conservan **las mismas 88 identidades de ataque y 30 de nota completa**, sin ganancia ni pérdida de TP. En este banco SoXR deja dos FP netos menos, sin demostrar ventaja general. El manifiesto registra los dos PCM mono: fijar mezclado, remuestreador, revisión, representación y SHA de entrada al modelo, además del WAV y los pesos. No cambiar el preprocesado productivo por haber igualado el resultado de otro entorno en una sola demo.

## Dettato y modo híbrido

Repetición local del pipeline completo de Codex con el manifiesto stock SHA `0aaffa4a736ec77bd4085903f7fa08aad3db5b5109b84266623bcee888fd9e52`; CPU Torch 2.7.1+cpu, distinta versión de Torch que Codex. Un observador de laboratorio lee RAW y REPAIR y retorna originales sin alterar; ratio de corrección tonal 1,0 verificado en la entrada. No es el observador de implementación de Codex.

- RAW: 119/2/4 ataque; 113/8/10 completa. REPAIR: 115/0/8 ataque; 104/11/19 completa. GROUPED tonal: 115/0/8 ataque; 104/11/19 completa. Entre RAW→REPAIR: completa +2/−11 identidades, y entre REPAIR→GROUPED +0/−0. Son etapas del mismo motor, no tres votos independientes.
- La salida completa además etiquetó **8 eventos como percusión**, sin pista acústica de percusión. Estos quedan fuera del F1 tonal; como emisiones sin referencia en el total, Dettato pasa a 115/8/8 ataque; 104/19/19 completa. No interpretar precisión tonal como precisión del archivo completo, ni utilizar la etiqueta GM como verificación instrumental.
- El combinador re-ejecutado preservó byte a byte JSON, CSV, MIDI y procedencia del baseline BP. Cero propuestas aceptadas, 179 abstenciones; no hay una mejora automática ni reemplazo del motor interno.

## Alcance del verificador y contrato transferible

El evaluador rechaza alteraciones de proyecto, PCM o RIFF vinculado y un marcador antiguo. Un RIFF recodificado con el mismo PCM solo se acepta si el reporte se vincula al nuevo contenedor; métricas idénticas, sin confundir los hashes. El marcador de protección y CRC del ZIP **no revalidan los eventos**: en los controles de QA creados localmente, un evento fuera del WAV entró en la métrica como FP; el mismo evento etiquetado percusión se excluyó sin detectarse, y un recuento declarado 0 con 144 eventos se aceptó. No se ha observado esto en el ZIP válido generado por el pipeline. En evaluador independiente, comprobar el intervalo físico de **todos** los eventos antes de filtrar por rol y verificar el recuento de filas contra el manifiesto del baseline cuando esté disponible; declarar requeridos los datos de recuento y duración para una certificación sin inferirlos del marcador. Validé el control de referencia en laboratorio: conserva los 144 eventos del baseline e híbrido y rechaza los tres expedientes incoherentes, incluidos los dos eventos fuera de soporte incluso después de ajustar el recuento declarado. Para un híbrido sin campo de recuento de nivel superior, exigir correspondencia exacta con las filas y el informe de su baseline. Reportar aparte los descartes y eventos no puntuados. No dar al marcador valor de autenticidad.

## Reproducción

[Manifiesto y hashes](NEON-RESAMPLE-REPLAY-107.json), SHA `80b40ce6c412cc0b077b03955bddeec9eb33bd85d63dab1986cea221c0aff49f`. Mantener el proyecto y WAV fijados, no redistribuirlos. Python 3.12 local, Basic Pitch 0.4.0, ORT1.32.0, NumPy1.26.4, soundfile0.14.0, SciPy1.16.3 y Librosa0.10.2.post1 para la ablación; rama Dettato con dependencias ya fijadas y pesos locales. Comprobar `librosa.load(..., sr=22050, mono=True)` contra `resample_poly(pcm.mean(axis=1),147,320).astype(float32)`, cada ruta repite 1/8 contra API real. Confirmar hashes de PCM y correspondencia temporal. El estudio es una demo sintética humana y no certifica el 95 % en grabaciones comerciales, finales audibles, ni identificación instrumental. Mantener `confidence:null` y `BLOCKED_FOR_SELECTION`.
