# Guion maestro específico 03 — Persistencia y recuperación de sesiones
Fecha local 2026-12-08. [PR #148](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/148). Diseño y prototipo host aislado, no integración. Alcance BBL-04/05/06. Head de entrada e86692e2254510b50947fb0179cadaab8525e3ce; [Synchronizer](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/48027106394) y [Catalogue](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/48027106378) completed/success comprobados. No fusionar, no escribir instrumento, no cambiar STEPPA, productos, registros o permisos.

## 0. Evidencias y reutilización
Fuentes recuperadas:
- [Fase 4](BBL-RESEARCH-PHASE-04-PERSISTENCE-2026-12-08.md), blob 4dce996f5a950fe84a69dbbc19f2a80c2f792afa: SST de regiones RAM específicas, SMP, mirror NOR diferido, WAV mono de línea y audición downmix. No acredita captura máster BBL SD ni estado completo PSRAM. Hallazgos: sobrescritura, CRC no repetido al restaurar, cabecera WAV incompleta y contador de escritura.
- [Seguimiento](BBL-RESEARCH-FOLLOWUP-CI-AND-VALIDATION-2026-12-08.md), blob ad1676b706c8bf5596410147601bd9db0438647f: SLOOP captura máster estéreo USB documentada, no ruta BBL SD.
- [PRACTICE arquitectura](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/0eda9d4d93718de05070528fc727fb9326c5afd6/fm1-practice/ARCHITECTURE.md), blob b00153be17986eb2ddef576134ff71cf12b0e80c: HTML autónomo privado, índice específico, UNICO; no acceso al maestro. No sustituirlo.
- [MUSIC ANALIZER README](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/docs/fm1-music-analizer/fm1-music-analizer/README.md), blob b55823a2e4099408a4abfa5059a9d6b404facd6b: declara WAV mono/estéreo hasta 60s, tempo conocido, CSV notas; MSI Windows/CUDA, rama documental; no certificar todos los límites del motor vigente sin maestro privado. No reabrir T06 ni variar reserva independiente.
- [SloppyLoops PoC P0](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/docs/fm1-music-analizer/fm1-music-analizer/docs/timbre/FM1-SLOPPYLOOPS-INFORME-P0.md), blob d74c5475d829815260aa7fed5230ca92b9c575e3: informe existente de captura digital emulada Linux v0.5.1 de ocho firmwares, PCM16LE estéreo 44100 nominal, SHA WAV/PCM por separado; Windows y paridad física pendientes. Se leyó informe, no se reejecutó ni descargó ZIP. Reutilizar su procedencia y no crear otro capturador.

## 1. Separar cuatro objetos
1. Sesión pedagógica: patrón, tempo, notas, parámetros simulados, ejercicio, preferencias pertinentes; portable solo según esquema definido.
2. Captura musical: audio original inmutable, origen (host/emulador/físico/sintético), reloj, formato y canales; derivados separados.
3. Resultado de análisis: CSV y otros artefactos asociados a hash de entrada y revisión de motor, no sustituye original ni altera corpus congelado.
4. Snapshot nativo: SST/SMP/NOR, binario dependiente de revisión exacta y layout; conservar como referencia opaca y nunca restaurar al equipo desde este guion.

No convertir RAM snapshot en proyecto portable ni etiquetar WAV como máster sin procedencia. No publicar audio privado ni datos de usuario en KB. Mantener FM1 DOCUMENTATION STANDARD y CONTRACT v2; el formato propuesto es privado y no cambia esquema central.

## 2. Diseño de almacenamiento
Generaciones inmutables por sesión, identificador estable y número creciente; staging en mismo filesystem, escritura comprobada, flush/fsync cuando plataforma lo permite, relectura y verificación de bytes, manifest con tamaño/SHA256/metadatos, commit de directorio o transacción equivalente; conservar anterior hasta nueva validación. Al abrir buscar generaciones completas verificadas; si nueva corrupta recuperar anterior con aviso y conservar evidencia, si ninguna válida bloquear. No reutilizar número de generación, no borrar automáticamente staging ni generaciones dañadas antes de revisión. SHA256 detecta inconsistencia accidental, no autentica origen frente a modificación de manifest y datos. En Windows comprobar semántica y durabilidad del mecanismo real; en navegador evaluar IndexedDB y cuotas, transacción local y exportación explícita de backup, sin asumir fsync o persistencia del navegador. No aplicar protocolo Linux sin adaptación a FAT/SD ni WebView.

Manifest propuesto: schema, session_id, generation, parent_generation, created_at, source_kind, firmware_id/version/build_sha si conocido, engine_revision si emulado o analizado, capture_clock, channel_layout (unknown si no acreditado), artifacts[{role,path,bytes,sha256,format,provenance}], status y discontinuities. Mantener original y derivado con hash distinto. Validar paths relativos, duplicados, límites, schema, identidad, hashes y metadatos antes de promoción. Especificar locking de escritor único o concurrencia transaccional, quotas y recuperación; no afirmar implementado en PoC.

## 3. Fases
S0 reconciliar maestros privados y sus almacenes existentes, fijar SHA, preservar versiones, inventariar formatos e interfaces. Bloqueo actual: maestros no accesibles en sesión; no crear entrega falsa.
S1 BBL-04: persistencia pedagógica versionada; adaptación de esquema y pruebas de migración, backup, corrupción, quota y cancelación; no restaurar SST físico. En PRACTICE reutilizar patrones y UI existente, sin duplicar motor.
S2 BBL-05: ingreso de grabación host o emulada ya existente; capturar metadatos y distinguir línea mono, máster estéreo, multicanal desconocido. Reusar PoC SloppyLoops cuando proceda, no asumir BBL máster SD. Ingesta completa y segmentación derivada por límites verificados del motor MUSIC ANALIZER (README de referencia 60s); nunca truncar silenciosamente audio original. No abrir dispositivo ni generar MIDI.
S3 BBL-06: audición del original preservando canales/orden y reloj; preview mono derivado etiquetado, nunca sobrescribe fuente. Verificar duración, stop, errores, ausencia de señal en contrafase si se elige downmix, origen y discontinuidades. No asumir equivalencia con reproducción BBL.
S4 recuperación y biblioteca: probar fallos en cada frontera de escritura y promoción, metadatos y archivos corruptos, disco lleno, bloqueo concurrente, cuotas, restauración; conservar registros de fallo. Importación segura de paquetes requiere prueba de path traversal y límites; no está en PoC.
S5 integración y aceptación privada: Windows MSI para MUSIC ANALIZER y navegadores Android/iPad para PRACTICE. Regresión de motor, rutas, audio y corpus congelados, no alterar métricas de precisión. Informe con hash y PASS/FAIL/SKIPPED/NO ACREDITADO. No generar APK ni firmware, no publicar material privado. No integrar por lectura de informe.

## 4. Prototipo ejecutado
Python unittest sobre filesystem temporal Linux, escritor único, sin acceso hardware ni productos. 24/24 PASS, 0.124s en ejecución final. Primer intento 24 errores de setup por índice incorrecto del identificador data en la tupla struct.unpack; corregido de h[12] a h[11] y suite completa reejecutada. SHA256 código final ca6299c9aebca85ab63d775c063f77b788a84c0e4b2400d7bd3823d9bff1583a; resultados finales 8c715976f4dec728cf25bb96c921b13778ff480d4494605f75bbc1e0d6af7d6a. Código y logs locales se entregan al propietario, no se afirma publicados en GitHub.

Fixture A: WAV PCM16LE 44100 estéreo, 64 frames L100/R-100. B: WAV PCM16LE 48000 mono, 64 frames valor100. Cada prueba crea directorio temporal con A en g00000001. save valida cabecera canónica 44 bytes RIFF/WAVE PCM16, rate 44100/48000, 1/2 canales, blockAlign, byteRate y longitudes exactas; escribe audio y manifest en .stage-* con apertura exclusiva, fsync archivos y directorio, verifica relectura, rename a gNNNNNNNN, fsync padre. recover recorre nombres válidos en orden inverso, rechaza enlaces simbólicos en archivos o generación, verifica schema/generation/source synthetic/hash/size/metadatos, límites de lectura 8192 manifest y 1MiB audio. El manifest reducido PoC no implementa el contrato propuesto completo. Los límites son de lectura, no una política robusta de escritura. Sin ZIP, no concurrencia, no corpus grande ni análisis real.

| Prueba | Resultado |
|---|---|
| roundtrip, second_generation, old_preserved | bytes exactos y generación anterior conservada |
| created_failure, audio_failure, manifest_failure, verified_failure | excepción inyectada antes de rename, recupera A |
| renamed_failure, synced_failure | excepción tras rename, recupera B visible y válido |
| corrupt_audio, truncated_audio, missing_manifest | recupera A |
| wrong_schema, wrong_generation, wrong_hash, wrong_size, wrong_audio_metadata, malformed_manifest | recupera A |
| reject_truncated_input | rechazo y A conservada |
| stereo_preserved, mono_metadata | muestras y formato correctos |
| no_valid_generation | devuelve None, no inventa datos |
| symlink_rejected | recupera A |
| no_generation_reuse | tercera generación aunque segunda inválida |

24 tests distintos. Los fallos simulados son excepciones antes/después de operaciones, NO pérdida eléctrica, error fsync, disco lleno, prueba FAT, Windows o Android. El directorio renombrado es visible antes de fsync padre; persistencia ante caída del sistema no acreditada. El lector solo acepta WAV PCM16 canónico, no extensible, chunks adicionales, RF64 o múltiples pistas; no sustituir el importador real. SHA no firma. No se midió rendimiento a escala. El prototipo no es componente de producto.

## 5. Cierre
Guion 03 preparado, 24 nuevas pruebas de PoC; acumulado histórico 294+24=318 comprobaciones heterogéneas, no cobertura. Integración y hardware pendientes. Solo este informe nuevo en PR #148, no modificar productos, protocolos o destinos. Siguiente guion 04: sampling y multisampling.