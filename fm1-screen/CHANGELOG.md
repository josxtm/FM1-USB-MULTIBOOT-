# Cambios de FM1 SCREEN

El historial distingue cambios de producto, resultados de CI y pruebas físicas. Las fichas por compilación conservan los intentos fallidos y sus referencias. [Índice](docs/builds/README.md).

## [Unreleased]

### En desarrollo
- [FELUCCA LIVE · BRIDGE-01](docs/FELUCCA-BRIDGE-01.md) aplica instantáneas FL al motor web en memoria del host. Incluye fixtures, verificación del framebuffer, invalidación y contrato Android. Sin cambios en la APK.
- Localización de la futura compilación 032: recursos de siete idiomas y cambios parciales en textos de ajustes. La propiedad `fm1Build` todavía vale 31 en la revisión auditada; no existe una APK 032 acreditada.
- [Contrato 032](docs/MULTILINGUAL-032.md) · [Ficha de desarrollo](docs/builds/032-in-progress.md).

### Corregido
- [BRIDGE-02](docs/FELUCCA-BRIDGE-02.md) impide que un DUMP tardío reaparezca tras CHANGED o se atribuya a otra pista con el mismo motor y preset. Exige procedencia verificable. Incorpora las dos regresiones y los 282 rechazos de [AUDIT-02](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/202#issuecomment-7640236368) en la suite host.
- Regresión de idioma inicial: español mediante contexto local de Activity, sin alterar idioma global. PR #92 fusionada, CI 46551044662 satisfactorio en teléfono y tablet, sistema en-US. Se conserva versionCode 31; 032 aún incompleta.
- La ejecución 46274438571 y la revalidación documental 46549881002 fallaron ambas con `Visible control missing: Abrir configuración`; antecedentes preservados. [Issue #90](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/90) · [Ficha 031](docs/builds/031.md).

### Documentación
- FM1 DOCUMENTATION STANDARD v1.0: portada, instalación, uso, errores, plan, pruebas, AUTO-RESOLVED local e historial de compilaciones. Esta revisión es documental; no cambia APK, código ni versión.

## v1.0 · compilación 031 — 2026-11-29 UTC

### Cambiado
- Leyendas superiores de las teclas conforme al panel físico, commit [732022d](https://github.com/josxtm/FM1-USB-MULTIBOOT-/commit/732022d4d3471ae34211c284ec70a12d3c6aadc8).
### Validación
- CI de referencia 46205609544: APK, JVM/lint, móvil y tablet PASS; resistencia omitida. No acredita prueba física.
- El intento posterior con cambios de internacionalización conserva versionCode 31 pero otro hash y certificado; las pruebas móvil/tablet fallaron. El 01-12 se validó la corrección #92 con una APK 031 distinta. [Ficha de intentos y corrección](docs/builds/031.md).

## v1.0 · compilación 030

Sin ficha individual ni CI acreditados en esta revisión documental. Pendiente reconstrucción con fuentes originales; no se atribuyen cambios por proximidad de numeración.

## v1.0 · compilación 029 — 2026-11-28/29 UTC

### Añadido
- Panel de compatibilidad y sincronización opcional: historial, catálogo, cola SQLite y exportación/importación de pendientes. Consumo de datos ANALIZER sin atribuirse su responsabilidad.
### Corregido
- Guion visual unificado en Bash y espera explícita de cierre del panel de referencia 028. El fallo visual móvil inicial se conserva en el historial.
### Validación
- APK y tablet correctas en 46190794784; móvil inicialmente fallido. Revalidación 46192160336: móvil y tablet correctos. Las pruebas sintéticas no certifican compatibilidad física. [Informe completo](docs/INFORME-FINAL-COMP029.md).

## v1.0 · compilación 028

### Cambiado
- Retirada del actualizador integrado; distribución manual de APK, conservando base 027.
### Validación
- CI 46183621534: APK correcta; visual y resistencia omitidos. [Informe](docs/INFORME-FINAL-COMP028.md).

## v1.0 · compilación 027

- Cuatro apartados en configuración y cambio de vista con el panel abierto.
- FM1 LIVE estático por defecto y telemetría dinámica agrupada fuera de la presentación LCD. El control autorizado sigue siendo independiente.
- ULTRA LOW LATENCY para instalaciones nuevas. Se conservan los perfiles guardados.
- Captura nativa, ampliada o de la interfaz. PNG y MP4 se guardan en MediaStore y se comparten con el selector de Android.
- CUSTOM con 15 roles, vista previa, aceptación, cancelación, deshacer y persistencia.
- Diagnóstico de 30 segundos con métricas internas, CPU normalizada, estado térmico y recomendaciones sin cambios automáticos.

## v1.0 · compilación 019

- Acceso por un engranaje único fuera de la navegación por gestos.
- Panel derecho adaptable con siete categorías, selectores compactos y superficies que siguen el tema activo.
- Apariencia conserva el editor de 15 roles, la importación y exportación y la gestión de temas. Diagnóstico conserva métricas, exportación y consola en secciones desplegables.
- La suite de emuladores comprueba posición del LCD, instalación limpia, orientación y navegación. Incluye 100 ciclos en tablet y usa la APK 018 como referencia.

## v1.0 · compilación 018

- Perfiles ULTRA LOW LATENCY, BALANCED y ECO persistentes en Android.
- Presentación independiente del tick MIDI y traspaso acumulativo de regiones RGB565, con la GUI existente.
- Diagnóstico exportable de tiempos y percentiles, cola, memoria, CPU y GC.
- Comparativa reproducible y regresión de cadencia SysEx. La recepción física de la 017 fue confirmada por el propietario con Atlatl v1.2.5.

## v1.0 · compilación 017

- Big Screen V1 para USB Felucca con inicio explícito, identificación SKIFF Atlatl y recuperación con reintentos acotados.
- Monitor MIDI con RX/TX, tiempos, filtros y exportación o uso compartido desde Android.
- Recepción acotada, pruebas de F8 intercalado y ensayo continuo de diez minutos.

## v1.0 · compilación 16

- FULL CONTROL en teléfono horizontal reserva una franja propia para los indicadores de navegación. La prueba Android comprueba que su zona táctil quede fuera de los pads.

## v1.0 · compilación 15

- El interruptor de demostración aparece en la primera fila del panel Vista. La prueba en teléfono lo activa en vertical y verifica la orientación física del emulador antes de capturar las vistas horizontales.
- La misma APK pasó las pruebas de teléfono y tablet tras ajustar el emulador a su resolución observada.
- La compilación 14 publicó la APK Android y superó las pruebas JVM y Lint. La prueba de teléfono se detuvo al buscar DEMO en horizontal. Se conserva el artefacto 14 como antecedente.

## v1.0 · compilación 14

- Entrega exclusivamente Android. La biblioteca interna usa Kotlin/JVM y conserva los módulos de comunicación, protocolos, estado y GUI existentes. Se retira el plugin Kotlin Multiplatform y la planificación de otros destinos de la documentación activa.
- La prueba Android 16 para teléfono desplaza el panel de ajustes hasta el interruptor de demostración. La primera ejecución de la compilación 13 pasó en tablet y se detuvo en móvil antes de activar DEMO. La compilación 14 conserva la funcionalidad y los perfiles de la 13 con un versionCode nuevo.

## v1.0 · compilación 13

- Sesión, geometría, temas y framebuffer RGB565 en un núcleo Kotlin común con destino JVM. Android conserva los adaptadores MIDI y Compose.
- Etiquetas centradas dentro de los 27 pads con ajuste a espacios pequeños. Estado provisional, inferido, desconocido y confirmado por el FM-1.
- Colores independientes para pads activos, texto de pads y botones activos, con lectura de temas schema 1 anteriores.
- Reintentos con secuencia, descarte de parche repetido, revocación de control remoto ante error y bloqueo de SAVE.
- Perfiles de referencia para POLLY y LOOM-8. La matriz identifica ediciones con emisor y detalla que LOOM-8 0.19 lo deshabilita.
- Diagnóstico de tráfico, bloques, descartes, renderizado y tiempo de decodificación. Pruebas en JVM y flujo de GitHub Actions con instalaciones Android 16.
- Preparación de icono adaptativo. El recurso aprobado está pendiente.
- La distribución conserva el applicationId `com.josxtm.fm1screen`. El certificado se documenta junto al artefacto.

## v1.0 · compilación 12

Base de la fase 2, commit `971467317fafe5e7620f88502c7a2da3fd948e23`, PR #25. Tres vistas, edición de colores, USB/BLE MIDI, perfiles y receptores gráficos. Las 15 pruebas JVM y Android Lint pasaron en la auditoría inicial. La fase detectó acoplamiento del reloj de sesión a Android, instantáneas ARGB, contraste y tamaño de etiquetas mejorables y falta de validación automatizada en móvil.
