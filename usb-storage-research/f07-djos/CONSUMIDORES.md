# Matriz de consumidores F07

Los IDs son del registro vigente; «candidato» no significa integrado. No se asigna capacidad de ejecución por aparecer en esta tabla.

| Módulo / receptor | Uso | Estado y límites |
|---|---|---|
| Emulator/QA (`emulator-qa`) | Dueño de la admisión del ejecutor y reporte sintético | Adaptación candidata; reutiliza dispatcher/relector cuando exista perfil MSC autorizado. F03/F04 son evidencia, no una API desplegada. |
| ANALIZER (`analyzer`) | Diagnóstico RO de inventario, compatibilidad por versión y referencias de pruebas | Consumidor candidato de metadatos/recibos verificados; RX ONLY. Sin conexión física, persistencia ni autorización RW. |
| MULTIBOOT (`multiboot`) | Preflight de compatibilidad y referencia de imágenes sintéticas | Interfaz futura F06; no selección automática, instalación, arranque ni escritura de tarjetas. |
| KB / Knowledge Radar (`kb`, `knowledge-radar`, `knowledge`, `radar`) | Documentación versionada de capacidades observadas y evidencia | Solo datos; `targets` explícitos según CONTRACT v2, sin añadir destinos CHO. Datos no confirmados quedan `pending` o `blocked`; no se publica ningún lote en esta misión. |
| PRACTICE (`practice`), CONNECTION LAB (`connection-lab`) | Explicación offline y ejemplos sintéticos | Candidatos documentales; sin control, maestro privado ni capturas físicas. |
| SCREEN (`screen`), LINK (`link`), USB AUDIO LAB | Referencias de diagnóstico, sin consumo de bloques | Contratos de LCD, MIDI y USB Audio distintos de MSC; ninguna nueva dependencia de ejecución. |
| MUSIC ANALIZER (`music-analyzer`), ARTIST LAB, TRACK STUDIO | Eventual consumo de audio ya autorizado por su contrato actual | No originan solicitudes MSC; exportar PCM/WAV no forma parte del envelope F07. |
| APK BRIDGE (`apk-bridge`), WIFI (`wifi`), Zero W (`zero`), SYNOPTIK (`synoptik`) | Sin uso MSC acreditado | No adoptar por similitud de transporte. |
| Firmware Lab (`firmware-lab`), AUTO PATCH (`auto-patch`) | Consulta documental de identidad y procedencia | No descarga, instala ni habilita firmware original. |
| CHOA/CHOCOR, Synchronizer, Agenda y visores | Dictamen, dependencias, estado sanitizado | Solo coordinación existente; sin permisos, nuevas tareas o reactivaciones. |
| Manager (`manager`) y restantes módulos sin interfaz MSC demostrada | Ninguno | Manager mantiene su exclusión; los módulos no enumerados quedan sin destino de ejecución. |

**Avisos por #263 únicamente (sin ACK atribuido):** CODEXJAV: al publicar F05, especificar matriz de admisión original, versión, perfil y verificaciones disponibles, sin promoverlo en F07. DOTJAV: al publicar F06, separar boot/transporte de MSC, publicar estados y restricciones. Emulator/QA y ANALIZER: revisar contrato y discrepancias de pines/identidad/recibos antes de una futura integración; no se solicita ejecución. CHOA: revisión independiente sobre SHA exacto; CHOCOR: dependencias pendientes, sin reactivar nodos. No se han transmitido avisos individuales.
