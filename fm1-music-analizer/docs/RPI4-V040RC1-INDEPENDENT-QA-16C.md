# RPi 4 v0.4.0-RC1 · Auditoría independiente 16C

**5 diciembre 2026 UTC. PASS de integridad; QA local de ejecución con una prueba intermitente. No certifica Raspberry Pi 4 física, Android, LAN ni seguridad.** Rama Codex y PR #119 sin cambios. Candidata experimental, sin selección automática ni maestro privado.

## Artefacto y reproducción

- [RC1 publicada, artefacto 15948655559](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47557035809/artifacts/15948655559), [job de empaquetado](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47557035809/job/145789551402). Runner de publicación `25c2abf`, snapshot interno `49a0999b60e0a62cc9d5e53e821b9319bc398840`. SHA-256 del contenedor Actions `666454116c97252c5968fac8e156ad8fad0a9ef0fdb4d2242e99467d5008c1c7` según metadata, no se confunde con ZIP interior.
- Reconstrucción independiente del interior desde tarball público fijado, SHA tarball `dd85f61dda5753dfc1527c5d758529e0119f5d3db81ea2a5073f7a603bd3170d`. Se cotejaron dos reconstrucciones (una independiente en memoria y la otra con empaquetador del snapshot y lista de archivos obtenida del tarball). Mismo ZIP de **350.059 bytes, 139 entradas más manifiesto**, SHA-256 interior exacto **`715ead07bad31670332c0c1284b30db7b3c737a912be38bceaac61a55dd13c4f`**. CRC, nombres, tamaños y SHA de todas las entradas verificados. No se modificó ni se descargó el contenedor externo de Actions para este cotejo. Sin pesos, wheels ni maestro.

## QA del ZIP reconstruido

CI del empaquetado y [head de Codex `0a2c05d`](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47557217158/job/145790096468): 122 aprobadas, 1 omitida. [Head posterior `2a13019`](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47557336277) también en verde, solo cambia documentación desde `0a2c05d`; sigue en borrador. Solo lectura.

En extracción local verificada x86-64/Python 3.12.16 con dependencias preexistentes y `FM1_REQUIRE_QA_DEPS=1`, tres repeticiones de las 123 pruebas de paquete:
- 2 corridas con 121 aprobadas, 1 omitida y 1 error; 1 con 122 aprobadas, 1 omitida.
- En ambas falló únicamente `test_worker_stops_when_parent_process_exits`: `ProcessLookupError: [Errno 3] No such process` al leer `/proc/<pid>/stat`. La prueba ya acepta desaparición del proceso como `FileNotFoundError`; observarlo como ESRCH es consistente con que desaparece durante la lectura. No se observó que el trabajador sobreviviera al límite. La prueba aislada da 6 PASS y 4 errores ESRCH en 10 intentos; no es prueba de fallo del servicio.
- En una copia descartable, tratar también `ProcessLookupError` como ausencia produjo 10/10 PASS aisladas. Sin tocar código de producción. La primera pasada completa de esa copia sin reseñar el manifiesto rechazó correctamente la alteración de integridad; al actualizar **solo el manifiesto local del ensayo** para probar el observador, 122 PASS y 1 omitida. No es el ZIP publicado ni un parche publicado.
- SHA de logs íntegros, antes de modificar la copia: ejecuciones 1/2/3 `01b7a49a20541de1f8f7063ea8801afe0f31ae4e0043ee6b2477955c51000dab`, `da2fa28c5cb85bf9b4719cae7f1085ab149aae4c64b3a15907feeb22413d2e79`, `4d7de361e3a19c0d5dfeec2815f8ecd9cf5b10fe4c8f3506972e34214b03747d`. SHA del test original `deaab0dd2bbe44a21aeb3d3217ac89a6bd16c775ca7614067d19e0a13f8d26ef`. Siguiente acción para ingeniería: robustecer **el test**, manteniendo la aserción de vida más allá del tiempo previsto; repetir en CI y Pi física cuando corresponda.

## ARM64 y límites

[Último ensayo dual offline 47556870247](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47556870247/job/145789040278), `efa36e7`, SUCCESS en ARM64 genérico: preparación previa con red, instalación/inferencia en contenedor sin red exterior y límite de análisis de 2,5 GiB y swap igual. Dettato pasa `pip check`; Basic Pitch es la ruta ONNX parcial y TensorFlow sigue ausente. El [primer dual 47556576001](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47556576001) registra BP→Dettato→BP, 1 nota por caso y 0 cuarentenas, memoria de contenedor alcanza el límite y OOM observado 0, según [QA-REPORT](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/0a2c05d39c47112578dc0c4ec6f226a35501e94b/fm1-music-analizer/hybrid/QA-REPORT.md). No atribuir pico agregado a un motor; tampoco sustituye RSS o prueba física.

Pendiente: RPi OS Lite y Pi 4 propias, Android físico, TLS LAN, puesta en servicio/actualización systemd y paridad musical de reserva. No instalar nada durante esta auditoría. Rollback: no se hizo despliegue. `confidence:null/BLOCKED_FOR_SELECTION`.
