# Plan y resultados · NEXUS-001

## Protocolo

Reutilizar exactamente los archivos de #233, comprobar identidad Git y comparar las salidas de la nueva CLI con la entrada real existente. No repetir baterías históricas de emulación. Fijar datos sintéticos, no usar firmware o audio original. Las pruebas ejercitan la frontera mediante subprocess de Python como usuario local; no ejecutan motores.

- Inventario, ejemplos y planes: igualdad JSON contra el CLI canónico para los nueve perfiles.
- Recibos: fixture sintético LCD, tanto HOST_WASM como FULL_SYSTEM_WASM, cotejo exacto con `lab_dispatch.py --verify-only`. Relectura no modifica tamaños, mtime ni hashes de los archivos del workspace.
- Negativos: perfil desconocido, duración fuera de cuota, JSON duplicado/no finito/exceso de bytes, modo nativo bloqueado, comando de ejecución no admitido, pin obligatorio/incorrecto, artefacto alterado, rutas fuera de workspace, enlaces, FIFO, backend cambiado; error estructurado.
- Inspección de guía: HTML sintético con leyenda, imagen inline y referencia externa; ninguna ejecución o acceso a la referencia. HTML incompleto rechazado.
- WAV: fixture diagnóstico de silencio, no música; duración racional exacta, read-only y rechazo del contenido truncado.

## Resultados del ejecutor local

- Python 3.12.16, Linux x86_64.
- 26/26 pruebas normal y 26/26 -O (misma batería, no 52 grupos diferentes).
- Subcontroles: 9/9 perfiles, 9/9 ejemplos y 9/9 planes exactos; 2/2 equivalencias de recibos LCD sintéticos con dispatcher central real. No hay captura nueva ni autenticidad probada.
- Identidad Git: 8/8 archivos de base reobtenidos, rehash byte a byte; conservar los archivos de producto originales.
- Logs `tests-normal.log`, `tests-optimized.log`, `upstream.json`, `SHA256SUMS`.

## No ejecutado / bloqueado

Motor real, firmware, audio original, hardware, integración E05, endpoints externos, Windows, Android, validación de guías con navegador/visores, acceso a archivos privados, certificación de multiusuario y native receipt verify: NOT_EXECUTED o BLOCKED según contrato. GitHub CI no activado. El gate de revisión de Dirección permanece pendiente.

