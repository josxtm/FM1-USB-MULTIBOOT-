# STEPPA-S04-JAV-DOT · HANDOFF para CodexJav

**Contrato científico:** `fm1-steppa-corpus/1.0.0` · **Estado:** propuesta congelada de interfaz para revisión, no activación de S05 ni aprobación de una ruta propietaria. [Evidencia S04](STEPPA-S04-JAV-DOT.md) · [Control S00 y división de responsabilidades](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/bdaf06f525c449afe0947d686c82a6724ae737fd/fm1-practice/knowledge-base/reports/STEPPA-S00-CONTROL-2026-12-07.md).

## 1. Adaptadores y puertas

1. **Entrada primaria OWN_SMF**: SMF 0/1 PPQ + tabla independiente de autoría controlada, host externo VST3 Windows x64 fijado cuando se autorice. Parsear todos los mensajes y convertir a proyección no destructiva, sin confundir canal con pista. Rechazar tipo 2, SMPTE y rutas con tempo contradictorio para la calificación piloto, pero conservar originales/diagnóstico. Sin tempo SMF se puede representar el default SMF (500000 µs/negra) como origen `smf_default`; para puntuar exige acuerdo de host/registro de autor, nunca rellenar por nombre. Resolución de tempos simultáneos contradictorios: `BLOCKED_TIMING`; una duplicación idéntica no cambia la línea de tiempo. Marcadores y metrónomo no se convierten en notas.
2. **MAKER_WEB_1_0** resulta auxiliar y cerrado por defecto: el informe registra el perfil observado y huellas. Dado un export directo aprobado, validar una máscara lateral por evento antes de habilitarlo; jamás reescribir SMF ni borrar notas para render. Retener CC/PC/bend/RPN, automatización del host separada y notas de protocolo en `events.csv`. Canales Maker 4/5/6 no son alturas musicales por defecto. No convertir 6 a CC ni fijar presets; completar prueba en host con MIDI de control autorizado y sin transcribir salidas como verdad. Contrastar manifestaciones de plugin con canal efectivo y mapa, cotejar selección de sonidos con código introducido manualmente como control si el uso está autorizado, no utilizar ese control para alterar el original.
3. **STEMS_1_0_1** es adaptador WAV tras render externo; archivo JAM opaco y original. Sin JAM registrado, no automatizar. Usar lector RIFF basado en chunks, no offset fijo; verificar formato entero PCM de export específico, endian, layout, tamaño, duración real, contenedor, cola y mute por archivo. Para PCM hash, concatenar frames intercalados PCM entero firmado LE en geometría nativa; no resample, normalización, trim, padding ni conversión float. En 24 bits usar 3 bytes/canal. Guardar geometría junto a hash; no comparar hashes PCM de geometría distinta. Admitir WAVEFORMATEXTENSIBLE solo si el perfil lo declara y se verifica subformato/precisión y conversión canónica por separado. Error de RIFF, discrepancia de geometría o routing sin validar → cuarentena. MIX y solos no se reconstruyen entre sí.
4. Objetivo de estabilidad S05 posterior: medir dos pasadas de reinicio con mismo estado; perfil, calendario de tempo, ruta/preset, latencia, PDC, preroll, marcadores de clip y cola quedan fijados. Medir offsets y deriva con marcas técnicas fuera del material evaluado, registrar desplazamiento corregido por bus en muestras, signo explícito: `sample_ref = sample_observed - latency_samples`; compensar una vez. Deriva/residuo tras ajuste >2 ms en comienzo/fin o entre repeticiones → `BLOCKED_ALIGNMENT`. PCM distinto tras segundo render: declarar `NONDETERMINISTIC_DIAGNOSTIC` hasta documentar y congelar cota repetible; no usar en reserva si PCM no es reproducible en el perfil fijado. Señalar pico, frames y clipping por bus, ningún sample saturado en referencia seca. No pretender paridad con hardware, GPU u otros sistemas.

## 2. Contrato serializado

Un directorio por caso, bytes originales de solo lectura y dos vistas separadas: **publicable** (solo esquema, resultados agregados revisados) y **evaluador privado** (manifest, referencias, audios e inventario). El ejecutor de inferencia recibe solo MIX y un ID efímero opaco que no revela split, tempo, instrumento o familia; ningún MIDI, pista seca, nombre fuente ni labels. En casos solo autorizados, una mezcla de un único instrumento sigue siendo el único WAV de inferencia. Archivos separados de predicciones y resultados, congelados por SHA con configuración y versión.

**JSON maestro:** UTF-8 sin BOM; LF; campos y arrays con tipos explícitos, no `NaN` ni infinitos. Para sellos usar SHA-256 de los bytes versionados exactos, no del JSON reserializado. IDs ASCII no personales, localizaciones relativas dentro del caso, sin subida de rutas privadas. Campos obligatorios, aunque un campo nullable tenga valor `null` por no disponible:

| Campo | Tipo y regla |
|---|---|
| `schema_version, case_id, split, source_kind, admission, reasons` | `1.0.0`, ID estable, `development/validation/holdout`, `own_smf/maker_aux/stems_aux`, `ready/diagnostic/blocked`, array de códigos. `ready` solo con licencia/ruta/tempo/cobertura probados; las rutas auxiliares no sustituyen verdad de comandos. |
| `group_id, source_revision, profile_id, evidence_ids` | Grupo autoría/composición/familia/preset privado, versiones/huellas y referencias de aprobación. Sin publicar identidades ni semillas del holdout. |
| `permissions[]` | Por activo y fin `local_diagnostic/internal_eval/training/distribution/commercial`: `asset_id, purpose, decision` (allowed/denied/unknown), `authority_ref, evidence_ref, checked_utc`. Sin opción por defecto afirmativa; el PCM derivado necesita permiso propio. |
| `assets[]` | `asset_id, kind, relpath, bytes, sha256` (64 hex minúsculas), `origin_ref`. Kinds `smf_original,jam_original,mix,dry,wet,events,notes,mask,acoustic,host_trace,calibration`; paths únicos, sin archivos sin referenciar en el paquete entregado al eval. Para activos de audio: añadir `render_id,role,sample_rate_hz,channels,bits,encoding,frames,pcm_sha256,latency_samples,tail_frames,clip_samples`; WAV íntegro y PCM sin cabecera son huellas distintas. |
| `timing` | `smf_type:int|null, ppq:int|null, time_zero_asset_id, tempo_source, tempos:[{tick,us_per_quarter}], meters:[{tick,numerator,denominator}], filename_bpm:number|null, host_tempos:[{tick,us_per_quarter}], audio_origin_samples:int|null, calibration_asset_id`. Tick y µs enteros; conversiones por segmentos racionales y redondeo half-up de µs solo al exportar. No derivar tick de segundos ya redondeados. |
| `routes[]` | `route_id,track_index,channel,role,bus,patch_ref,ref_scope`, scope `exhaustive/partial/none`. Track 0-based, canal 1–16, altura numérica 0–127, canal nulo solo para meta sin canal. Rol `bass_1,bass_2,chords,lead,drums,fx,automation,transport,unresolved`. Una pista puede tener muchos canales y un rol puede enrutar a más de un bus: cada ruta explícita; un evento recibe un solo rol en una vista puntuable. Sin equivalencia automática entre canal, instrumento, preset, bus y nombre de octava. |
| `renders[]` | `render_id, repeat_group, engine, engine_version, engine_sha256, host, host_version, platform, render_mode, options_ref, preroll_frames, source_reset_id, route_trace_ref`; hash bytes completo para tool revisada cuando accesible, `null` con motivo en ruta diagnóstica. No presentar configuración como ejecución. |
| `metadata_mask` | `profile_id, status, event_ids, evidence_refs`. `status: not_applicable/verified/blocked`; `verified` requiere 20 IDs únicos enlazados a 10 pares, original Maker verificado; `blocked/not_applicable` implica máscara vacía y sin supresión. |
| `evaluation` | `policy_id, scoring_version, tolerances_ref, prior_bank_refs, split_seal_ref`; `coverage_by_role` derivada de rutas y validada; `confidence:null, selection_status:"BLOCKED_FOR_SELECTION"`. Ni versión de host, permisos o nivel de cobertura se deducen del nombre. |

Ejemplo **sin activos**, solo para probar que un caso bloqueado se representa sin inventar evidencia:

```json
{
  "schema_version": "1.0.0",
  "case_id": "SCHEMA-ONLY",
  "split": "development",
  "source_kind": "stems_aux",
  "admission": "blocked",
  "reasons": ["BLOCKED_STEMS_SAMPLE"],
  "group_id": "NON-CORPUS",
  "source_revision": "STEMS 1.0.1",
  "profile_id": "STEMS_1_0_1",
  "evidence_ids": [],
  "permissions": [],
  "assets": [],
  "timing": {
    "smf_type": null, "ppq": null, "time_zero_asset_id": null,
    "tempo_source": "unavailable", "tempos": [], "meters": [],
    "filename_bpm": null, "host_tempos": [], "audio_origin_samples": null,
    "calibration_asset_id": null
  },
  "routes": [],
  "renders": [],
  "metadata_mask": {
    "profile_id": null, "status": "not_applicable",
    "event_ids": [], "evidence_refs": []
  },
  "evaluation": {
    "policy_id": "steppa-s04-v1", "scoring_version": "1.0.0",
    "tolerances_ref": "#3-evaluación-10-congelada", "prior_bank_refs": [],
    "split_seal_ref": null, "coverage_by_role": {},
    "confidence": null, "selection_status": "BLOCKED_FOR_SELECTION"
  }
}
```

En caso bloqueado se admiten arrays vacíos y referencias nulas no disponibles; no es una admisión por defecto. Un `ready` requiere activos, rutas, referencias y permisos efectivos y verificables.

**CSV proyecciones del mismo manifest**, RFC 4180, encabezado exacto, comas, UTF-8, CRLF y comillas donde corresponda, campos nulos vacíos (cadenas vacías no permitidas en campos tipados). No usar tabla como export ejecutable, escapar en visor si hay texto no confiable; bytes MIDI originales no se reducen a CSV. Tipos por sufijo: ticks, tiempo, frames, canal, track, orden, número MIDI, ataque y release son enteros; flags/tokens se enumeran; huellas exactas. Si no se conoce alineación acústica, sus tiempos son nulos, nunca cero implícito.

```csv
events.csv: case_id,event_id,track_index,event_index,abs_tick,time_us,status_hex,kind,channel,data_hex,route_id,class
notes.csv: case_id,note_id,on_event_id,off_event_id,route_id,role,pitch,velocity,release_velocity,start_tick,end_tick,start_us,end_us,pair_status
acoustic.csv: case_id,acoustic_id,parent_note_id,render_id,route_id,label,onset_frame,end_frame,evidence_id,certainty
mask.csv: case_id,profile_id,note_ordinal,on_event_id,off_event_id,reason,evidence_id
metrics.csv: case_id,policy_id,view,role,coverage,tp,fp,fn,ambiguous,abstained,precision,recall,f1
```

- `events`: ID estable `e:<track>:<ordinal>`, ordinal 0, conserva todos los eventos, incluidas notas marcadoras y EOT. `status_hex` son dos hex minúsculas con estado expandido, `data_hex` payload sin VLQ de longitud, para meta incluye byte tipo seguido de payload; no es una receta de reconstrucción exacta. `note_on0` se conserva como representación en bruto y se interpreta como Off en pareja. Clase `musical/control/metadata_candidate/verified_metadata/system/unknown`. Comparten tick pero orden de origen, nunca ordenar On/Off para mejorar resultado. En tipo 1 conflictos de orden entre pistas sobre mismo canal requieren traza de host o quedan ambiguos, no resolver por conveniencia.
- `notes`: unión explícita al On y Off; vista de comandos por rol, excluye únicamente máscara aprobada y clases no tonales de la puntuación tonal, no del log. `pair_status=paired/missing_off/overlap_ambiguous`. Eventos en rutas distintas del mismo tono quedan diferenciados. Si varias notas se solapan sobre el mismo canal/altura y no hay vínculo verificable, no aplicar FIFO/LIFO como hecho musical; ataques verificables se conservan, fin nulo/ambiguo. Release acústico no modifica duración MIDI. Los Off sin On quedan como incidencias del log.
- `acoustic`: `realized_attack/release/echo/modulation/internal_retrigger/voice_stolen/ambiguous`, `certainty=verified/ambiguous/unobservable`. Padre si está acreditado; nunca crear nuevo On desde la envolvente; traza de modo seco más control wet, y cambiar solo un factor por control. Nunca puntuar salida de tono de un FX como si tuviera pitch MIDI por casualidad.
- Checks cruzados: manifest y CSV mismo ID, claves únicas, orden original, FK válidas, `end>=start`, duraciones en región evaluable, notas válidas 0–127, 20 IDs exactos de máscara si `verified`, archivos con hash/tamaño y rutas autorizadas, artista/semilla excluidos de reporte. Fallo ⇒ sin puntuación, con causa (`BLOCKED_RIGHTS/METADATA/TIMING/ALIGNMENT/ROUTING` o código más específico).

## 3. Evaluación 1.0 congelada

- Ventanas inclusivas: ataques ±50000 µs y diagnóstico separado ±20000 µs; completas además `abs(fin_pred-fin_ref)*5 <= max(250000,duración_ref_us)` (equivale a ±max(50 ms, 20 % del gate)). Batería por voz, ataques en vista separada; no mezclar con notas tonales ni FX. Tiempos se comparan respecto al marcador del clip y compensación congelada, nunca alinear por maximización posterior de F1.
- Grafo bipartito por caso/vista/rol/altura exacta; cada predicción y referencia se usan a lo sumo una vez. Formar aristas por ventanas y, para completas, exigir ambos límites desde el principio. Dos matching independientes (ataques y completas), nunca “completas” filtrando un matching de ataques. Objetivos lexicográficos: maximizar cardinalidad, minimizar suma de error absoluto de inicio, luego suma de error absoluto de fin solo en completas. Desempate final por IDs estables para que el resultado numérico sea reproducible; antes de desempatar, comprobar óptimos alternativos para cada identidad implícita en un cambio de baseline. Si una identidad puede quedar emparejada o no según empate, marcar ambigua y no acreditar ganancia/pérdida cierta; la cardinalidad no cambia.
- Reataques: referencia explícita del mismo pitch/rol, contabilizar por identidad y separar gates contiguos, solapados verificables y gap; nunca proyectar repetición para fabricar notas. Una predicción sin rol de un motor de mezcla solo se puntúa en vista agregada con anotación exhaustiva; sin asignación instrumental ciega no reclamar fiabilidad por rol. En vista parcial informar TP/FN auditables, FP/P/F1 nulos cuando no se pueden certificar; cero denominador = null. Abstenciones por caso/rol se publican aparte y no se convierten en exclusiones retrospectivas; un caso elegible sin predicciones cuenta FN.
- Publicar TP/FP/FN, P/R/F1 micro por vista exhaustiva y desglose por caso/rol, error/latencia, notas completas, reataques, octavas, pasos omitidos/añadidos 16/32/64 si la rejilla está anotada (sin suponer primer pulso), falsos sobre eco/modulación/release, coste (latencia, RAM, RTF, VRAM solo medida) y cobertura. En S06, ≥95 % P y R son meta de piloto para las vistas exhaustivas acordadas, no garantía poblacional ni sustituto de control de identidad; incluir por vista de ataques/completas, no esconder fallos de clase con F1. Conservar 104/104 aisladas First Light, 72/72 grave en mezcla y evidencia Tectonic previa; comparar identidad en exactos hashes cuando disponibles, no admitir control alternativo como regresión histórica. Sin perder identidades verificadas ni promover automáticamente; `confidence:null` y `BLOCKED_FOR_SELECTION`.

## 4. Custodia ciega

Mantener diseño S00: 12, 6 desarrollo/3 validación/3 reserva, estratificado 2/1/1 por cada tipo mono/poli/mezcla. El centro nombra custodio sin intervención en entrenamiento, matching de parámetros ni implementación. Custodio crea con autor distinto y derecho probado, guarda música, MIDI, audio, enlaces, semillas, códigos, roles, huellas por caso y rutas fuera de GitHub/artefactos CI; valida no solapamiento con D/V/T05/T06 ni familias históricas por fuente, firma transposición-invariante y PCM, y registra limitaciones si no se conoce la población de entrenamiento. Variantes permanecen en el mismo grupo. Ninguna de las tres piezas está creada.

Antes de que nadie vea sus audios o puntuaciones, sellar manifest e inventario privado; si se necesita recibo público usar SHA-256 de bytes de manifiesto privado con nonce aleatorio de 256 bits guardado por el custodio, divulgar solo compromiso y revisión, no hashes individuales ni nombre/código fácilmente enumerable. Congelar commit, imagen/config del motor, adaptador, tolerancias, matching, vistas, mínimos y criterio de caída. Custodio ejecuta el paquete congelado sin red y transfiere solo agregados revisados; el desarrollador no recibe etiquetas, audios ni datos por pieza de reserva. No abrir casos para ajustar umbral; cualquier acceso prematuro invalida esa reserva, se registra y no se recicla. Inclusión fijada antes de inferir; si faltan casos elegibles no se hincha el corpus. Desbloqueo, apertura o S05 requieren decisión del centro.

## 5. Qué queda para el relevo de ingeniería

- Primero adaptar el camino **MIDI propio + WAV propio**, usando fixtures pequeños no pertenecientes al corpus. Incluir pruebas de CC64, cambio tempo, On-0, mismo tick, track/canal, SMF 2/SMPTE, huella errónea, etiqueta ambigua, WAV con chunks adicionales, pérdida de rutas, metadatos suplantados y matcher greedy/equívoco del informe. Definir pasarela externa, no cambiar Dettato, inferencia ni thresholds.
- Segundo, probar en Windows x64 un solo host VST3 con allowlist y términos registrados: validar archivos oficiales por SHA, mantener originales intactos, capturar tempo y ruta, un render local autorizado y mapa de controles observado; reproducir Maker offline y validar que plugins procesan los 20 eventos sin perder música. Sin derechos, host o JAM, declarar el gate bloqueado por activo y usar solo ruta sintética permitida, no forzar evidencia.
- Entregar al centro commit, diff aislado, huellas, versiones, comandos, resultados y omitidos; no publicar originales externos o privados. El presente documento y el informe son el límite de este encargo: sin ejecución de S05/S06, sin edición de código de CodexJav, maestro PRACTICE, firmware ni automatizaciones.
