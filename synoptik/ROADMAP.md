# Guion maestro SYNOPTIK v1.1 — 12/12/2026
P0 = imprescindible 31D; P1 = deseable si P0 verde; P2 = posterior. Ejecutar en paralelo cuando interfaces congeladas. No cerrar fases por calendario.

| Fase | Objetivo | Responsable propuesto | Ventana objetivo | Puerta de salida |
|---|---|---|---|---|
| F00 | Identidad, contratos, coordinación | Dirección | 12 dic | Documentos y rama revisables |
| F01 P0 | APK esqueleto, USB host, permiso, enumeración UVC, captura/preview, diagnóstico | CODEXJAV | 12–14 dic | Formato real negociado y prueba tablet |
| F02 P0 | Motor visión offline: detección FM-1, esquinas, homografía, calidad | CODEXJOS | 12–17 dic | Fixtures reproducibles y casos negativos |
| F03 P0 | Seguimiento, ocultación, pérdida de fuente, recuperación y recorte manual | CODEXJOS + CODEXJAV (integración) | 15–19 dic | Sin imágenes antiguas como LIVE |
| F04 P0 | Escáner multipantalla, selección, identidades, perfiles | CODEXJOS (motor) / CODEXJAV (UI) | 15–20 dic | Dos candidatos independientes, sin intercambio silencioso |
| F05 P0 | Studio: arrastrar, redimensionar, aspecto, guardar, LIVE, bloqueo | DOTJAV (diseño/recursos) / CODEXJAV (implementación) | 16–23 dic | GUI usable tablet horizontal |
| F06 P0 | APK candidata, firma, pruebas e instalación offline, respaldo | CODEXJAV / DOTJOS (auditoría) | 24 dic | Artefacto verificable, instalación física |
| F07 P0 | Puesta en servicio física, segundo FM-1 si disponible, estabilidad 4 h | Jose / DOTJOS | 25–30 dic | Dictamen por SHA; release o fallback |
| F08 P1 | Perfil MiniLab 3 (prueba temprana multiformato, no bloquear P0) | CODEXJOS + DOTJAV | Paralela si no bloquea | Captura validada |
| F09 P2 | Wi-Fi local, perfiles universales avanzados, multicámara | Pendiente | Enero | Decisión posterior |

Camino crítico F01 + F02 -> F03/F04/F05 -> F06/F07. Prueba física individual primero; simulación de dos instancias para desarrollo, no certificar dos equipos sin ambos. Segundo equipo puede llegar hasta 29 dic: asegurar modo individual estable y recorte manual múltiple antes del 24. Si USB 4K no negocia, evaluar modo inferior legible o RPi local con medición; si automático falla, modo manual persistente. Si no supera aceptación, no etiquetar estable. Congelar extras en cuanto comprometan 31D.

Entrega mínima: APK offline, fuente óptica, un LCD FM-1 legible, segundo panel configurable, selección asistida/manual, corrección, recuperación, persistencia, modo LIVE, diagnóstico y respaldo. Meta dos FM-1 físicos simultáneos condicionada a entrega y encuadre. No usar OCR/generación para inventar píxeles.
