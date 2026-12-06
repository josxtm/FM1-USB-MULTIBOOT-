# FM1 MUSIC ANALIZER · 17D · Reloj PCM

[Protocolo previo](PROTOCOL-17D.md) · [Informe de cierre](RESULT-310-DOTJAV.md) · [Agregado](METRICS-310-DOTJAV.json).

Código de diagnóstico, sin cambios de transcriptor ni de selección. Una entrada por composición, más un control Tectonic separado (no es el PCM histórico). No se distribuye ningún archivo del banco.

## Reproducción privada

1. Recuperar los WAV por procedencia y huella: Neon desde la [receta de render exacta 83](../NEON-SKYLINE-RENDER-REPRODUCTION.md); First Light por [LoopCraft 292](../LOOPCRAFT-FIRST-LIGHT-292-293.md); Acid por la [admisión 309](../phase17c-dotjav/README.md); Tectonic exacto por [223](../TECTONIC-HISTORICAL-RECLIP-223.md) solo si se dispone de la entrada resuelta histórica. En ausencia de esta, generar el control nativo según [receta LMMS](../LMMS-RENDER-REPRODUCTION.md), recortando [604800,1209600) como F32, sin normalizar ni saturar. Registrar su PCM efectivo; no imponer el SHA histórico ni usarlo para patrones.
2. En un directorio fuera de Git, crear JSON con `python clock17d.py WAV > clocks/BANCO.json` para `neon`, `first-light`, `acid`, `tectonic`. Guardar `sha256sum clocks/*.json > clocks/seals.sha256` antes de abrir cualquier referencia. El reloj solo requiere PCM; no recibe capturas, tempo de proyecto o anotaciones.
3. Preparar las referencias y capturas privadas para proyectar, sin alterar eventos. Nombrar en `CASOS/`: `acid-reference.json`, `acid-bp.json`, `acid-det.json` de 309; `first-midi.mid` de 292; `first-306.json` con [el agregado 306](../FIRST-LIGHT-DETTATO-PATTERN-EVIDENCE-306.json); capturas GROUPED de mezcla y solos `first-mix.json`, `first-grave.json` y `first-melodico.json`. El evaluador requiere paridad del SHA de las capturas First Light para contar patrones como reproducción. Las temporizaciones de Acid se ligan al WAV exacto y el MIDI/JSON a su SHA.
4. `python evaluate17d.py clocks DIRECTORIO_DOCS CASOS > agregado.json`, usando la carpeta documental que contiene los extractores 304–306. El comparador no corrige relojes ni notas. Publicar solo agregados y SHA. Ejecutar `python -m unittest -v test_clock17d` para los controles. NumPy 2.2.6, SciPy 1.17.0, Python 3.12.16; Linux CPU.

No generar a partir de este informe MIDI, SysEx, presets ni patrones nuevos. `confidence:null` y `BLOCKED_FOR_SELECTION`.
