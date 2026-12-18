# AUD-008 · F04-R8 · Contraste independiente DOTJAV

**GO para continuar en laboratorio sintético de un único escritor con el validador del fixture. NO-GO para promoción o integración central.** Candidato exacto `5707713a7ebcdacd1b6c8ee308e318042e2a5437`; transferencia de fuentes confirmada en [SYNC-010](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/263#issuecomment-7854013367). Los 11 Python publicados (27.351 bytes) coinciden con el manifiesto esperado SHA-256 `ed53d960fefad5bf45ee1ee9fc04dddf817eb7f602f39996caf47f4a65be30ed`. No se recuperó ni cotejó por separado el contenedor ZIP original.

## Resultados

- Python 3.12.16: **42/42** en normal y **42/42** en optimizado; es la misma batería del candidato, reejecutada. Se comprobó nivel 0/0 y 1/1 en padre/hijo mediante herencia de PYTHONOPTIMIZE=1.
- Matriz independiente con archivos sintéticos AUD-005 pines A/B y AUD-008 W01–W13: **10 PASS, 3 PARCIAL** en ambos modos; salida idéntica (ver `result.json`). Vista A intacta antes de publicación; aguarda los 14 CSW provisionales. Solo el supervisor publica C. C completa por SHA y por lectura de FAT/FSInfo, cadena, WAV y PCM; nuevos procesos para releer. A `830a69797ca8929187e444267821e115ba38144e046a0a70321789c7759ce707`, C `a7cc87449cb00b64efb33513e7ac643978d0c18d2b7b27ac99b18e27b803a495`.
- W03/W04: el validador **aportado por AUD-008**, no un FAT validator incluido en R8, detiene espejos incompletos, dos FSInfo igualmente incorrectos y tamaño incoherente con la cadena. No acredita FAT32 general.
- W05: se leyó A exclusivamente en modo binario RO y se suministró al código como bytes inmutables, no un descriptor. B de igual capacidad se rechaza por identidad. No se montaron imágenes ni se usaron dispositivos.
- W08/W09: terminación real del proceso escritor con archivos normales de este host. Al cortar antes de publicar, recupera A; tras el reemplazo del marcador recuperó C, incluso antes de sincronizar el directorio, sin inferir persistencia ante caída del sistema o pérdida de alimentación. Tras publicación no se revierte al perder el recibo de cliente.
- W10: cola no confirmada se descarta; pérdida/corrupción parcial del prefijo o marcador se rechazan. No hay un ancla externa que demuestre frescura de una generación completa.
- W11: 31/32 sectores en staging, 33 aborta. Un grupo de 14 sectores produce 7.840 B de log; máximo alcanzado 1.048.320 B con registros de un sector, luego se rechaza el siguiente antes de crecer. El tope de journal es 1 MiB; el de staging cuenta sectores distintos, no órdenes/reescrituras ni tiempo acumulado. RSS pico observado de la batería completa 124.920/128.824 KiB (normal/-O), medición de proceso, no cuota efectiva. El código construye una vista completa adicional al validar.
- W12: ENOSPC inyectado al abrir el append y al abrir el temporal del marcador, luego recuperación A y sin confirmación. No se ensayó cuota real ni fallo físico durante una escritura.
- W13: por defecto deshabilitado y ocupado dentro del mismo Supervisor; no hay exclusión acreditada entre procesos sobre el journal. No promover a multiusuario ni inferir integración central.

## Reproducción

En una carpeta de auditoría, colocar los 11 Python y su manifiesto en `aud008-r8-exact/` desde el SHA del candidato. Colocar el fixture y lector independiente del [AUD-008 original](https://github.com/josxtm/FM1-USB-MULTIBOOT-/tree/e46f78ace14a4c7123be35bfe07dd9605f01edb2/usb-storage-research/aud-008) en `aud008/` y regenerar sus imágenes de referencia en `aud008/refs/` según su README. Colocar `audit_w.py` en la carpeta hermana `aud008-delta/`. No se necesita un emulador.

1. Desde `aud008-r8-exact/`: `sha256sum -c SHA256SUMS`; `env -u PYTHONOPTIMIZE python -m unittest discover` y `PYTHONOPTIMIZE=1 python -O -m unittest discover`.
2. Desde la carpeta padre: `env -u PYTHONOPTIMIZE python aud008-delta/audit_w.py` y `PYTHONOPTIMIZE=1 python -O aud008-delta/audit_w.py`; comparar salidas con `result.json`.

Requisitos antes de otra fase: validar cuotas efectivas/agotamiento real y exclusión externa de escritor, definir recibo durable de transacción/revisión independiente del CSW, y probar el camino BOT nativo bajo un perfil nuevo explícito; no convertir F03 en fallback de escritura. Sin ejecución de originales, cambios centrales, hardware o fusión. F05 sigue separado.
