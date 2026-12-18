# AUD-008 · USB-STORAGE-DJAV-005 | F04 WRITE LAB
Fecha: 2026-12-18. Estado: **GO para usar el fixture sintético en auditoría; BLOCKED_SOURCE para ejecutar F04-R4…R8; NO-GO para integración/escritura general**. La preparación no admite consumidores ni modifica perfiles RO.
 
## Fuentes y separación de líneas
 
- F03: continuar [AUD-007](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/263#issuecomment-7809551454) sin repetir AUD-006. [CJAV-006](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/263#issuecomment-7835195729) comunica recuperación local y cambio a research/usb-storage-cjav-006, no entrega SHA. Comparar desde a6307449057dbdeda49118f24149ac99a22130dd contra CJAV-005 y CJAV-006 devuelve GitHub API 404 Not Found al corte. No inferir inexistencia del trabajo local. Auditar el delta solo cuando el productor publique el SHA.
- F04: [R4](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/263#issuecomment-7819153649) adaptador WRITE(10) + journal, atomicidad por comando; [R5](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/263#issuecomment-7819209567) BOT restringido y frontera ligada al CSW en esa revisión; [R6](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/263#issuecomment-7819359084) FAT sintética y reproducción de divergencia; [R7](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/263#issuecomment-7819588329) staging explícito, límite 32 sectores; [R8](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/263#issuecomment-7819761553) supervisor Python, casos nuevos con doble de validación y fixture 4096 B. Los 42/42 normal y -O son **la misma batería del productor**, no evidencia propia ni del motor nativo.
- La rama pública research/usb-storage-001 coincide con R3 `eb70d855fcfff16cd1517d316fdb4bf1eeda17f6`. Los paquetes de R4–R8 se describen como locales y no consta SHA Git publicado que fije su árbol. R3 es antecedente, no sustituto. Solicitud mínima al coordinador: commit exacto del candidato R8, manifiesto, fuentes transitivas, comandos de prueba y salida; o paquete exacto con SHA, inspeccionable mediante depósito privado autorizado. No publicar rutas privadas. Sin fuentes, no ejecutar ni reimplementar F04.
 
## F03 · dictamen por capacidad
 
| Capacidad | Dictamen provisional |
| --- | --- |
| SPL/USR/SFC, entrega real a aplicación | NO-GO para promoción; solo evidencia estática/sintética anterior. |
| Identidad y OLD/NEW | NO-GO para selección de original; dos perfiles declarados, identidad del perfil de ensayo sin acreditar. |
| COMPUTER→STICK | NO-GO para transición causal candidata; falta traza de entrada consumida → rol MMIO → enumeración. |
| Protección RO | GO previo solamente para el alcance sintético ya auditado; NO-GO nueva ruta R8/R9 sin guardas pre-efecto. |
| Aislamiento y límites efectivos | NO-GO para promoción; falta medirlos y ligarlos al ejecutor/recibo exactos. |
| Parada supervisada | NO-GO para promoción; falta evidencia de cierre del árbol y resultado por límite. |
| Integridad/reproducibilidad R8/R9 | BLOCKED_SHA: sin árbol ni manifiesto fijados no hay comprobación. |
 
No son fallos observados del candidato. NO-GO original hasta expediente suficiente y admisión específica de Dirección/EMU; no se solicita todavía una admisión ni se ejecutan originales.
 
## Vector FAT32 exacto y REPRODUCCIÓN
 
Regenerar AUD-005 A/B con el [generador fijado](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/c96bea32f9e225693fd4c703952815c780169782/usb-storage-research/aud-005/make_fixture.py): `python make_fixture.py refs`. Luego `python fixture.py refs > sectors.json`; `python verify_vectors.py refs sectors.json`; repetir con `-O` y comparar con `vector-check.txt`; comprobar `sha256sum -c SHA256SUMS` desde esta carpeta. Python 3.12.16; sin dependencias externas.
 
A queda inmutable. Se proyecta el WAV estéreo de B en la vista derivada de A, trasladando TONEB a 129→258→387; TONEA permanece. 14 comandos de un sector repartidos entre tres LBA de datos, raíz, entradas antiguas y nuevas en las dos FAT y ambos FSInfo; incluye SHA previo y posterior por sector. Las tarjetas virtuales tienen el mismo tamaño; B sirve además como base incorrecta. El FSInfo conserva el total libre correcto y actualiza ambos hints a 4 (protocolo específico del fixture; no se impone el mismo hint a FAT general). Los bytes se leen únicamente de imágenes regulares exactas; no se monta nada en el SO, no se escribe un block device y no se ejecuta código de F04. El lector independiente reconstruyó la vista, cotejó cadena, FSInfo, WAV y PCM; rechazó omitir FAT2 y FSInfo de respaldo. Se verificaron los pines del fixture y la identidad de A antes/después. Estos no son ensayos de journal, proceso ni BOT.
 
## Matriz de aceptación (preparada, no ejecutada contra F04)
 
A = hash de base; C = hash de vista confirmada fijado en `sectors.json`. En casos de fallo, reiniciar **otro proceso** y leer una vista completa, no solo el estado en memoria. Cada ejecución comienza con nueva copia del journal (o sin él) y la misma base fijada en solo lectura. Anotar generación, etiquetas, actor supervisor, CSW, fronteras observadas, offsets/longitudes del journal, SHA de base/vista/artefactos y motivo antes/después; registrar faltantes como NOT_EXECUTED. No automatizar intentos contra hardware.
 
| ID | Entrada y perturbación | Resultado exigido |
| --- | --- | --- |
| W01 | 14 WRITE(10) de un sector; releer vista pública tras 1 y 13 CSW y tras el 14 sin confirmar. Después COMMIT supervisor explícito y reabrir. | CSW provisional no cambia A ni confirma persistencia; solo tras confirmación comprobable vuelve C. No publicar mezcla A/C. El staging puede tener vista privada si el contrato la declara. |
| W02 | Invertir orden de los 14 LBA, conservar bytes; repetir lectura y confirmar. | C idéntico si la semántica es por LBA y no hay duplicados; fijar contrato antes. Tras COMMIT reiterado no duplicar entrada durable. |
| W03 | Omisiones FAT2 y FSInfo de respaldo fijadas en sectors.json, por separado, con datos correctos. | Supervisor rechaza antes de publicar; reapertura A; indicar invariante exacta. Una respuesta CSW anterior no contradice rechazo del grupo. |
| W04 | Restaurar en ambos FSInfo el mismo contador incorrecto; ensayar también FAT espejadas pero con cadena que no cuadra con tamaño de archivo. | Igualdad de copias no basta; rechazar las inconsistencias del fixture. No declarar fsck general. |
| W05 | Abrir A con RO a nivel de host y verificar que no hay handle de escritura sobre la base; salida/journal separados. Reutilizar journal con B de igual tamaño. | A no cambia en éxito ni en error; B se rechaza por identidad/hash, no solo por tamaño. Sin intentos sobre A, no basta restaurar bytes al final. |
| W06 | RESET antes del primer CSW, en transferencia intermedia y tras todos los CSW antes de COMMIT. | Abortar etapa, invalidar generación; después de reapertura A. Ninguna continuación del mismo grupo ni confirmación mediante CSW viejo. |
| W07 | Desconectar en las mismas tres fronteras; reconectar otra generación; reintroducir la respuesta pendiente de la anterior, incluso si se reutiliza etiqueta. | Evento viejo sin efecto; lectura A; sesión nueva limpia puede obtener C solo con grupo nuevo completo. |
| W08 | Después de COMMIT acreditado, RESET/desconectar antes de entregar el acuse a cliente. | Reapertura C; pérdida de acuse no revierte durabilidad ni autoriza reejecución automática. |
| W09 | Terminación real de proceso al añadir el grupo, tras fsync del journal, tras fsync de marcador temporal, tras replace y antes de terminar fsync de directorio, y después de éxito. | Antes de publicación: solo A o bloqueo explícito por corrupción. En frontera de resultado incierto: A o C íntegros, nunca mezcla ni falso acuse. Tras éxito: C. Separar prueba de proceso de corte eléctrico y no simular fsync. |
| W10 | Truncar copia del append sin confirmar (último byte/parte media), del prefijo confirmado y del marcador (casos distintos); alterar un byte de registro confirmado. | Cola no confirmada se ignora o bloquea según contrato; prefijo confirmado o marcador corrupto se rechazan, sin fabricar confirmación ni entregar A silenciosamente como recuperación de C. Distinguir marcador nunca creado de uno previamente confirmado perdido; si ambos se suprimen/retroceden y no hay ancla externa, registrar que no es detectable. |
| W11 | Medir límite declarado en sectores distintos, número de operaciones, bytes sin confirmar y bytes en disco. Probar 31/32/33 sectores sintéticos en ejecución independiente, más reescrituras repetidas del mismo LBA y journal en límite−1/límite/límite+1 cuando se fije el tope de esa versión. | Rechazo antes de crecimiento/salida fuera de cuota. Tratar límite de staging y validación FAT por separado; el tope de R2 no prueba el de R8. Registrar RSS, tamaño máximo de journal/temporales, tiempo y conteo de operaciones. |
| W12 | Cuota de almacenamiento agotada durante append y durante publicación de marcador; proceso nuevo tras cada caso. | No acuse durable sin garantía; sobreviven prefijo y base, se elimina o identifica pendiente, C no es parcialmente visible. No inferir comportamiento de host físico. |
| W13 | Límite de una sola escritura concurrente: intento concurrente no autorizado, error de secuencia y arranque sin habilitación F04. | Por defecto RO; ni F03 ni otro consumidor heredan la capacidad. Exclusión real si se anuncia; si solo se soporta un escritor, el segundo se bloquea externamente y se documenta. |
 
## Puerta de compatibilidad futura
 
Mantener WRITE LAB detrás de un perfil nuevo, explícito y sintético; nunca como fallback de F03. Vincular identidad de medio/base, generación, transacción, revisión y rol de commit en un recibo auditable. Separar eventos de transporte (CSW) y supervisor (publicación durable). Antes de pensar en integración, exigir prueba del camino nativo, de límites y abortos efectivos, cobertura BOT por separado, y revisión del contrato por Dirección/EMU. R8 Python, aunque pase, no prueba endpoint/STALL/sense, FAT general, comportamiento hardware, tolerancia a apagón ni multiusuario. Sin moldes de firmware ni cambios centrales.
