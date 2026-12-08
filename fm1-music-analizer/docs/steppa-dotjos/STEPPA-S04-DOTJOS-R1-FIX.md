# STEPPA-S04-DOTJOS-R1 — correcciones acotadas después de auditoría

**Estado:** candidata local verificada, pendiente de auditoría/aceptación central. Base [CodexJav R1](https://github.com/josxtm/FM1-USB-MULTIBOOT-/commit/b72227daf2e60f85c6dc7009d2aeaa08fcc41c5a). [Auditoría independiente publicada antes de corregir](https://github.com/josxtm/FM1-USB-MULTIBOOT-/commit/31d49edf4a7a3f616572982efbca47f6a48e52db). Encargo limitado a S04-T1. No se toca híbrido, modelo, plataforma, workflows, rama de CodexJav, permisos, corpus ni reserva. Sin T2/T3 ni S05.

| Defecto | Cambio | Control |
|---|---|---|
| AUD-01: no se contaban FN en completas ante cero predicciones tonales | `evaluation.py`: en un caso elegible, salida tonal vacía conserva cobertura exhaustiva y cuenta los FN. Si hay predicciones sin Note Off explícito se conserva la abstención de la vista completa; no se usa el final de reproducción como verdad. | ZIP stock de inferencia simulada vacía: TP=0, FP=0, FN=3 en las tres vistas, P=null, R=F1=0. ZIP con tres ataques y sin Note Off: vistas de ataques TP=3, completas no evaluables. Se conserva el control histórico con tres aciertos completos y el rechazo de ZIP modificado. |
| AUD-02: no se detectaba deriva entre latencias atestadas | `admission.py`: además de comparar cada pasada con su sync y anclas, compara entre pasadas del **mismo bus**; bloquea si `abs(delta_frames)*1000 > 2*sample_rate`. No altera latencias, WAV ni tolerancias existentes. | 44,1 kHz: 88 frames aceptados, 89 y 160 bloqueados. 48 kHz: 96 frames (2 ms) aceptados, 97 bloqueados. |
| AUD-03: PDC variable en el mismo bus no bloqueaba | `admission.py`: exige el mismo PDC entre las dos pasadas de cada bus, no entre buses. Sin convertir la diferencia declarada en deriva física. | MIX estable con PDC 32 distinto de otros buses: aceptado. MIX 0→1024 con latencia fija: `BLOCKED_ALIGNMENT`. |

## Pruebas y alcance

- **Red contra código R1 original:** 5 métodos nuevos; 5 fallos/subfallos esperados por los tres hallazgos, sin errores de ejecución. Los positivos límite y el caso de Note Off desconocido ya conservaban su comportamiento.
- **Green candidata S04: 48/48 PASS.** 43 heredados y 5 métodos nuevos. El ZIP se exporta/valida realmente por el backend stock, pero **los eventos de inferencia y la evidencia del host están simulados**.
- **Regresión híbrida: 147 PASS y 4 SKIP** de 151 (tres Windows Job Objects y una ONNX con modelo optativo no provisto). Para las pruebas de paquete se usó un índice Git local del código y cinco fixtures públicos fijados, no un artefacto externo ni la reserva. Python 3.12.16 Linux x86-64; requisitos de S04, bloqueo QA del híbrido, pretty_midi 0.2.11.post0, SoundFile 0.14.0 y SoXR 1.2.0. No se certifica inferencia real, host, plugins, Windows, licencias, MIDI Maker, STEMS ni JAM.

```sh
FM1_REQUIRE_QA_DEPS=1 python -B -m unittest discover -s fm1-music-analizer/steppa_s04/tests -v
FM1_REQUIRE_QA_DEPS=1 python -B -m unittest discover -s fm1-music-analizer/hybrid/tests -v
```

Solo se propone cambiar `steppa_s04/admission.py`, `steppa_s04/evaluation.py`, `steppa_s04/tests/test_contract.py` y añadir informe/evidencia de QA. Rollback conservador: retirar la candidata y volver a R1 **sin promoverlo como puerta de admisión/evaluación**, preservando el recibo de auditoría. `confidence:null` y `BLOCKED_FOR_SELECTION`. No fusionar, ni iniciar S05, ni abrir reserva.

## Huellas SHA-256

```text
c458d90f207d5da35c95f67b1d6cdf9ddcddc4e091ee14cdd56735ad8d2d7a94  admission.py
3744af45ea78340cd0f13ac1c65a19b85244c0a303e08dfb028f41ae38607d7d  evaluation.py
04635d4a01a5563a6fd170a9ea5e291f5495f8b64bc164e67d5fce3521c19ae5  test_contract.py
cd1a6f88075a066b1ddc79481e35bf15d1fc133c2e97c2582d66a615ef00839a  s04-fix-red.log
34ecdd0742bdb47ef23c010f517e32c0ecedb0a377cd941537821e97239d8492  s04-fix-green.log
69d0d0b7f066ab92bec320033dce186a35eae0ad3890fba31a3547a464cef806  s04-fix-hybrid.log
```
