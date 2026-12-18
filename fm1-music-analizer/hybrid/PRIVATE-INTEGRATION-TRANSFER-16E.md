# Transferencia técnica privada — fase 16E

Fecha UTC: 2026-12-05. Estado: propuesta para revisión del responsable del maestro; **no integrada ni validada en v2.77/v2.78**. El maestro privado, su inventario, grabaciones, resultados de canciones, MIDI y pesos no están incluidos. La referencia científica de Dot permanece fijada en `9a651d8` (corte 277); ninguna investigación posterior se incorpora sin auditoría.

El paquete de código se construye de un commit explícito mediante `python package_integration_16e.py --commit SHA_COMPLETO --out ARCHIVO.zip`. El manifiesto interior lista SHA-256 y tamaño de cada archivo y su lote. Verificar además el SHA del ZIP por canal independiente: el manifiesto sin firma no autentica procedencia. No se presupone una licencia global del repositorio; revisar derechos y dependencias antes de redistribuir o integrar. Las licencias y pesos de terceros se obtienen de sus fuentes oficiales por separado.

| Orden | Lote | Entradas principales | Alcance / riesgos |
|---|---|---|---|
| A | Estabilidad | `stability.py`, `private_integrator.py` | Contratos y control de copia privada; no es un parche contextual del maestro. Requiere el código original, SHA/inventario autorizado y regresiones privadas. |
| B | Límites y cuarentenas | `pipeline.py`, `hybrid.py`, `event.schema.json` | Validación de WAV y soporte temporal; conserva crudos en cuarentena. Requiere adaptar interfaces reales. |
| C | Exportaciones | `midi_export.py`, `csv_run_status.py`, `practice_transfer.py` | Exportaciones e intercambio propuesto; las abstenciones MIDI no son silencios corregidos. No se modifica PRACTICE. |
| D | Procedencia | `realization.py`, `resample_audit.py`, `evaluate_neon.py` | Verificación de hashes, referencias y coherencia de archivos; un hash no demuestra autenticidad por sí solo. |
| E | Adaptadores | `adapters.py`, locks de dependencias, `fetch_dettato.py` | Basic Pitch ONNX parcial y Dettato; pesos y ruedas no incluidos; revisar licencias y compatibilidad en entorno aislado. |
| F | Comparación | `compare_engines.py`, `comparison_viewer.html`, `export_candidates.py` | Comparación y exportación de candidatos sin etiquetas ni decisiones; la pareja de un matching máximo no garantiza identidad real. |
| G | Experimentos desactivados | `activation_inference.py`, `bp_onset_owner.py`, `phase_coh_release.py`, `proposal_review.py`, FMP2 | Diagnósticos y propuestas, no correctores autorizados. No activar selección automática ni utilizar modelos rechazados. |

Incluye módulos de soporte, tests ligeros y contratos públicos necesarios; no incluye biblioteca Python, binarios ni modelos. Las pruebas deben ejecutarse sobre una copia aislada con dependencias fijadas y fuentes autorizadas. No se afirma que todas las pruebas existentes sean autocontenidas o que cubran el maestro. Orden recomendado: verificar original y copia; evaluar A–D uno por uno, después E–F aislados; mantener G desactivado; ejecutar regresiones privadas por caso e identidad después de cada lote. Registrar entrada, versiones, hashes, estado PASS/FAIL/SKIPPED y diferencias. Si hay fallo o faltan pruebas, detener esa integración.

Rollback independiente: conservar una instantánea verificada antes de cada lote, retirar únicamente los archivos del lote aplicado y restaurar la copia anterior; nunca sobrescribir el ZIP maestro. El responsable privado debe resolver rutas, licencias y compatibilidad después de inspeccionar el código real. `confidence:null`, `BLOCKED_FOR_SELECTION`; no se promete precisión ni identificación exacta de presets.
