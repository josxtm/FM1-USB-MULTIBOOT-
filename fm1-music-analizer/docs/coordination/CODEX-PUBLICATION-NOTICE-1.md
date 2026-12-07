# FM1 PUBLICATION NOTICE/1 · CodexJav y CodexJos

**7 de diciembre de 2026. Estado: contrato y lector publicados; entrega a ambos Codex no verificada, sin automatización activa.** Solo avisa de publicaciones que puedan consultarse. No asigna trabajo ni autoriza cambios, merges, comentarios, lecturas privadas ni inicio automático de una fase. No sustituye a CHOA, CHOCOR o AUTO-RESOLVED. 

## Flujo y punto de activación

1. **Publicación.** En esta rama, el responsable autorizado registra un commit por informe, con SHA completo, ruta y ZIP opcional. El registro es un aviso informativo, no un prompt. Se añade al [buzón](CODEX-PUBLICATION-INBOX.json) en `READY` únicamente si esa publicación debe notificarse. `FIXTURE` solo es prueba; `CANCELLED` no se envía. El informe SloppyLoops anterior se registra como `FIXTURE` para no notificarlo retroactivamente.
2. **Lectura automática, una vez enlazados los destinos.** Cada receptor autorizado puede consultar periódicamente la rama `docs/fm1-music-analizer`, solo en lectura. El [lector](read-codex-publications.mjs) valida la carga, filtra por destino, omite acuses locales y devuelve candidatos con texto fijo y enlaces GitHub fijados por SHA. Node.js, sin dependencias externas tras obtener los tres ficheros. No ejecuta comandos leídos del buzón, no usa red por sí mismo y no escribe el cursor.
3. **Verificación del remitente y los adjuntos.** Antes de mostrar un candidato por el canal configurado, el adaptador debe comprobar que el evento proviene de la rama y del publicador autorizados, que el commit es alcanzable en dicha rama y que ambas rutas existen exactamente en ese commit. Solo publicaciones públicas autorizadas y sin audio privado, credenciales, firmwares ni pesos. Si falta un dato, se abstiene; no sustituye el destino por un usuario de GitHub.
4. **Entrega real.** CodexJav solo a su sesión o buzón verificado por Javier; CodexJos solo al suyo, verificado por Jose. Habilitar un lector local de solo consulta desde cada cuenta o conectar una ruta con acceso a ambas sesiones. El operador registra el acuse por receptor + SHA solo tras confirmar que el aviso se mostró en ese destino. Ante entrega incierta, comprobar destino antes de reintentar. No publicar el cursor ni los IDs privados de los hilos.
5. **Prueba extremo a extremo.** Tras enlazar las dos rutas, usar un aviso ficticio nuevo, sin pedir acción. Debe verse una vez en cada sesión correcta; el segundo sondeo no debe repetirlo con los acuses guardados. Verificar que no se inició trabajo ni se editó el repositorio. Pausar ante un destinatario no verificable y al retirar permisos. Un comentario o aviso en GitHub no demuestra que aparezca en un hilo de Codex.

No usar menciones ejecutables a Codex ni peticiones de revisión para enviar alertas. Las notificaciones ordinarias de GitHub solo acreditan, si se verifican, una ruta a **cuentas de GitHub**, no una entrega a sesiones Codex. Existe un [acuse manual de DotJav](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/130#issuecomment-7462297255); [INTER-AGENT v1.0](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/132) quedó como propuesta, y [su validación operativa](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/133) fue cerrada. No se convierte ese piloto en autorización o evidencia de transporte autónomo.

## Comprobación local

Desde este directorio:

```text
node read-codex-publications.mjs --test
node read-codex-publications.mjs CodexJav
node read-codex-publications.mjs CodexJos
node read-codex-publications.mjs CodexJos /ruta/privada/acuses.json
```

El cursor de acuses es un array JSON de SHA completos. Los dos lectores deben devolver `[]` con el buzón inicial, que solo contiene el ejemplo histórico. Pruebas del mismo motor ejecutadas en JavaScript: 9/9; consulta sin entrega, aislamiento de destinos, cancelación, duplicados, acuse, bloqueo de campos de ejecución y de rutas inválidas/externas. El CLI y el transporte a usuarios no se confunden con esas pruebas internas. No se activaron conectores, destinatarios recurrentes ni tareas. `confidence:null` y `BLOCKED_FOR_SELECTION` se mantienen para el análisis musical.
