# FWI-TEST-MATRIX-001 — Plan de ensayos exactos y comparación
2026-12-14. Plan de solicitudes a EMULATOR LAB, no resultado de una ejecución. Inventario auditado: commit 3b8ad85cdaa00ceef30cb1d29ac0f62d10418691 (FWI-INVENTORY-17-AUDITED.json).
## Admisión
Identidad de entrada: family/version/FWSC SHA-256, bytes, fuente, perfil exacto, engine SHA-256, capabilities, contrato central v1 y recibo. Reutilizar únicamente #233 y las ampliaciones aprobadas por Dirección. El índice cruza 17 originales con perfiles por SHA-256 exacto: V15, Felucca 1.8.4 y Tether 1.2 tienen evidencia anterior; 14 no tienen perfil FWSC exacto en el registro examinado. HOST_WASM SLOOP/Felucca no sustituye al FWSC original. No certificar físico, no copiar señales entre versiones.
## Ensayos comunes por capacidades
- BOOT: arranque, duración medida en el reloj del motor, errores explícitos, LCD inicial, PCM reposo.
- PANEL: tecla, botón, encoder en una secuencia determinista; comparar cambios de LCD y estado.
- MIDI: Note On/Off, ráfagas, CC/clock/SysEx solo si el perfil admite cada transporte; registrar pérdidas y notas sostenidas.
- AUDIO: PCM digital en formato del perfil, pico/RMS, clipping, silencio, envolvente y cola de nota; separar USB virtual de tap WASM. Sin puntuación subjetiva automática.
- SEQ: tempo y patrón sintético, tiempos de evento, duración, cambios de sección y automatización, cuando el perfil y firmware los permitan.
- FLASH: guardar/releer/restaurar según capacidades verificadas; no confundir restauración de bytes con compatibilidad de proyectos.
- REGRESSION: repetir misma configuración y estímulos por versión con perfil de modo comparable, conservar diferencias de motor; si cambia motor o HAL declarar comparación condicionada.
- UNSUPPORTED/NOT_EXECUTED: distinguir un ensayo no realizado de un fallo real.
## Piloto comparativo SLOOP latest+2
2.8.3 SHA 5444afd3c69c409352e1aed35a56205f13f11e60790de146593c4618a43f3528; 2.8.4 SHA 5a6a0843c868650dba6718cf85e43e719aec18c3dc5cc803c57c38b382158d4e; 2.8.5 SHA b0446effb840740a3aa5c386ce004e79334e4f833d48d82a9eb5edbfde92ae67.
Patrón original de prueba, sin copiar música de terceros, a 128 BPM, 16 pasos de semicorchea, 4 compases (7.5 s), misma configuración en las tres versiones, no confundir boceto con preset ejecutado. Índices 1-based:
- Percusión: kick en 1,5,9,13; hi-hat cerrado en 3,7,11,15; velocidad 100 y 75 respectivamente.
- Bajo: MIDI notas [36,36,39,36,43] en pasos [3,6,8,11,14], duración 1 paso, velocidad 100.
- Pluck: notas [60,63,67,60,70,67] en pasos [1,4,7,10,13,16], duración 1 paso, velocidad 85.
- Pad: notas [48,55,60] simultáneas en paso 1, duración 8 pasos, velocidad 65.
Aplicar solo mediante capacidades aprobadas; asignación de pistas/canales y mapeo de control son responsabilidad del adaptador de perfil, validar antes de ejecutar. Capturar al menos un compás de reposo y colas. Comparar timing, picos, RMS, nota pegada, clipping y regresiones. Los cambios de flash chip de 2.8.5 no se pueden certificar físicamente por este patrón.
## Priorización
P01 SLOOP (admisión 3 exactos), Felucca (1 exacto previamente, 2 nuevos), Skiff (3), AMB-1 (3), FMini-1 (3); V15/Tether referencia previa, no sustituir por V15 al probar otras versiones. Control de recepción: nueva ejecución requiere solicitud/recibo auténticos, evidencia de salida y perfil exacto, no cambiar estado por un PASS antiguo. No nueva emulación autónoma iniciada por este documento.
