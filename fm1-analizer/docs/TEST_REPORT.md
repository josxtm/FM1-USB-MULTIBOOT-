# Validación Android

La recuperación de Cloud traía el diario de Gradle con resolución AndroidX incompleta. Se fijó AndroidX Core 1.16.0. El primer workflow GitHub `46190701407` falló porque una acción de preparación solicitó el paquete retirado `tools`. La ejecución siguiente, `46191337418`, mostró que el runner tampoco tenía `sdkmanager` en PATH sin preparación. La acción de SDK se parametriza con plataforma 35 y build-tools 35.0.0, como en el workflow verificado de SCREEN.

Las pruebas JVM verifican temporizadores virtuales, caducidad de un emisor simulado, reconexión, una sola recuperación, no renovar tras cancelación, entrada MIDI fragmentada con Clock F8, RGB565 de tres protocolos, checksums, cobertura y continuidad, importación y exportación, correlaciones y límites de archivos. Un ensayo virtual recorre 600 s de marcas, 144.000 bloques V1 y 144.000 Clock. Es un ensayo sintético acelerado.

## Prueba física imprescindible

1. Instala la APK. ANALIZER y SCREEN tienen identificadores diferentes.
2. Cierra FM1 SCREEN. Conecta el FM-1 con Atlatl V1.2.5 vía USB-C OTG y abre el puerto OUT del instrumento desde ANALIZER.
3. Captura primero en RX ONLY. Comprueba descriptor y reloj si los emite el firmware.
4. En Discovery Lab, autoriza el ensayo. Observa el LCD, cambia una página de forma segura y comprueba la progresión durante 90 s. Repite sin cambios durante al menos 20 s y confirma que una pantalla estática no genera por sí sola un incidente.
5. Cancela y verifica que cesan las renovaciones. Desconecta y reconecta. Confirma que una nueva sesión requiere autorización.
6. Sella la captura y exporta el ZIP. Anota la versión cargada, la app que tenía abierto el puerto, la hora aproximada del incidente y cualquier diferencia visible entre el LCD y Android.

La latencia interna se mide desde el callback Android a la decodificación. La latencia óptica y la causa física de la congelación requieren la prueba con instrumento. Para P02, SYNC mide ráfagas de región finalizadas y no equivale al refresco físico de pantalla.

## Distribución 004

- Commit de la APK `8b9168cd1704a6c8f2987b29de6ec98f5cbd50b1`.
- GitHub Actions `46191647622`, trabajo build superado. 25 pruebas JVM con 0 fallos. Lint local con 0 errores y 12 avisos. [Resultados](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46191647622/artifacts/15281777978)
- Artefacto `15282431069`, descargado y verificado. SHA-256 de APK `294642a89a08c2f28fd6ab17bec287a7ae4a79cc338877429de8185ad9d0bcf0`. SHA-256 de ZIP `5bfbea89cf1ca1e4f5be46c6c402e980f98f5af78ce2c8287ff1185eaa3b4f63`. [Distribución](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46191647622/artifacts/15282431069)
- Paquete `com.josxtm.fm1analizer`, versionName `1.0`, versionCode `4`, minSdk `29`, targetSdk `35`. Firma APK v2 de depuración, certificado SHA-256 `37f7a10a76825db5c5e4e154f498cb8919a208f37e6ee15db9070018052341a6`.

Ambos emuladores Android 16 instalaron la misma APK 004 junto a FM1 SCREEN 027. Comprobaron inicio, RX ONLY, navegación, importación del ZIP sintético por el selector Android y reproducción Big Screen V1. El intento local por software agotó el tiempo de arranque sin KVM. Las pruebas ADB en GitHub Actions pasaron tanto en teléfono como en tablet. [Capturas teléfono](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46191647622/artifacts/15282262295) · [Capturas tablet](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46191647622/artifacts/15282257227)


## 2026-11-29 — Contrato v2
Se añaden seis pruebas unitarias sintéticas del importador (27d9377), conectadas al CI sin APK (37229ee). Cubren secciones, destinos, conflictos, URL, índice vacío y bloqueo TX. Resultado de la nueva ejecución pendiente; el CI anterior 46221324380 fue favorable, pero no ejecutaba estas pruebas. El router CHO conserva el vocabulario histórico en el índice ANALYZER; no ampliar destinos del importador a ciegas. Falta validar el artefacto real 15309865488 y la integración Android. Sin prueba física.

## 2026-11-30 — Regresión documental

Commit `11575516cde4b0da78bf60245fc00b0dbe266f49`: ejecuciones [46328717290](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46328717290) y [46328711784](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46328711784) completadas con éxito. El trabajo build de la primera confirma las etapas de importador con fixtures sintéticos y validación de core y código Android; ensamblado y empaquetado de APK omitidos. No acredita importación del índice consolidado real, restauración Android ni prueba física. Se conserva RX ONLY y la separación de evidencia documental y permisos TX.

## 2026-11-30 — Índice consolidado real

Commit `e30a868e11cebd3bdf9c8f5b540d46cff79a602a`, PR #28. [CI 46345792720](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46345792720): verificados los pasos de fixtures sintéticos, checkout documental, generación y proyección del índice real, comprobación de entradas no vacías y flags TX/físico desactivados, y validación core/Android. Ensamblado, empaquetado y emulador omitidos. El resultado no acredita persistencia tras reinicio ni prueba física. El sincronizador documental posterior [46349489815](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46349489815) terminó correctamente sobre `e6341d588bc42e3b756ad59084a62c87017a1ccb`; su artefacto 15345900962 está localizado, no inspeccionado en este ciclo.

## 2026-12-01 — Importador atómico

PR [#80](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/80), head `fa50983d7ba5b9bc70df3240cd40ca703bb5c339`, integrada en `db8e1767f806ba05e3a32df27f813e244606d5d9`. Revisados los trabajos de [46540105903](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46540105903) y [46540521543](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46540521543): build PASS, fixtures del importador PASS, índice real PASS, core y fuente Android PASS; ensamblado y empaquetado APK y emulador SKIPPED. No se genera versión de producto. Persistencia Android tras reinicio y prueba física NO ACREDITADAS. Mantener RX ONLY. La PR documental #93 está integrada en `e4ac095f3bc0e0bddc98e3776ec355b1378bbde2`. Siguiente ensayo: restauración AtomicFile con índice real, sin instrumento ni TX.
