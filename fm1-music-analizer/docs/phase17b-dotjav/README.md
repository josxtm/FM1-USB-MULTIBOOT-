# FM1 MUSIC ANALIZER · 17B · Open-Unmix UMX-HQ

Este directorio contiene el protocolo fijado, el adaptador y evaluador de laboratorio, sus pruebas y el informe agregado del intento. No contiene WAV, MIDI, capturas de notas, pesos ni archivos del motor de producto.

## Reproducción local

1. En un directorio **privado fuera del repositorio**, preparar LoopCraft en `fee5a3c42c7bf7a46cdf9516befbe07ae5b1ac20`, Rust 1.95.0 y `cargo build --locked -p loopcraft-cli`. Verificar los hashes del archivo fuente y `Cargo.lock` publicados en el [banco 292–293](../LOOPCRAFT-FIRST-LIGHT-292-293.md).
2. Preparar Python 3.12.16, Open-Unmix 1.3.0, PyTorch/torchaudio 2.7.1 CPU, NumPy 2.2.6, SciPy 1.17.0, mido 1.3.3 y Dettato 2.0.1 desde `097b0bd3061ff367e36d4f9a1b9970aa0a62ae1a`. Usar también las versiones de las bibliotecas de audio y de carga indicadas en `transcription_dependencies` del JSON de métricas; ese entorno reprodujo las emisiones stock byte a byte. Colocar localmente los cuatro UMX-HQ oficiales y los ocho archivos de configuración/pesos Dettato según [evidencia 306](../FIRST-LIGHT-DETTATO-PATTERN-EVIDENCE-306.json), verificando sus hashes. Para las capturas fijar `DETTATO_WEIGHTS` al directorio padre que contiene las cuatro carpetas de modelo. No descargar nada en inferencia. El adaptador solo carga tensores y verifica los tres buffers heredados de transformada antes de cargar estrictamente los parámetros restantes.
3. Renderizar **solo la mezcla** con `loopcraft-cli render --demo first-light --mode song --rate 44100 --bits 16 --tail cut -o /ruta/privada/mix.wav`. Usar el SHA exigido por el script. Pasar `separate MIX WEIGHTS CALC` a `phase17b.py`; guarda los WAV privados y su manifiesto.
4. Ejecutar `transcribe WAV SHA JSON` para mezcla, bajo y `other`; guardar en `CALC/mix.json`, `CALC/bass.json` y `CALC/other.json`. Para la mezcla usar el SHA congelado de 306; para los estimados, su SHA en `separation.json`. Ejecutar `seal CALC`.
5. **Solo después del sello**, exportar el MIDI privado desde la misma revisión de LoopCraft con `loopcraft-cli run --demo first-light -c 'file.exportMidi {"path":"/ruta/privada/song.mid","what":"song","expand":false}'`. Ejecutar `evaluate CALC MIDI`. Verifica el sello, hash MIDI y paridad exacta de las emisiones stock; devuelve exclusivamente métricas y huellas agregadas. Una falta de paridad detiene la evaluación, no se ajustan umbrales.
6. Pruebas del evaluador: `python -m unittest -v test_phase17b` desde este directorio.

Esta receta es de laboratorio, no una adaptación del backend. Mantener `confidence:null` y `BLOCKED_FOR_SELECTION`. No promover resultados de Linux CPU a certificación de MSI Windows/CUDA.
