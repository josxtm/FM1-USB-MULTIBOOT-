# Hoja de ruta — FM1 SCREEN

Revisión de alcance: 2026-12-12. Desarrollo propio de SCREEN, coordinado con ANALIZER. No establece una fecha de entrega ni modifica permisos.

## Objetivo y alcance

Visualizar en Android el LCD del FM-1 con la máxima fidelidad que permita cada firmware. Diferenciar el espejo físico, el render virtual offline y el estado de parámetros observado. Mantener el audio y firmware en el instrumento.

**STEPPA queda fuera del plan activo de SCREEN:** no es una dependencia obligatoria, fase, puerta de aceptación ni prioridad de integración. No abrir tareas ni fusionar ramas STEPPA por defecto. Solo considerar una aportación aislada si resuelve una necesidad concreta y demostrada de SCREEN, con revisión de alcance, evidencia y pruebas de regresión propias. Conservar código ya integrado y validado, historial, ramas y PR existentes; esta decisión no cambia el guion ni los estados de otros módulos.

| Prioridad | Objetivo | Criterio de aceptación |
|---|---|---|
| Cerrado por software | Regresión visual [#90](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/90) | [#92](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/92), móvil y tablet PASS, CI 46551044662. Mantener regresión cubierta. |
| 1 | [032 Multilingual Edition](docs/MULTILINGUAL-032.md) | Candidata congelada en 195bc5d0995500d296a1830c2e07f1bf91992779; [CI 48967440071](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/48967440071) PASS de APK, JVM/lint, móvil y tablet. Pendiente aceptación física de idioma, LCD, navegación y retorno de segundo plano; endurance omitida. No alterar la candidata durante la aceptación. |
| 2 | Felucca 1.8.4 / BRIDGE-02 offline | [#202](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/202) y [#203](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/203), candidatas independientes. Validar integración del motor original, RGB565 240 × 240, consumidor Android, cancelación, ciclo de vida y regresión de producto; etiquetar imagen virtual offline. Android 15 laboratorio PASS; no extrapolar a Android 10 ni al LCD físico. |
| 3 | Integración ANALIZER → SCREEN | Consumir perfiles de compatibilidad y capturas FL/FMA1 verificadas; ANALIZER conserva autoridad de compatibilidad. Importación offline no acredita pista, frescura ni sincronización física. No activar TX, consultas ni nuevos comandos. |
| 4 | Estabilidad y diagnóstico de duplicación | Validar parser/render, desconexión, reconexión, rendimiento y resistencia. USB como transporte requerido; BLE condicionado al protocolo y Wi-Fi como investigación opcional. Pruebas físicas solo con autorización y dispositivo; si no hay evidencia suficiente, mantener liveSynchronized=false. |
| 5 | GUI y perfiles de controles | Conservar vistas y funciones verificadas; interfaz compacta, visual y adaptable a móvil/tablet. Consumir compatibilidad respaldada por ANALIZER; no añadir comandos experimentales. |
| 6 | Calidad de publicación | Enlazar cada CI, artefacto, firma, hash, incidencia y limitación; mantener historial y verificar custodia conforme al protocolo MWAVE-FM1. Distinguir APK candidata de release, CI de prueba física y depósito documental de copia verificada. |

## Regla de continuación

En cada ciclo autorizado, elegir la siguiente tarea propia ejecutable según evidencia y dependencias reales. Si una prueba física está bloqueada, continuar el trabajo offline independiente sin ampliar permisos ni repetir operaciones inciertas. No modificar firmware, bootloader o hardware, no fusionar automáticamente y no declarar sincronización en vivo por una prueba de laboratorio. Mantener los límites de [seguridad](SECURITY.md) y el [protocolo local AUTO-RESOLVED](docs/AUTO-RESOLVED.md).

No hay release 032 acreditada. No declarar la corrección por el mero hecho de que se haya compilado.
