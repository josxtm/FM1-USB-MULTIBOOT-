# FM1 MUSIC ANALIZER — puesta en servicio experimental Windows

Fecha UTC: 2026-12-06. Auditoría 049; base `c6f7375`;
rama `feat/fm1-music-analizer-codexjav`. Producto RC2 sin cambios.
Código del paquete y pruebas: [`cb12cc3085f16a17fae6da536ee87ee3808a9297`](https://github.com/josxtm/FM1-USB-MULTIBOOT-/commit/cb12cc3085f16a17fae6da536ee87ee3808a9297).

## Hito 1 · Instalación

Lock Windows CPython 3.12 x64 con versiones y hashes por archivo. El perfil
CPU utiliza PyTorch 2.6.0 CPU; el perfil candidato `cu126` fija PyTorch
2.6.0 CUDA 12.6 y no instala CUDA Toolkit ni CUDA 13. No son entornos
intercambiables. Las cuatro revisiones fijadas de los pesos de Dettato
declaran Apache-2.0 en sus tarjetas fijadas ([principal](https://huggingface.co/kobimusic/dettato/tree/a0d1e354d282c4ed458b83b287065587979b053e),
[evidencia](https://huggingface.co/kobimusic/dettato-evidence/tree/5633f28ee330a48bc31bdd3f9f98bb1a71206141),
[agrupación](https://huggingface.co/kobimusic/dettato-grouper/tree/5a94cea2329f53228d7bcf1fd6a9f8d9778cc75b),
[percusión](https://huggingface.co/kobimusic/dettato-drums/tree/97801f2328e32e4c87b12586aa81121f62cacacb))
y sus ocho archivos se verifican contra el manifiesto.
La preparación descarga las dependencias a un payload local y la
instalación comprueba otra vez SHA-256, cierre de dependencias y pesos.

## Hito 2 · Puesta en marcha

[Manual en castellano](windows/LEEME.md) y cuatro BAT. El servicio original
se sirve por HTTPS en loopback, con token generado localmente y datos
privados bajo ACL NTFS. Certificado local de 90 días con identidad
`localhost`/127.0.0.1. No se toca firewall ni confianza del sistema.
LAN y renovación son operaciones explícitas. El manual incluye rollback.

## Hito 3 · Pruebas y entrega

- [CI Windows / Linux](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47697955510).
- Windows Server 2022 x64: PASS. Instalación desde carpeta vacía sin índice, UI original por HTTPS, token obligatorio, inferencia real Dettato CPU sobre WAV sintético y exportaciones JSON, CSV, MIDI e informe. Parada confirmada sin socket en escucha y resultado persistente tras reinicio.
- Linux: 147 pruebas pasadas y cuatro omitidas localmente en un checkout
  equivalente; CI Linux también PASS.
- [Artefacto publicado: ZIP y manifiesto SHA-256](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47697955510/artifacts/16007649410).
- SHA-256 del ZIP reconstruido y verificado localmente:
  `245d7576bbc6631653e8eabe1707c7990e4edceff3c016bf2db0d5b6d44a0289`.
  El ZIP contiene código y documentación, no ruedas, pesos, audio ni estado
  de usuario. Los prerrequisitos Windows no se redistribuyen.

Incidencias conservadas: en
[47697550599](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47697550599)
y [47697622504](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47697622504),
`pip check` indicó `tqdm 4.70.1 requires colorama, which is not installed`.
Se fijó `colorama==0.4.6`. Durante la revisión se incluyó también el esquema
de eventos que usa el verificador de exportaciones. En
[47697728044](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47697728044)
pasaron instalación, arranque e inferencia; el sondeo TCP de parada acabó
en `TimeoutError: timed out`. La prueba ahora consulta el estado de escucha
local y comprueba que las exportaciones siguen disponibles al reiniciar.

**Pendiente:** instalación en Windows cliente desde un sistema sin
prerrequisitos, verificación offline con la interfaz WAN desconectada,
HTTPS LAN con tablet y ejecución real en GTX 1060. La prueba CI usa runner
Windows Server 2022, entorno Python nuevo, dependencias locales y proxies
inválidos tras la preparación, no una prueba física del MSI. La GTX 1060
no se declara validada; no se instala CUDA 13. No se fusionó la PR #119.
