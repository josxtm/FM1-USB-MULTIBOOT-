# AUD-005 · Dictamen independiente de la entrega F03-R5

17/12/2026 · [Entrega CODEXJAV](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/263#issuecomment-7807588279), SHA 28ff1545133e175f172b0b0e3b3d940c44ce8c86; padre F03-R4 a23986f2727b428504751384429cce5d7e99b015. Delta publicado: 14 adiciones en f03-r5, no modificaciones centrales. Se verificaron 13/13 SHA-256 de su manifiesto en el objeto Git descargado. Trazas descomprimidas: IRQ e95a7269f3780d9640329d8ff8c13b1357c9a993f2cbd2339cca13a2146ae8d9; sondeo 2bed005ee326c2ddbc36db6bccc0a84446fdcd72a4c5e1f5dc09fcc2b4df32c0. No se recompiló ni reejecutó Rust en esta auditoría; las pruebas nativas se atribuyen al autor.

**GO acotado: transporte de sectores por CPU sintética, modelo USB Host de solo lectura y continuación aislada con AUD-005. NO-GO: admisión F03-R5 de originales, lectura FAT por el invitado, hotplug integrado, hardware, escritura, fusión.**

| Criterio AUD-005 | Dictamen |
|---|---|
| A05-01 Enumeración | PASS sintético. Releídos SETUP de ocho solicitudes (enumeración y recuperación), interfaz 08/06/50, endpoint remoto bulk 01/81. Recepción local EP2, no endpoint remoto 82; 92 solicitudes EP2 por sesión en ambos modos. |
| A05-02 Lectura | PASS para sectores prefijados. Reconstruí directamente de RX_WINDOW limitado por RXCOUNT nueve sectores distintos y diez READ aceptados por sesión, más uno fuera de rango con CSW 1/residuo 512. Recuperé BPB, FAT y raíz, y reconstruí ambos WAV desde las cadenas observadas, sin usar los binarios RAM del autor ni grabar discos. Verifiqué 12/12 hashes WAV y 12/12 PCM a través de seis sesiones (cuatro hashes distintos de cada tipo). FAT por ruta en CPU y reproducción: NOT_EXECUTED. |
| A05-03 Desconexión | PARCIAL. Corte solo a nivel de unidad con cola fabricada, en 0/3/8 paquetes; revisión de código comprueba que la cola anterior no termina y que se limpian puntero/IRQ. No hay corte durante una operación CPU ni timeout de esa llamada. |
| A05-04 Reconexión | PARCIAL. A→B→A con dos hashes distintos e iguales capacidades; el SoC se reutiliza con nueva CPU y nueva enumeración. No hay continuidad de la misma CPU ni rechazo de un manejador de archivo antiguo; no extender a hotplug. |
| A05-05 No escritura | PASS de la guarda sintética para el caso observado. WRITE(10) rechazado en CBW, STALL y RXCOUNT 0; no se transfiere payload. Reset BOT y lectura posterior con datos iguales. Comparación de medio interno intacto se observa en el código y se atribuye al autor; la traza contiene cero bytes válidos para WRITE. No hay CSW nuevo ni sense específico; no certificar compatibilidad BOT completa. |
| A05-06 IRQ/sondeo | PASS sintético en el subconjunto: 105 IRQ USB9 por sesión con vector 0200a000 y 0 por sondeo, con la misma recuperación de contenido. ISR/RTI y SOF se limitan al modelo. Cotejo de log: 17/17 seleccionadas, 159 filtradas, EP1 R4 byte a byte según autor; las 383 de R4 no son una regresión completa R5. |

La prueba independiente lee los gzip publicados y el manifiesto de AUD-005. No ejecuta binarios ni interpreta firmware:

    python audit_trace.py fixtures.json /ruta/f03-r5/logs

Se verificó además el rechazo de una copia de traza con firma CBW alterada. Resultados: trace-audit.txt.

**Preflight FLUTTER:** perfil y manifiesto coinciden en el SHA de 915.844 B, pin de motor, fixture y estado BLOCKED_PROFILE / NOT_EXECUTED. El preflight de estructura FWSC y marcado FM-1_827000200 constan en la evidencia de CODEXJAV; no equivalen a arranque, firma ni equivalencia fuente/binario. UNKNOWN sigue deteniendo; los límites e aislamiento están propuestos, no demostrados. SAMPLA no está en este candidato. No ejecutar ninguno hasta expediente y admisión específicos. Próxima evidencia para ampliar GO sintético: corte y cambio de generación mientras la misma CPU tiene una petición en curso, fallo acotado del manejador previo, remonte y hashes B correctos. En paralelo, redactar selección flash/ruta de arranque justificadas y controles de aislamiento efectivos para revisión de Dirección/EMU; no probar variantes por tanteo.

El respaldo F03-R4 sigue VALIDATED_SINGLE; réplica exacta reverificada en la entrega inicial de AUD-005. No se amplían permisos, no se hace copia alternativa ni se modifica el motor.
