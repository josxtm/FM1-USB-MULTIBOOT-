# EMU-SVC-001 / E02 — relevo Dirección
14/12/2026. CODEXJOS interrumpido por cuota (captura del propietario), sin entrega E02 localizada. Candidato apilado sobre DOTJAV #236, b3b848448be9ff0aee430dd5fd8628ce6eefa03d; no toca motor, cola E01 ni admisión E03. E04 de DOTJOS dce6291178f176fe06b2839a28ea99434446d aporta custodia, pero declara BLOCKED_HOST.

## Entrega
execution_worker.py conecta claim con autorización vigente, identidad canónica, preflight obligatorio, entradas locales solo lectura por SHA, despacho en raíz nueva, relectura en proceso distinto y referencia del recibo fuera de la raíz de captura. Ruta WASM con unshare -Urn y pin externo de relectura (pin local de este intento, no firma). Ruta nativa conserva sandbox del dispatcher. Las salidas se procesan desde ficheros temporales privados, con límite de lectura. Revocación/caducidad o entrada ausente/corrupta bloquea; resultado negativo explícito no se promociona. Si hay excepción, timeout o incertidumbre en relectura, el claim permanece running para recuperación supervisada, nunca reintento automático. No hay listener, daemon, credencial ni automatización.

## Prueba local propia
Python 3.13.5 Linux x86_64. 13/13 normal y 13/13 -O (misma suite): ocho unitarias y cinco de integración con SQLite E01 exacto y subprocess de fixture sintético. Se comprueba duplicado, dos consumidores/guiones distintos, preflight denegado, input corrupto, relectura incorrecta sin replay, autorización y pin. No se ejecutó el motor FM1 ni se invocó aislamiento WASM real en E02. Los recibos de fixture se crearon solo en raíces temporales locales y no constituyen evidencia funcional.

```sh
python -B -m unittest -q test_execution_worker test_execution_worker_process
python -O -B -m unittest -q test_execution_worker test_execution_worker_process
```
SHA256:
- execution_worker.py 75922aeb7e9c59ebec9ff4609219493679a99ff2a04b3621c9d73db59bfb43b8
- test_execution_worker.py aed19863309871566ff16c5aa9cb17d1c984716e9cbbb3de824b4d58454537d8
- test_execution_worker_process.py 7b8a9a11e3aba0ead34c9b19373975334e976cfb6e406beaec4c94e279582514
Los cuatro blobs (incluida cola E01) cotejados con los ensayados.

## Puertas E05/E06
El entorno de Dirección carece de Bubblewrap, Node 22.16.0 y no resolvió github.com. No hay originales binarios locales. E04 recuperó seis originales en otro worker, y los snapshots, pero no acredita host durable apto, ni todas las entradas de los nueve perfiles. E03 autentica localmente por UID; no acredita identidad de hilos remotos. E02 es adaptador interno, no servicio. Sus callbacks authorize y preflight deben ser implementados por composición de confianza con aprobación exacta, revocación, reloj fiable, checkout íntegro inmutable y raíces privadas. Exigir supervisor/cgroup y cuota agregada de almacenamiento (incluidos spools), limpieza de descendientes, política de auditoría durable, sincronización entre cola y auditoría, canal remoto autenticado y publicación separada autorizada. No sustituir estas puertas por un booleano de fixture. No activar servicio ni ejecutar por PR pública. Aceptación real requiere dos consumidores, dos peticiones nuevas, reinicio, revocación y entrega/acuse, con firmware ejecutado bajo sandbox.

Estado: E02 CANDIDATE_SYNTHETIC_PASS / REAL_RUN_PENDING; E03 AGENT_EVIDENCE / REMOTE_PENDING; E04 PARTIAL / BLOCKED_HOST; E05/E06 BLOCKED_HOST. Mantener LAB_VALIDATED / UNIVERSAL_ACCESS_PENDING. No fusionar por este relevo; revisar y consolidar #233/#235/#236 y custodia E04 cuando corresponda. Ningún gasto ni cambio de permisos.