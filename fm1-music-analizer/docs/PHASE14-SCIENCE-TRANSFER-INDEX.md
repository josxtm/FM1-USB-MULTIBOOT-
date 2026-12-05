# Índice de transferencia científica: Fase 14, cortes 112–200 y siguientes

Auditoría 021 · 5 de diciembre de 2026. Evidencia y prioridades científicas; **no** lista de cambios para activar. `confidence:null` / `BLOCKED_FOR_SELECTION`. Base auditada Dot `a8e25a3`, Codex `63d46b9` (PR #119 en borrador). Los vectores, métodos y hashes detallados están en los informes y [contratos](SCIENTIFIC-TRANSFER-CONTRACTS.md). No redistribuir artefactos privados.

## Qué puede sincronizar Codex primero

- **A · Transferible como infraestructura o QA:** no equivale a aprobación musical. Mantener cuarentenas y coincidencia de identidades stock, separar roles y emisiones, trazar vínculos con ventana/token/slot, distinguir falta de pico/duración/consumo, fijar tasa, representación y forma de lote ONNX y distinguir salida vacía válida de fallo. Contrastar las importaciones MIDI sin esconder filas ni alterar el baseline. No se asigna a Codex un corrector nuevo por este índice.
- **B · Diagnóstico:** resultados reproducibles y bancos controlados para comprobar mecanismos. No usarlos como pesos, reglas de producción ni certificación.
- **C · Experimental:** congelado para estudio. No habilitar sin independencia, pérdidas por identidad y falsos positivos medidos, y coste.
- **D · Rechazado como corrector:** conservar negativos; no repetir la misma hipótesis con umbrales distintos.
- **E · Límite físico:** el mismo PCM puede resultar de distintos comandos o fuentes. Abstenerse salvo prueba independiente sobre esa fuente.

## Cobertura por corte

| Cortes | Clase | Decisión práctica | Evidencia |
|---|---|---|---|
| 112–113 | D/E | No restaurar por portadora sola ni vetar por copia filtrada. | [RESTORE-RAW-END-COHERENT-112](RESTORE-RAW-END-COHERENT-112.md) |
| 114 | A | Cuarentena, preservación JSON/CSV y MIDI representable; cambios de Codex ya auditados. | [CODEX-QUARANTINE-MIDI-114](CODEX-QUARANTINE-MIDI-114.md) |
| 115–116 | D | Firma doble de edición y núcleo corto no generalizan. | [ATOMIC-DUAL-SIGNATURE-115](ATOMIC-DUAL-SIGNATURE-115.md) |
| 117 | B | Censo ciego. Los proyectos no son referencias por el mero hecho de existir. | [BASELINE-OPPORTUNITY-CENSUS-117](BASELINE-OPPORTUNITY-CENSUS-117.md) |
| 118 | D/E | Paneo y espacialidad no identifican un final; contraejemplos de unísono. | [RESTORE-RAW-END-SPATIAL-118](RESTORE-RAW-END-SPATIAL-118.md) |
| 119 | B | Bloquea reserva si no se reproduce PCM. | [XCALIBUR-LB302-RENDER-119](XCALIBUR-LB302-RENDER-119.md) |
| 120–121 | B/E | Medir por separado comando y final operativo; no aplicar desplazamientos. | [XCALIBUR-LB302-ISOLATED-120](XCALIBUR-LB302-ISOLATED-120.md) · [LB302-CAUSAL-GATE-121](LB302-CAUSAL-GATE-121.md) |
| 122–124 | B/C | Control OPL2; testigo aislado de final solo con procedencia. | [MONODREAM-OPL2-PAIRED-122](MONODREAM-OPL2-PAIRED-122.md) · [OPL2-PERIOD-ATTRIBUTION-123](OPL2-PERIOD-ATTRIBUTION-123.md) · [STEM-INTERVENTION-END-124](STEM-INTERVENTION-END-124.md) |
| 125–127 | B/C/E | Reserva Frost / edición OPL2; silencio y observabilidad de frontera. | [FROST-TRIPLEOSC-BANK-125](FROST-TRIPLEOSC-BANK-125.md) · [OPL2-ATOMIC-COUNTERFACTUAL-126](OPL2-ATOMIC-COUNTERFACTUAL-126.md) · [DRY-ZERO-BOUND-127](DRY-ZERO-BOUND-127.md) |
| 128–129 | B/D | Pendiente de fase no basta; banco de arpegio para desarrollo. | [SHORT-PHASE-SLOPE-128](SHORT-PHASE-SLOPE-128.md) · [FUMIX-ARP-GATE-BANK-129](FUMIX-ARP-GATE-BANK-129.md) |
| 130–131 | B/E | Gate OPL2 y granularidad; no deducir comando de la salida audible. | [OPL2-ISOLATED-GATE-WITNESS-130](OPL2-ISOLATED-GATE-WITNESS-130.md) · [OPL2-BUFFER-GATE-DISPATCH-131](OPL2-BUFFER-GATE-DISPATCH-131.md) |
| 132–134 | B/D | Rechazos cortos por mezcla; no generalizar PHASE a notas más breves. | [PAOLO-SYNCARP-SHAKER-132](PAOLO-SYNCARP-SHAKER-132.md) · [PHASE-SHORT-GEOMETRY-134](PHASE-SHORT-GEOMETRY-134.md) |
| 135–137 | B/D | Separar dueño de máscara y rescate; el cambio perjudica otras identidades. | [BP-PRIMARY-MASK-137](BP-PRIMARY-MASK-137.md) |
| 138–141 | B/D | Dependencia de token; restauración de duración sin reserva no pasa. | [DETTATO-TOKEN-DURATION-LEVERAGE-138](DETTATO-TOKEN-DURATION-LEVERAGE-138.md) · [ALEJANDROP-LMMS-ALPHA-139-141](ALEJANDROP-LMMS-ALPHA-139-141.md) |
| 142–145 | B/D/E | Subgrave, bombo y fronteras; no corregir octavas ni usar energía sola. | [ALEJANDROP-SUBBASS-142-145](ALEJANDROP-SUBBASS-142-145.md) |
| 146 | D | El veto de eco entre eventos descarta reataques correctos. | [CROSS-EVENT-DELAY-WITNESS-146](CROSS-EVENT-DELAY-WITNESS-146.md) |
| 147 | B | Reproducción parcial de proyecto: no admitir variantes no deterministas. | [NIFTYSARDINE-RENDER-ADMISSION-147](NIFTYSARDINE-RENDER-ADMISSION-147.md) |
| 148–150 | B/D | Contraste compresor y fase; no usar como restaurador. | [NIFTY-COMPRESS-CYCLE-148-150](NIFTY-COMPRESS-CYCLE-148-150.md) |
| 151–153 | A/B | Censo de efectos, atribución de ocho emisiones de percusión y dependencia de token y vecino. QA, no selector. | [NIFTY-COMPRESS-LOCALITY-151](NIFTY-COMPRESS-LOCALITY-151.md) · [NIFTY-REPAIR-COHORT-153](NIFTY-REPAIR-COHORT-153.md) · [NEON-DRUM-ATTRIBUTION-152](NEON-DRUM-ATTRIBUTION-152.md) |
| 154–156 | B/C | Intervenciones causales previas a RAW; no son entradas de inferencia real. | [NIFTY-PRE-RAW-ONSET-154-156](NIFTY-PRE-RAW-ONSET-154-156.md) |
| 157 | B | Admisión parcial del render de Farhad. | [FARHAD-PROGRESSIVE-RENDER-ADMISSION-157](FARHAD-PROGRESSIVE-RENDER-ADMISSION-157.md) |
| 158–160 | B/E | Una voz con portadoras múltiples; separar altura nominal y cuerpos acústicos. | [FARHAD-PROGRESSIVE-158-160](FARHAD-PROGRESSIVE-158-160.md) |
| 161 | B | Cuatro controles de reataque; no separar por rejilla. | [FARHAD-RETRIGGER-MERGE-161](FARHAD-RETRIGGER-MERGE-161.md) |
| 162 | D/E | Soporte finito confundido por eco idéntico y modulación. | [BP-SHORT-BOUNDED-SUPPORT-162](BP-SHORT-BOUNDED-SUPPORT-162.md) |
| 163–165 | B/D | Cambiar fase de capas no rescata de forma estable. | [FARHAD-BP-PHASE-163-165](FARHAD-BP-PHASE-163-165.md) |
| 166–168 | B | Diferencia entre gate/end FM y soporte efectivo del WAV. | [FUMIX325-OMISSION-166-168](FUMIX325-OMISSION-166-168.md) |
| 169–172 | A/B | Identidad PCM, metadata WAV y admisión de referencia; mezcla no aditiva. | [JERSEY-PATTERN-BUS-169-172](JERSEY-PATTERN-BUS-169-172.md) |
| 173–175 | C/D/E | +3/−0, +0 FP en XPS; eco/homofonía fallan. No activar. | [DETTATO-TWO-SIDED-CARRIER-173-175](DETTATO-TWO-SIDED-CARRIER-173-175.md) |
| 176–178 | A/B | Separar soporte neuronal insuficiente, duración y consumo. Trasplantes sólo causales. | [BASSHOUSE-SHORT-CAUSAL-176-178](BASSHOUSE-SHORT-CAUSAL-176-178.md) |
| 179–181 | A/B/D | Proteger geometría y procedencia atómica. No copiar el oráculo ni el selector de portadora. | [JERSEY-RAW-END-179-181](JERSEY-RAW-END-179-181.md) |
| 182–185 | A/B/E | No inferir ataques por periodicidad ni por compartir dueño. Alinear referencia antes de admitirla. | [DETTATO-TOKEN-SIBLING-182-185](DETTATO-TOKEN-SIBLING-182-185.md) |
| 186–188 | B/D | Atenuaciones sin rescate. Contrafactual modifica otras emisiones, no es corrección. | [BP-CONTEXT-PCM-186-188](BP-CONTEXT-PCM-186-188.md) |
| 189–192 | A/B | Edición nativa de instancia SunVox con PCM idéntico; primera pareja no admite etiqueta tonal. | [IMMELMANN-SUNVOX-189-192](IMMELMANN-SUNVOX-189-192.md) |
| 193–196 | A/B | Corta causal corroborada, falla antes del filtro; silencio válido pese a NaN internos. | [IMMELMANN-SHORT-193-196](IMMELMANN-SHORT-193-196.md) |
| 197–200 | A/B | Comparar todo por procedencia; en mezcla ambos fallan. Forma de lote ONNX parte del vector. | [IMMELMANN-CROSSENGINE-197-200](IMMELMANN-CROSSENGINE-197-200.md) |
| 201–202 | A/C/D/E | 201: pistas genuinas ayudan, no resuelven lo no observable, sin reserva. 202: 11 vectores de revisión atómica, no activación. | [TWO-SIDED-TRACK-WITNESS-201–202](TWO-SIDED-TRACK-WITNESS-201-202.md) |
| 203 | A/B | Revisar solapes entre propuestas y métricas por identidad; no reemplaza prev/revisión ni aplica cambios. | [Cortes 203–205](RAW-END-DIFFERENTIAL-RELEASE-203-205.md) |
| 204 | D/E | La firma diferencial de parciales no prueba el comando si una modulación produce el mismo PCM. | [Cortes 203–205](RAW-END-DIFFERENTIAL-RELEASE-203-205.md) |
| 205 | B | El scope int16 no acredita reloj ni paridad con callback en Immelmann. No admitirlo como tap. | [Cortes 203–205](RAW-END-DIFFERENTIAL-RELEASE-203-205.md) |
| 206 | A/B | Caso de silencio: los hilos cambian la derivada; no finitos solo tras inferir ataque. | [Contrato](BP-ONNX-SILENCE-THREADS-206.md) |
| 207 | A/B | Once vectores, 10 coinciden; geometría no demuestra testigo independiente. | [Auditoría](PHASE14-MULTIEVIDENCE-206-209.md) |
| 208 | A | Cinco manifiestos externos sanitizados, condiciones de identidad PCM explícitas. | [Índice de realizaciones](realizations/INDEX-EXTERNAL-REALIZATIONS-208.json) |
| 209 | D | La sustracción por recurrencia degrada Jersey y elimina bajo genuino sincronizado. | [Pruebas](PHASE14-MULTIEVIDENCE-206-209.md) |
| 210 | D/E | Ajuste chirp/portadora: mejorar un coeficiente no identifica origen; falsos por resonancia y aliases PCM. | [Cortes 210–211](CHIRP-AND-CODEX-QA-210-211.md) |
| 211 | A/B | 11 subvectores y paquete técnico reproducible; testigo futuro ligado a la operación. | [Cortes 210–211](CHIRP-AND-CODEX-QA-210-211.md) |
| 212 | D/E | Movimiento común de parciales no prueba fuente común. Aclarados los dos SHA del controlador 206 sin cambio semántico. | [Corte 212](CROSS-PARTIAL-DOPPLER-212.md) · [206](BP-ONNX-SILENCE-THREADS-206.md) |

## Siguientes cortes

Actualizar aquí al publicar nueva evidencia. Orden actual: TWO-SIDED-CARRIER con testigo independiente y controles difíciles; restauración de finales y edición atómica; rescate de descartes y Basic Pitch por causa documentada. Referencias y PCM contrafactuales sólo para evaluar. No tocar rama de Codex ni maestro.

## Continuación

La [Fase 15 científica](PHASE15-SCIENCE-TRANSFER-INDEX.md) continúa desde el corte 213 conforme a Auditoría 024. Este índice conserva el cierre científico de la Fase 14 hasta 212.
