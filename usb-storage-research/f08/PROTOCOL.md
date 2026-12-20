# F08 — Protocolo físico / PREPARATION_ONLY
Base: cierre #263 comentario 7891088358. F00–F07 no se reabren.
## Puertas
1. Registrar unidad, revisión, firmware instalado y evidencia JEDEC por método no destructivo ya admitido. UNKNOWN no habilita escritura. No inferir perfil por fecha.
2. Confirmar documentación del firmware instalado para MSC host y alimentación OTG exacta; no conectar fuentes incompatibles ni asumir VBUS. Sin firmware compatible, detener.
3. Identificar respaldo existente por unidad, verificar hash y procedimiento de retorno documentado; no entrar en modo descarga ni instalar herramientas en el equipo sin autorización separada.
4. Medio de prueba independiente FAT32, WAV PCM16 mono sintético, manifiesto SHA256; excluir datos personales. Preparación fuera del FM1. No usar discos reales de trabajo.
5. Solo tras GO específico: conexión conforme a fabricante, observar detección y lectura por UI existente. No seleccionar STICK + TEST, REC, SAVE ni operaciones que escriban; si no existe ruta RO acreditada, detener antes de conectar. No asumir que un pendrive normal impide escritura.
6. Registrar detección, reproducción, errores, desconexión según procedimiento del fabricante y retorno al funcionamiento previo. Playback no acredita hash completo leído ni causalidad DMA. Verificar medio antes/después fuera del FM1; una diferencia invalida RO.
7. Parar ante calentamiento, reinicio, alimentación anómala, perfil contradictorio, intento de escritura o pérdida de control. No improvisar rescate ni repetir. Recuperación física y flasheo requieren autorización separada.
8. Informe por capacidad PASS/FAIL/NOT_EXECUTED con identidad, condiciones, evidencia, límites y retorno. No generalizar a otras unidades.
## Estado
Todas las pruebas físicas NOT_EXECUTED. F08 PREPARATION_ONLY / NO_GO_PHYSICAL. Pendientes: unidad disponible, firmware exacto, accesorio OTG y alimentación, respaldo y plan de rescate contrastado, autorización explícita. No modifica main ni activa consumidores.
