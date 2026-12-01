# FM1 SCREEN · 032 Multilingual Edition — en desarrollo

Estado en [129aa2a](https://github.com/josxtm/FM1-USB-MULTIBOOT-/commit/129aa2a2ee7f60176cedf57517edf5f2949baebd), revisión documental 2026-12-01: contrato de diseño aprobado, recursos localizados y cambios parciales inspeccionados; la propiedad fm1Build todavía vale 31. No se acredita APK 032 ni CI completo de los siete idiomas.

## Objetivo
[Contrato 032](../MULTILINGUAL-032.md): ES, EN, DE, FR, zh-Hans, JA y RU; selector junto al estado de conexión, persistencia, cambio reactivo, accesibilidad y geometría sin alterar textos del instrumento ni su sesión.

## Bloqueo y criterios
El CI posterior de 031 falló en ambas pruebas visuales: [issue #90](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/90). La corrección del español inicial en [PR #92](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/92) ya pasó ambos emuladores; [ficha 031](031.md). La validación completa de los siete idiomas sigue pendiente antes de anunciar 032. Comprobar cobertura de claves/argumentos, móvil/tablet y orientaciones, temas, persistencia y cambio durante sesión LCD. Incrementar versionCode solo cuando corresponda al contrato.

Pruebas físicas, traducción nativa y distribución oficial no acreditadas. Cuando exista una compilación verificable, actualizar esta ficha o sustituirla por la ficha 032 con el historial preservado.
