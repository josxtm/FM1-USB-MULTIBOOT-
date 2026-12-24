# Auditoría de incorporación · NEXUS-001

Fecha: 2026-12-24. DOTJAV. Alcance: inspección estática CLI-Anything, diseño e implementación local de piloto sobre contrato FM1 existente. No auditoría de todas sus aplicaciones.

## Fuentes fijadas

- CLI-Anything HKUDS: [34f519533bc175d2fe287ab8316b0dd99bb9cc43](https://github.com/HKUDS/CLI-Anything/commit/34f519533bc175d2fe287ab8316b0dd99bb9cc43). README, HARNESS.md, CONTRIBUTING, SECURITY, LICENSE, registry.json, public_registry.json, cli-hub/cli_hub/installer.py, cli-hub/cli_hub/registry.py, guides/session-locking.md y harnesses Audacity, WaveTone, MuseScore, Inkscape, Draw.io.
- FM1 main: [4723660deea399a58a010f844fc499abb5aceaad](https://github.com/josxtm/FM1-USB-MULTIBOOT-/commit/4723660deea399a58a010f844fc499abb5aceaad). AGENTS.md, PROJECTS.json, STATUS.md, FM1-DOCUMENTATION-STANDARD.md y FM1-UNIVERSE v1.8.0. CONTRATO v2, responsabilidades, CHO v2 consultados en docs/fm1-practice.
- FM1 #233: [ec7ea14f3c18e4c8ec4b75cd1da2f06454b3bbee](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/233); contrato lab_contract.py, dispatcher y relector lab_wasm_verify.py y dependencias locales con 8/8 Git blob IDs cotejados. La candidata está apilada sobre esa rama; no está integrada.
- Búsquedas de CLI-Anything y nexus en PR/issue y ramas: sin coincidencias directas devueltas por GitHub. No implica ausencia absoluta de trabajos privados.

## Hallazgos sobre CLI-Anything

| Hallazgo | Evidencia | Decisión |
|---|---|---|
| Agentes consumen comandos estructurados, archivos y estado, más pruebas de salida real | HARNESS.md fases 1–7 | Adoptar diseño de verbos, JSON, evidencia y validación del backend |
| 79 entradas de harness + 24 herramientas externas, 103 IDs distintos | registry.json / public_registry.json | Catálogo, no certificación |
| El instalador puede ejecutar comandos del registro remoto, algunos mediante shell; las versiones no siempre están fijadas | cli-hub/cli_hub/installer.py, registry.py | NO-GO instalación o actualización automática, NO-GO ejecutar comandos de terceros sin revisión |
| Su guía de bloqueo permite continuar cuando el bloqueo no está disponible; no equivale por sí sola a una transacción persistente | cli-anything-plugin/guides/session-locking.md | No adoptar persistencia; NEXUS no guarda sesiones ni escribe en backend |
| Fuente raíz Apache-2.0 y un classifier MIT en setup.py Audacity; backends mantienen sus propias licencias | LICENSE, audacity/agent-harness/setup.py | No copiar componentes ni asumir licencia universal |
| Cifras diferentes anunciadas por README (2.461, 2.464, suma filas 2.622); TEST Audacity 154 vs README 161 | README, audacity/agent-harness/cli_anything/audacity/tests/TEST.md | Pruebas upstream declaradas, no reproducidas. No calificarlas como cobertura independiente |
| Proyecto Audacity JSON + SoX, no AUP3 nativo | audacity/agent-harness/AUDACITY.md | Auxiliar de audio potencial, no sustituto de transcriptor |
| WaveTone prepara y abre el ejecutable Windows; análisis/export GUI | wavetone/agent-harness/WAVETONE.md | No es una transcripción headless validada |
| MuseScore usa su ejecutable y formatos de partitura; Inkscape/Draw.io operan con SVG/XML y sus backends | SOPs respectivos | Explorar para casos autorizados tras verificar dependencia y calidad de artefacto |

## Contrato de seguridad del piloto

- Siete verbos cerrados; no ejecución de motores, shell, red, hardware, cambios de firmware, descarga, instalación o registro de herramientas.
- Dos módulos revisados se cargan verificando SHA-256 de los bytes exactos antes de compilar; cualquier otra versión devuelve BLOCKED. No búsqueda de backend en PATH. El llamante usa intérprete, checkout y entorno de confianza (no aislamiento de procesos ni autorización de usuario).
- Lecturas de archivos con directorio autorizado explícito, componentes relativos validados y descriptores Linux que rechazan enlaces simbólicos en cada componente, archivos no regulares y enlaces duros en entradas directas. Tamaños máximos: JSON 64 KiB, HTML 16 MiB, WAV 64 MiB. Los recibos WASM siguen los límites y validaciones del relector central; requieren un pin externo. La raíz explícita debe ser de confianza y estar provisionada por el responsable. No se certifica defensa contra un actor concurrente con permisos de escritura al workspace, ni multiusuario, ni que un hash sea una firma.
- El relector WASM conserva su semántica exacta, incluida distinción HOST_WASM/FULL_SYSTEM_WASM, capacidades solo registradas, físico NOT_EXECUTED, aislamiento NOT_CERTIFIED. La verificación nativa queda BLOCKED deliberadamente hasta revisar sus rutas y límites; nunca fallback.
- Las guías no se renderizan ni se ejecutan scripts; los recuentos de referencias no garantizan autonomía offline. El inspector WAV no transcribe, genera, escucha ni procesa música. Ningún audio o firmware original se utilizó.
- JSON con errores tipados, sin rutas absolutas ni contenido privado. Los ejemplos no son nuevas capacidades ni acceso real. No se devuelve la lista de eventos de una solicitud de planificación.

## Dictamen

GO técnico de piloto local de solo lectura sobre los pins descritos, **pendiente de revisión independiente**. NO-GO despliegue, adopción productiva, ejecución, automatización, instalación de Hub, publicación de material privado, integración nativa o acceso a dispositivos físicos. No se ha modificado el contrato, dispatcher ni módulo de otro agente.

