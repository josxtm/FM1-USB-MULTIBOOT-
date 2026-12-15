# FWI-001 — Guion maestro y directiva permanente v1.0
14/12/2026. Alcance: TOP 10 del Hub para M-VAVE FM-1, originales privados, ejecución headless y aprovechamiento transversal. No tocar hardware, TX físico, Wi-Fi, Bluetooth, bootloader ni firmware. No activar pausados. 
| Fase | Puerta y salida |
|---|---|
| FWI-00 | Ranking oficial autorizado completo, fecha, unidad, top 10 distintos; si no existe, bloqueo sin ranking alternativo implícito. Reutilizar catálogo central. |
| FWI-01 | Descargar desde fuente original autorizada, licencia, SHA-256, tamaño, hardware, conservar versión; cuarentena y verificación de copia Dropbox. |
| FWI-02 | Identificar contenedor, chipset y ABI por documentación/código; nunca asumir compatibilidad por nombre. |
| FWI-03 | Arranque virtual aislado, reset reproducible, LCD 240x240 cuando aplique, tiempo y evidencia; fallo separado de no soportado. |
| FWI-04 | Síntesis, notas, ADSR, filtros, osciladores, voz y polifonía; estímulos MIDI idénticos y notas límite. |
| FWI-05 | Secuenciación: tempo, swing, pasos, patrones, sincronía y repetibilidad. |
| FWI-06 | Efectos, LFO, modulación, automatización, rutas de señal; registrar parámetros y observables. |
| FWI-07 | MIDI/USB virtual: enumeración, mensajes, clock, SysEx autorizado en simulación, UAC16/24 si soportado, no acceso a puerto físico. |
| FWI-08 | PCM: sample rate, canales, formato, duración, RMS, pico, clipping, espectro, transitorios; no inferir salida analógica ni calidad física. |
| FWI-09 | Tres repeticiones por escenario, estabilidad, CPU/RAM del host, latencia simulada, polifonía; fijar motor, semilla, fixture y timeout. |
| FWI-10 | Perfiles de artista y género: comparación con estímulos sintéticos y características musicales autorizadas, separar capacidad, similitud y facilidad; no afirmar clonación sonora. |
| FWI-11 | Informe por firmware/versión/hardware, matriz comparativa con cobertura, limitaciones, referencias a evidencias sanitizadas y regresiones. |
| FWI-12 | Publicar delta CONTRACT v2 por PR a docs/fm1-practice; CHOA audita, CHOCOR coordina; acuses reales por consumidor. |
 
## Identidad, contrato y estados
job_id = SHA-256 de JSON canónico con firmware, version, hardware, sha256 y plan_version. La ejecución añade motor y fixtures por revisión/huella, run_id, UTC, estado por prueba (PASS, FAIL, UNSUPPORTED, BLOCKED, NOT_RUN), repetición y evidencia (sha256 de artefacto privado, métrica y referencia pública sanitizada). No reutilizar resultados de otra combinación; mantener histórico. Retentar errores transitorios con límite; no repetir resultados completos salvo cambio de motor/plan/fixture/firmware o regresión autorizada. Un único worker con lock/lease y escrituras atómicas; no duplicar por eventos de sincronización. No cargar firmware si no hay gate de aislamiento verificado por emulator-qa. No introducir tokens en el entorno de ejecución. La primera puerta de extremo a extremo requiere un firmware piloto con recuperación independiente de Dropbox y evidencia real de arranque y PCM/MIDI cuando disponibles.

## Perfil piloto BB-001
Boris Brejcha / High-Tech Minimal: bass 20, sequencing 20, modulation 15, automation 15, midi_sync 10, effects 10, stability 10. Escala 0–100 por métrica con rúbrica versionada antes de comparar; pesos propuestos, no calibrados. Cada métrica requiere evidencia propia, tres repeticiones y comparabilidad de motor/fixture. Sin cobertura completa, sin nota global. ARTIST LAB y MUSIC ANALIZER aportan características autorizadas; no subir canciones, stems o presets de terceros. Añadir Acid Techno, Melodic Techno, Ambient, Industrial y experimental con perfiles independientes y aprobación.
 
## Difusión
El informe privado queda en almacenamiento autorizado; el resumen público contiene solo datos propios y referencias públicas. Aplicar CONTRACT v2 con module, evidence, verification_status y targets autorizados en project-registry.json. Usar targets [] hasta validar destino; all-index global accesible a consumidores autorizados; no interpretar shared como todos (solo PRACTICE/ANALYZER). PRACTICE: ejercicios; ANALIZER: compatibilidad; SCREEN: LCD; LINK/USB LAB: MIDI/audio; CHORDS/MUSIC THEORY: polifonía y armonía; MUSUK/ARTIST LAB/MUSIC ANALIZER: capacidades sonoras; SEQTIK: secuencias; CONNECTION: compatibilidad; AgendaPR: estado y enlaces. El interés descriptivo no constituye destino técnico, orden, ni acuse. Todos los módulos consultan el índice global durante su próximo ciclo autorizado y registran adopción por hash/PR. Pausados no se reactivan. No crear destinos, órdenes o automatizaciones adicionales.

## Criterios de cierre
Código/CI, recuperación de originales, ranking, adaptador, sandbox, ejecución física y virtual, distribución, archivo e integración individual se acreditan por separado. Actualmente candidato de planificador/score y adquisición local; worker privado desplegado, lectura remota Dropbox, motor y piloto pendientes. Sin TOP 10 oficial verificado. La aprobación del propietario no sustituye la licencia del autor ni evidencia de aislamiento.

## Adquisición candidata 0.1.1
`acquire.py --manifest /private/ranking.json --root /private/synced-root --approved-host HOST --private-worker-approved` implementa transferencia acotada, lista de hosts revisados, redirecciones restringidas, cuarentena temporal, hash, tamaño, deduplicación y publicación local sin sobrescritura. No acredita sincronización ni lectura remota Dropbox: requiere comprobación independiente y no permite despachar al emulador. No ejecutar en CI público. El Synchronizer existente ejecuta ocho tests sintéticos mediante test_firmware_intelligence_suite.py; ninguna prueba descarga firmware real.
