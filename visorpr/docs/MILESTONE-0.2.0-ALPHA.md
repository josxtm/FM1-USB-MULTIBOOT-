# Hito de integración v0.2.0-alpha — candidato de pruebas

Base fda9648, CI 46785826107 SUCCESS, job 143135366836, logs compileDebugKotlin/testDebugUnitTest/lintDebug: 2m48s. Los últimos cinco CI consultados son verdes.

## Lote agrupado
- F3/F5: puerta explícita de informes XML de tests completos, sin errores, fallos ni omisiones y lint sin errores. Resumen JSON y XML originales retenidos en artefactos; cinco tests Python para informes/metadata.
- F5/F6: versión 0.2.0-alpha, code 3 (no sustituye la aprobación de F3). Identidad del candidato, SHA de checkout y digest verificados en herramienta de preparación/firma; parámetro opcional de certificado previo para actualización.
- F2/F4/F6: se amplía prueba de emulador por hito con topología histórica FM1 y vuelta a Agenda, además de arrastre/teclado/rotación/reinicio previamente implementados.
- D: activación explícita de [alpha-candidate] para generar release sin firmar, copia temporal firmada en runner, ensayo y artefacto solo si CI completo pasa.

## Matriz de aceptación (no certificación)
| Criterio | Evidencia previa | Pendiente |
|---|---|---|
| A01 | Baseline v24 recuperado y GUI nativa | Comparación física y aprobación |
| A02-A03 | UI tests y emulador del hito anterior | Repetir en candidato nuevo y dispositivos |
| A04-A05 | Fixtures y lector integrado | Cuenta GitHub y permisos reales |
| A06 | Extracto histórico y consulta fijada por SHA | Amplitud de topología actual y verificación física |
| A07-A09 | Editor, dictado, captura, archivos y tests | Permisos/medios reales, tablet/móvil |
| A10-A11 | CI de flujo manual con transporte simulado | App B privada, envío/lectura real autorizado |
| A12 | Persistencia local y grafo nativo | Métricas de rendimiento, caché offline real |
| A13 | CI rápido y candidato anterior sin firma | Nuevo candidato, firma persistente y actualización |
| A14 | Cambios restringidos a visorpr y workflow exclusivo | Auditoría final |

No se ha creado una clave persistente, ni configurado una App GitHub, ni enviado datos. El artefacto candidato todavía no existe; depende del resultado de Actions. La firma de emulador no es distribuible. La prueba física no se sustituye por pruebas de fixture. Se mantiene feedback privado de repositorios monitorizados deshabilitado hasta protección de almacenamiento adicional. Rendimiento no medido todavía. Sin cambios a Agenda ni otros módulos.

## Incidencia del primer empaquetado
CI 46787211410, job 143140156665, FAILURE en Verify validation reports and packaging tools: Unknown lint severity. Gradle SUCCESS 2m40s y cinco tests Python OK. Artefacto 15559154197 descargado y examinado: 45 suites XML, 216 tests, 0 failures/errors/skipped; Lint 25 Warning y 2 Hint, sin errores. El parser omitía Hint. Se admite explícitamente Hint y se añade regresión con Warning/Hint/Fatal/Error/desconocido. Se mantiene la puerta estricta, sin ignorar errores ni desconocidos. No se generó APK en esa ejecución. Nuevo candidato con misma versión y código por [alpha-candidate]; pendiente CI completo. Firma persistente, prueba real GitHub y física pendientes.
