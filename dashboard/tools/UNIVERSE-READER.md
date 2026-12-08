# FM1 UNIVERSE — lector común para Agenda y AgendaPR

## Alcance
Componente ES module de solo lectura, independiente de cualquier renderer. No es una nueva interfaz, nodo, protocolo, automatización ni fuente de telemetría. No se toca el HTML privado de Agenda, su ZIP original, las preferencias, la APK, la topología operativa histórica ni permisos o frecuencias de agentes.

## API
Importar localmente el módulo `universe-reader.mjs` en la revisión privada autorizada. Mantener una sola instancia de `createReader({storage})` por visor; el almacenamiento es opcional, puede omitirse cuando localStorage no esté disponible. Invocar `await reader.refresh()` desde la lógica de refresco existente; no instalar otro temporizador. El lector limita por sí mismo las consultas a un mínimo de 300 segundos, no altera la cadencia existente de PR/estado y aplica backoff 403/429. Si un visor no puede respetar cuota global GitHub, aumentar intervalMs o usar el mecanismo compartido de cuota; no introducir credenciales. Estados: current, stale, unavailable; revision, commit, blob, checkedAt, nextAttemptAt y graph. Graph es inmutable; el renderer crea sus propias estructuras editables y conserva preferencias por ID. Mostrar procedencia y antigüedad; si unavailable, no fabricar nodos; si stale, indicar que es la última revisión verificada, no actualizar fechas artificialmente.

## Fuente y permisos de red
GET HTTPS exclusivamente a:
- https://api.github.com/repos/josxtm/FM1-USB-MULTIBOOT-/commits/main
- https://api.github.com/repos/josxtm/FM1-USB-MULTIBOOT-/contents/FM1-UNIVERSE.json?ref=<SHA completo de 40 caracteres>
El lector verifica el blob Git de la respuesta, esquema, IDs, padres, extremos, cuatro rutas de órdenes y referencia histórica. SHA-1 corresponde a identidad de objeto Git, no firma criptográfica independiente del repositorio. Usa fetch sin credenciales, sin redirecciones, Web Crypto y timeout. La caché es de último contenido validado, no una prueba de autenticidad frente a manipulación deliberada del almacenamiento local. En reinicio se comprueba de nuevo el blob en red aunque coincida el commit.

## Integración privada obligatoria
1. Recuperar la última revisión original autorizada del Site y el ZIP privado AgendaPR más reciente. Mantener maestros y SHA-256 intactos; el lector es un nuevo archivo de código público propio, no fuente privada. No publicar los ZIP ni HTML.
2. Inspeccionar funciones reales de render y de mapeo de ID. No asumir nombres de variables ni inyectar HTML. Reutilizar renderer SVG y sus gestos, editabilidad y preferencias; nuevos elementos descriptivos no generan paquetes. No reutilizar el renderer de VisorPR. Conservar separadas topología, PR, telemetría y estados.
3. En Android, adaptar la allowlist existente exclusivamente para los dos GET anteriores y el módulo local autorizado; validar origen HTTPS, path exacto y ref SHA completo, sin abrir navegación, métodos o rutas generales. Revisar CORS y compatibilidad Web Crypto en WebView. Extender el verificador de ZIP y huellas solo para una nueva revisión privada explícita. No cambiar paquete/clave ni sobrescribir maestros.
4. Pruebas reales de paridad con los datos equivalentes: 27 elementos/44 relaciones de v1.1 como baseline histórico, conservar posiciones/colores, arrastre libre, cables editables, paquetes observados, fullscreen, portrait/landscape, offline, datos obsoletos y recuperación. Volver a consultar main antes de probar, no codificar esos recuentos en el renderer. No generar APK ni declarar aceptación hasta implementar y verificar el consumidor real. La consulta de arquitectura cada >=300s es independiente de los refrescos existentes de PR/estados.

## Evidencia
Node v22.16.0, comando `node --test dashboard/tools/universe-reader.test.mjs`: 19 pruebas locales PASS, 0 fallos/omitidas; HTTP simulado, SHA real, cache, actualización atómica, timeout, 429, concurrencia, validaciones y negativos de autoridad. Fuente blob 2f660f6e2d3205872eedfea57f4e8b96939ea83e; pruebas blob 36b2b0716d46a6fa2c6a43ec9323e33f83d21013. Prueba real de red desde Site/WebView, adaptación del renderer y APK: NO EJECUTADO. El componente no se ha cargado en los visores privados.

## Evidencia posterior — 2026-12-08

La sección de integración y el último párrafo anteriores conservan el estado original del componente #162. Posteriormente se recuperaron los ZIP maestros autorizados, se insertó el lector en el renderer original y se ensayaron los candidatos privados. Últimos candidatos Agenda v26 y AgendaPR 0.1.4: Node --check PASS, Chromium headless con proyección del grafo v1.2 (28/47, no bytes exactos del blob), histórico 15 y recuperación a 28, 18/18 pruebas dirigidas de horarios/acuses por visor, 0 errores JS en ensayo final. El código de producto privado no se publica. Candidato Android #176 acepta el ZIP exacto por SHA. Aún no se acredita conexión GitHub desde Site/WebView, despliegue, firma ni prueba física. [Snapshot #174](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/174): 24 h de vigencia máxima; fallos/expiración muestran datos históricos o no confirmados, no extrapolar próximas horas ni inferir ejecución de acuses.
