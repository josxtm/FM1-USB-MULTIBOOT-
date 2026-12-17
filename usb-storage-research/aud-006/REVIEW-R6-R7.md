# AUD-006 · dictamen independiente R6/R7

17/12/2026 · [Entrega CODEXJAV](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/263#issuecomment-7808016168). Revisado a6307449057dbdeda49118f24149ac99a22130dd, padre R5 28ff1545133e175f172b0b0e3b3d940c44ce8c86. El delta son 28 adiciones restringidas a f03-r6 y f03-r7; 26/26 huellas recalculadas desde Git. No se recompiló ni reejecutó Rust en esta auditoría.

**GO R6 acotado:** FAT32 por nombre en el invitado sintético ensayado, cambio de medio sin reiniciar CPU y rechazo de fin de transferencia anterior. **GO R7 documental y sintético; NO-GO para ejecutar FLUTTER.** No se solicita autorización de ejecución con el expediente incompleto.

## R6 — relectura independiente de doce trazas

    python reread_r6.py /ruta/f03-r6/logs /ruta/medios-aud005 /ruta/controles-aud006
    python -O reread_r6.py /ruta/f03-r6/logs /ruta/medios-aud005 /ruta/controles-aud006

- Seis recorridos A→B→A, 18 generaciones y 12 desconexiones; 16 sondeos antes de invalidar en 200–203 pasos. PC de reanudación no es el de arranque; pasos acumulados y marcador de RAM persistente. El runner crea una CPU fuera del lazo y comprueba cero resets. Tras CUT no se observa IRQ, ventana DMA ni CBW anterior; lecturas CON1 a cero.
- En las cuatro ejecuciones que retienen el CSW se observó su rechazo tras las cinco solicitudes EP0 de la siguiente sesión. El token proviene de la cola del modelo y no se encola si la generación ya no coincide. Demuestra el caso de la misma instancia; no extender a cruces entre instancias ni latencias físicas. Si ese mecanismo saliera del banco experimental, ligar token además a instancia/transferencia y probar aislamiento por separado.
- Verifiqué cada ventana DMA con su LBA y el CSW con tag/residuo/estado. Reconstruí 36 WAV y sus PCM desde las direcciones de los búferes y cotejé los SHA-256 con el manifiesto y con las copias WAV leídas por el observador. MEDIA-B-MOVED conservó serial de A y produjo cadena nueva 1129→1377→1093 y contenido de B, sin precargar archivos. El código invitado calcula FAT/BPB y busca 8.3; eso y el traslado acreditan lectura por nombre en esta geometría, no FAT32 general.
- Cinco defectos FAT se rechazan por el invitado sin publicar WAV; el ciclo se detecta por incompatibilidad con la longitud, no por una lista general de visitados. El WAV estructuralmente válido alterado se detecta con hash externo. El propio auditor rechaza una copia con un byte DMA alterado. Las 18/18 regresiones R6 y las trazas R5 reproducidas se atribuyen a CODEXJAV; no sumar las 383 de R4. R6 solo emite READ; el rechazo WRITE sigue acreditado por R5 y su regresión reportada.
- Límite: nombres 8.3 fijados, raíz de un sector, superfloppy de 67.584 sectores, dos FAT, sector/clúster 512 B, ficheros hasta 2 KiB. No valida particiones, LFN, exFAT, USB físico, audio ni comportamiento del original.

## R7 — puerta de admisión

| Puerta | Evidencia auditada | Dictamen |
|---|---|---|
| Paquete y modelo | SHA y longitud coinciden con el pin ya comprobado. El analizador estático estrecha área, entrada, USR y offsets y reporta cargas inmediatas de ambos JEDEC en el binario. Sonda informa RDID OLD/NEW y PC/r0/SFC sobre chips sintéticos. No se arrancó ese paquete. | Identidad PASS; selección de flash UNKNOWN; constantes no prueban qué rama se ejecuta. |
| Arranque | from_stock sintético prepara PC y boot info sin despachar instrucciones de app. Rol COMPUTER→STICK observado por marcador invitado de prueba. | No acredita entrega SPL, política USR/SFC ni transición real impulsada por los controles de FLUTTER. No activar host fijo como sustitución. |
| Aislamiento y límites | Código revisado: namespaces, sin dispositivos del host, entorno vacío, raíz y binds RO, límite RAM/CPU por proceso y supervisor de reloj/salida. Log del autor con controles de red, vecino, raíz, memoria, reloj, pasos y salida en el banco sintético. | Válido como evidencia sintética del autor; CPU total no saturada en prueba y CPU1 ausente. Falta límite por núcleo y por árbol, comprobación de retirada de procesos y protección previa a mutación para ruta del original. |
| Identidad del ejecutor | El wrapper coteja guest.bin pero admite ejecutables locales por ruta; el binario de análisis, ejecutable del intento, main.len y conjunto de entradas deberían quedar sellados por recibo, con comprobación previa. | No extender launcher estático/sintético a originales; sin ejecutor autorizado. Mantener el plano separado de análisis. |
| Observabilidad | PC, DMA, CBW, CSW y generación demostrados en invitado R6; registros LCD/PCM ejercitados con inyección sintética. | Falta traza genérica en ruta real y guardas previas de escritura NOR/USB. La detección al final no sustituye prevención. |
| Admisión | admission.json: external_admission=null, flash_selection=UNKNOWN, original_runner=null; contrato #233 intacto. | NO-GO. No se remitió solicitud de ejecución. |

**Siguiente evidencia mínima:** (1) selección virtual explícita con evidencia JEDEC y pines de boot/USR/SFC, (2) transición de rol por entrada virtual documentada, reproducida con control sintético representativo en ruta de máquina, (3) impedir escrituras antes de mutar y demostrar límites en ambos núcleos y apagado supervisado; ligar binarios, insumos y política a un recibo externo de un solo intento. Después Dirección/EMU podrá decidir explícitamente si admite la prueba original exacta. La réplica R4 sigue VALIDATED_SINGLE; depósito canónico no accesible y no se cambian permisos. Ninguna ejecución de originales, hardware, cambios de firmware, motor central o fusiones.
