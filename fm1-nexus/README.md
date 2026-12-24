# FM1 NEXUS — piloto v0.1.0

**Nombre aprobado por Javier · DOTJAV · 2026-12-24.** Interfaz transversal interna, inspirada en CLI-Anything, para que los agentes usen capacidades existentes con resultados estructurados y trazables. Candidata independiente, no un registro canónico aprobado, un nuevo agente, un emulador, ni un servicio productivo.

## Alcance actual

| Comando | Resultado | Garantía y límite |
|---|---|---|
| `info` | Inventario JSON de comandos y pins | Sin acceder a motores |
| `emu profiles` | Nueve perfiles del contrato #233 | DECLARED_NOT_EXECUTED; capacidades declaradas, no nuevas pruebas |
| `emu example <perfil>` | Ejemplo exacto del contrato | No ejecuta |
| `emu plan <request.json>` | Identidad, adaptador y estado del plan canónico | Sin devolver eventos privados; PLANNED_NOT_EXECUTED |
| `emu verify <request.json> <run> --receipt-sha256 <pin>` | Relectura WASM según el verificador de #233 | PIN_MATCHED_NOT_SIGNED; ni ejecución fresca ni certificación física |
| `guide inspect <guide.html>` | Hash, título presente, recuento de cabeceras, imágenes y referencias de atributos, presencia de leyenda | Solo estático; no DOM, CSS o JavaScript ejecutado, no conformidad visual ni offline |
| `audio inspect <fixture.wav>` | Metadatos PCM, duración racional exacta, integridad estructural y hash | Sin DSP, reproducción, inferencia ni transcripción |

El objeto JSON tiene versión, comando, estado, ejecución y alcance físico. 0 = resultado del comando, 2 = REJECTED, 3 = BLOCKED. La ayuda y la versión son texto. Un código 0 de inspección no significa que el producto subyacente esté aceptado.

## Ejecución reproducible

Desde la raíz de la rama del candidato, en Linux x86_64 (Python 3.12.16 probado, solo biblioteca estándar), con un checkout íntegro del contrato fijado a #233:

```sh
python fm1-nexus/nexus.py info
python fm1-nexus/nexus.py --json emu profiles
python fm1-nexus/nexus.py --json emu example sloop-wasm
# Las operaciones sobre archivos requieren un directorio autorizado explícito.
python fm1-nexus/nexus.py --workspace /ruta/autorizada emu plan request.json
python fm1-nexus/nexus.py --workspace /ruta/autorizada guide inspect guia.html
python fm1-nexus/nexus.py --workspace /ruta/autorizada audio inspect muestra.wav
# Solo recibos existentes, con pin independiente acreditado y sin arrancar el motor.
python fm1-nexus/nexus.py --workspace /ruta/autorizada emu verify request.json run --receipt-sha256 SHA256_DEL_RECIBO
python -B -m unittest discover -s fm1-nexus/tests -v
python -B -O -m unittest discover -s fm1-nexus/tests -v
```

El pin debe venir de un registro independiente y autorizado, no de recalcular el mismo recibo que se intenta autenticar. Un hash no es una firma. El código no instala software, no lanza motores y no usa red. Las entradas deben ser propias o expresamente autorizadas, en un espacio local de confianza. No entregar archivos privados a GitHub.

**Sin instalación de CLI-Anything, CLI-Hub, plugins, dependencias externas ni scripts de terceros.** Se adopta su metodología, no su instalador ni su código. El backend se carga de los bytes exactos del contrato y el verificador fijados; si cambian, BLOCKED hasta nueva auditoría.

## Arquitectura

```text
Agente humano/AI
  -> NEXUS: verbos fijos + esquema JSON
      -> Contrato #233 (profiles, example, plan)
      -> Verificador WASM de #233
      -> Inspección autónoma local HTML / WAV
  <- Salida estructurada con disposición y límites
```

La ruta WASM ejecuta el mismo relector llamado por `lab_dispatch.verify_receipt` cuando el contrato identifica un perfil WASM. NEXUS no expone `dispatch`, `trusted_lab`, motores, USB, firmware, MIDI a dispositivos, macros, shell ni cambios de Flash. No utiliza los adaptadores nativos ni anuncia permisos. El contrato de #233 sigue siendo la autoridad; no duplicamos sus validadores.

## Hoja de ruta propuesta (no autorizaciones)

- N1: esta candidata, planificación y relectura existentes. Auditoría independiente y aceptación de Dirección.
- N2: con autorización específica, conector de trabajos de solo lectura al servicio central E05 (consultar capacidades, estados, recibos). Nunca una ruta paralela de ejecución.
- N3: integración de producción documental tras validar una guía HTML real local, renderización aprobada y contrato de capturas. No modificar PRACTICE maestro.
- N4: adapters de contratos MUSIC ANALIZER y TRACK STUDIO: exactitud, exportaciones autorizadas, comprobación y cuarentena. No sustituir transcriptores.
- N5: integrar otros módulos admitidos según inventario y CHO v2. Android/Windows requieren pruebas propias.

No modificar main, engines, políticas, permisos, workflows, programación, ni registrar un destino CHO nuevo. La propuesta requiere revisión de Dirección y registro de alcance canónico según FM1-UNIVERSE-INTAKE. Base de PR: rama no fusionada de #233; no promocionar independientemente de su aceptación.

## Documentos y evidencias

- [Auditoría de CLI-Anything y contrato de seguridad](AUDIT.md).
- [Pruebas, limitaciones y resultados](TEST.md).
- [Descripción de interfaz para agentes](SKILL.md) (documentación, no instalada).
- [Evidencias](evidence/) con logs normal/-O, identidad Git de ocho archivos y SHA256SUMS.

