# VP-051 — preparación de ensayo release sin distribución
Base 82a6dacc; CI 46853325257 observado in_progress, conclusión pendiente. No iniciar otro CI mientras esté activo. El CI 46850590726 validó cuatro arrastres en debug, no el rendimiento físico. La referencia de 60 Hz es un presupuesto temporal, no una medición de FPS.

## Lote preparado
Introducir marca de commit [release-test] en el workflow existente: activar KVM, assembleRelease, preparación y firma efímera para emulador, smoke y device_performance, conservar informes y trazas. No subir APK para distribución y no modificar el candidato 0.2.0 existente. Mantener el contrato de identidad y el script alpha_package.py; sin clave persistente en runner. No cambiar versionName/code hasta el hito 0.3.0.
Cambios de condiciones revisados en memoria, aún no aplicados:
- Extender las tres condiciones de KVM, prueba emulador y retención de evidencia a device-test OR alpha-candidate OR release-test, siempre push.
- Excluir release-test de assembleDebug (prioridad release si varias marcas).
- Activar preparación release con alpha-candidate OR release-test, siempre push.
- Seleccionar binario alpha-emulator y etiqueta release-qa con esa misma condición; de lo contrario debug.
- Mantener la subida de candidato exclusivamente success() AND push AND alpha-candidate.
- No ejecutar ensayo especial desde pull_request. Ningún permiso nuevo.
Comprobación de tabla de verdad en JS, 12 combinaciones de evento/marca: normal y PR no ejecutan ensayos; device-test debug; release-test release sin candidato; alpha-candidate release con candidato; marcas combinadas mantienen prioridad release y solo publican con alpha-candidate. No es validación YAML ni ejecución real de Actions.

## Medición
Mismo emulador API 35, override 1200x1920, densidad 160, orientación apaisada, 16 nodos/23 conexiones, cuatro gestos verificados. Comparar distribución P50/P95/P99 por ensayo, recuento válido, muestras descartadas, fracción sobre presupuesto y TotalTime. No comparar como benchmark A/B estricto si cambian commit o host; debug previo 25665d3d, release futuro nueva revisión. El diagnóstico no prueba selección <100 ms ni carga de 100 nodos; conservar pendientes.
Si release sigue lento, perfilar primero invalidación de captura/composición y renderizado de capas; no deshabilitar captura ni alterar funcionalidad sin prueba. No declarar 60 FPS ni aceptación física.
Próxima ejecución: tras CI verde y reconciliación de HEAD, aplicar condiciones y lanzar [release-test]. Si falla CI de base, resolver antes. Sin cambios en Agenda, otros módulos, permisos ni automatizaciones.

## Aplicación


## F5/F6 — ensayo release activado y regresión Fuentes
CI [46853325257](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46853325257) SUCCESS, job 143363381544, Gradle 3m28s, 223/223 Android, 16/16 Python, 0 errores/omisiones, 25 Warning/2 Hint. Se aplica modalidad [release-test] al workflow de VisorPR: build release, firma efímera exclusiva de ensayo y ejecución de smoke/performance; ningún APK nuevo se publica. Se añade al ensayo de tablet, fuera de intervalos de medición, abrir Fuentes, confirmar título y protocolo del mapa, capturar pantalla, cerrar y comprobar todos los rectángulos preservados. La subida de candidato sigue condicionada exclusivamente a [alpha-candidate] y success. Nueva ejecución pendiente. No cambia versión, permisos, firma persistente ni Agenda. La comparación debug/release usa commits y hosts posiblemente distintos; no acredita A/B causal ni rendimiento físico.
