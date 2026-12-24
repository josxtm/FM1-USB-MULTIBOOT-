# FM1 NEXUS v1.0-pre2 — empaquetado y autodiagnóstico local

24/12/2026 UTC · DOTJAV · complemento V1-01/V1-08, no aprobación de A00–A09.
Base pre1 [#283](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/283) exacta
bde553f3fe0e8415e7a39a6de4917d30dec14802. N1–N5 y pre1 conservados.

## Novedad
Una entrada fija única candidata (`nexus_v1.py`) conserva los cinco grupos
originales y añade `envelope` y `doctor`. Cada grupo llama únicamente al CLI
local revisado; no permite shell, comandos externos dinámicos, instalación,
servicios vivos, transmisión, hardware ni firmware. El envoltorio pre1 no
promociona evidencia ni admite operaciones.

El autodiagnóstico `doctor` contrasta DISTRIBUTION.json con una huella SHA-256
obtenida por una referencia externa independiente (no recalcular la misma
copia para fingir autenticidad). Requiere el conjunto mínimo de archivos
necesarios, lista de entradas acotada, nombres relativos y normalizados,
sin duplicados, archivos ocultos, enlaces o datos fuera del directorio autorizado,
2 MiB por archivo, 32 MiB/256 entradas totales. Usa el lector local de N1 y
comprueba longitud y SHA-256 de los bytes. No ejecuta archivos de la
distribución; solo detecta si Node existe, no valida su operación.
PACKAGE_CONTENT_MATCHED acredita las entradas **declaradas** en el manifiesto,
no archivos extras del directorio ni firma, autentificación o producción.
Un manifiesto diferente queda BLOCKED; archivo faltante/alterado PACKAGE_MISMATCH;
forma o campos inválidos REJECTED. La creación del ZIP sí verifica su
inventario de miembros exacto y CRC.

La huella es integridad, no autenticidad. No instalar archivos procedentes de
orígenes no autorizados. No confundir el autodiagnóstico con una auditoría
independiente o tecnología de aislamiento multiusuario.

## Instalación offline y rollback
Descomprimir el ZIP de reproducción en un directorio nuevo local de confianza.
No escribir ni sobrescribir una instalación previa. Python 3.12 en Linux
probado; Node 24 para timing, jsonschema 4.26.0 **solo QA**. No configurar
servicios, credenciales ni red; no realizar instalación global.

~~~sh
python -B fm1-nexus/v1/pre2/nexus_v1.py info
python -B fm1-nexus/v1/pre2/nexus_v1.py doctor --package-root . --manifest-sha256 SHA256_DEL_MANIFIESTO_PUBLICADO
python -B fm1-nexus/v1/pre2/nexus_v1.py core emu profiles
python -B fm1-nexus/v1/pre2/nexus_v1.py history --workspace fixtures/history requests public-request-results.json
python -B fm1-nexus/v1/pre2/nexus_v1.py guide --workspace fixtures/guide html template.html
python -B fm1-nexus/v1/pre2/nexus_v1.py timing --workspace fm1-nexus/n4/evidence --sources fixtures/timing scalar-fixture.json
python -B fm1-nexus/v1/pre2/nexus_v1.py catalog --workspace fixtures/catalog summary
python -B fm1-nexus/v1/pre2/nexus_v1.py envelope --workspace inputs core.json
~~~

El paquete conserva fuentes públicas fijadas para reproducción de contratos;
no trae motores ejecutables, firmware, música, datos privados, credenciales
o pesos. El archivo publicable de código es la PR; distribución privada
solo para uso autorizado del propietario. Para rollback, no usar pre2 y
volver al directorio de 0.5.0-dev/pre1 preservado; no se instala daemon,
modifica otro producto ni escribe configuración del sistema.

## Pruebas y estado
20 nuevos controles diferenciales: integridad, manifiesto alterado, pin falso,
versión desconocida, entradas obligatorias, archivo ausente/alterado, colisión,
ruta inválida, enlace, presupuesto, grupos fijos, siete rutas y no modificación.
Logs normal/-O. Reproducción del paquete final limpio en evidencia posterior,
sin autorreferenciar el SHA en su propio manifiesto. El banco anterior
N1–N5 y pre1 se conserva. Ver resultado CLEAN-PACKAGE.md para números
comprobados y huella final de distribución.

## Límite
La revisión independiente de Dirección, E05 oficial, navegador cualificado,
custodia canónica y MA/TS no se han desbloqueado en la consulta previa.
Este delta trabaja sobre empaquetado y diagnóstico local, no crea adaptadores
de módulos ajenos ni habilita las fases dependientes.
