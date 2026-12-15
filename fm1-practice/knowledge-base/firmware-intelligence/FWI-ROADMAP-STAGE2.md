# FWI-ROADMAP-STAGE2 — Plan de evolución y aceptación
2026-12-14. Propuesta de ejecución técnica; no equivale a aprobación de fusiones ni puesta en servicio de nuevas automatizaciones.

## Base real
FWI-DYNAMIC-002: 17 identidades de versión, 7 familias, 14 nuevos originales, dos recibos de adquisición manual; auditoría independiente parcial. SLOOP, Felucca, Skiff, AMB-1 y FMini-1 con latest+2. V15 y Tether 1.2 conservados. Activador único v0.4 confirmado por captura; horario exacto y primera ejecución programada pendientes. Incidencia receipt.ok/deferred documentada. Referencias #230 y #240. #233 emulador central con perfiles específicos; HOST_WASM no equivale al binario FWSC de una versión. No certificar hardware, USB físico ni audio subjetivo a partir de pruebas sintéticas. Directriz FWI-VERSION-001 sigue vigente.
## Orden de ejecución
| Fase | Entregable | Criterio de aceptación |
|---|---|---|
| F14-A | Auditoría inicial y corrección de estado del descargador | 17/17 hashes y tamaños contrastados, dueño/privacidad, recibos conciliados; separar cobertura acumulada, aplazamientos y fallos; pruebas del cambio en rama, sin alterar instalación actual hasta revisión |
| F05 | Catálogo TOP 20 + 5 estratégicos | Ranking por instalaciones del Hub con fecha y ámbito; confirmar target y fuente original, licencia, canal, release, hashes; latest+2 cuando existan; lista de exclusiones y bloqueos |
| F06 | Contrato de ensayos y cola central | Solicitud por hash exacto, perfil aprobado #233, arranque LCD PCM MIDI controles según capacidades; recibos reproducibles; estados NOT_EXECUTED y UNSUPPORTED explícitos |
| F11 | Comparación de versiones | Misma secuencia original, semilla, perfil y configuración; medir cambios de LCD, señal PCM, note-off, sincronía, persistencia y regresiones; no extrapolar puertos no emulados |
| F07 | Inteligencia musical | Ficha por versión y género con evidencias separadas documental/medición/escucha; patrón original de ensayo High-Tech Minimal, Acid, Hypnotic, Melodic y Ambient; perfil Boris Brejcha como referencia de rasgos musicales, no imitación exacta ni promesa de recrear temas |
| F09 | Base de conocimiento | Índice consultable por familia, versión, función y hash; ficha canónica con fuentes, licencia, capacidades, evidencias, incidencias, versión de perfil y vigencia; ubicación central y referencias cruzadas |
| F12 | Transferencia a módulos | Matriz función/protocolo/módulo consumidor; pruebas de contrato y ticket verificable para SCREEN, SEQTIK, CHORDS, MUSUK, PRACTICE, CONNECTION y USB LAB; respetar licencias |
| F13 | Recomendaciones | Matriz multicriterio con pesos explícitos y datos faltantes; recomendar por escenario, equipo, género y limitaciones, no solo popularidad |
| F08 | Réplica Dropbox y recuperación | Copia privada, hashes de ida/vuelta y simulacro de restauración sin borrar originales; sin publicar credenciales ni contratar costes |
| F10 | Informe diario | 08:00 Europe/Madrid; nuevo/actualizado/descargado/probado/bloqueado, fallos y cobertura latest+2, fecha de último ciclo y enlaces de evidencia; no declarar entrega automática hasta verificar programación y canal |
| F14-B | Mantenimiento | Auditoría periódica, control de cuotas, fallos, caché y licencias; evitar nuevos proyectos/activadores innecesarios |

## Primer piloto
SLOOP 2.8.5/2.8.4/2.8.3: ya archivado, prioridad de adquisición cumplida; reutilizar FWI-002-SLOOP y solicitar perfil exacto central. No desarrollar emulador paralelo. Primer patrón original de 16 pasos a 128 BPM, tres pistas de síntesis y percusión, comparación determinista si el perfil permite. Después Felucca, Skiff, AMB-1 y FMini-1. Pruebas que requieran hardware físico se quedan fuera del resultado virtual. Los módulos pueden consumir capacidades documentadas con etiqueta DOCUMENTED, no TESTED.
## Guardrails
Drive maestro exclusivo de cuenta autorizada; Dropbox contingencia. No nuevos costes contratados, no borrar originales, no redistribuir binarios/activos sin permiso, no sobrescribir identidades; mantener límites del Hub. No modificar Apps Script ni crear activadores durante esta etapa de diseño. Priorizar actividades independientes de intervención del propietario. El horario del informe es objetivo, no una automatización creada por este documento.
