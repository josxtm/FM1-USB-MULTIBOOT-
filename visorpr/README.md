# VisorPR

Android project for read-only monitoring of authorized GitHub repositories, with Agenda and Relations views and a private development feedback channel.

Status: development started 2026-12-01; unsigned v0.1.0-alpha candidate verified in CI and emulator. v0.2.0-alpha (code 3) is the next candidate, not an accepted release. Owner signing, real GitHub authorization and physical visual acceptance remain pending. The user approved the master specification and implementation plan and authorized starting development. Main remains the ecosystem index; this product stays on `feat/visorpr-android`.

Mandatory: reproduce the original Agenda GUI, with fixed side menu, no rings/zoom, persistent node positions, and real evidence for states and packets. The movable non-modal Feedback window supports adaptive text, draft, capture, attachments and editable Spanish dictation. Private feedback only; never send it to this public repository. Group APK packaging by test milestones. No changes to Agenda, other modules, agents or schedules.

See `docs/STATUS.md` and `docs/GUI-BASELINE.md` for evidence and pending gates.

### Probar el visor local en desarrollo

Abre **Agenda**, elige una PR y pulsa **Ver relaciones**. La muestra pública de las PR [#106](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/106) y [#104](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/104) se consultó el 1 de diciembre de 2026 a las 03:52 UTC. Es una instantánea incluida en la aplicación. La ficha muestra las ramas, el commit y un enlace al original. Los checks y las revisiones carecen de observación en esta muestra.

En **Relaciones**, toca Origen o Destino para leer la rama completa. Arrastra un nodo para recolocarlo. La app recupera la posición de cada orientación y la última selección. Desde cualquiera de las vistas, **Feedback** abre el editor local. Una nota conserva su origen al navegar. **Nueva nota** toma la selección actual. La captura solo se habilita cuando la nota corresponde a la vista y selección visibles.

El botón de tema alterna entre claro y oscuro y conserva tu elección al volver a abrir la app.

Validación de desarrollo con JDK 17, Gradle 8.13 y SDK Android 35, desde `visorpr/`: `gradle :app:compileDebugKotlin :app:testDebugUnitTest :app:lintDebug`. El CI rápido genera informes. La entrega de APK corresponde al hito de empaquetado.

### Firma de la Alpha

Un commit de hito con `[alpha-candidate]` en la rama de VisorPR compila la variante release y prueba en el emulador una copia con la firma temporal del runner. Tras superar el ensayo, el artefacto `VisorPR-v0.2.0-alpha-for-signing` conserva el APK sin firmar y su manifiesto con commit, ejecución y SHA-256. El código de versión es 3.

Para producir la APK instalable en el equipo que custodia la clave de pruebas, extrae el artefacto y ejecuta desde `visorpr/`, con Python 3.11+ y Android SDK Build Tools 35.0.0:

```sh
python3 tools/alpha_package.py sign directorio-del-candidato ruta-al-almacen alias directorio-de-entrega
```

El firmador pide la contraseña en el terminal, verifica identidad, versión, alineación y certificado, y escribe `VisorPR-v0.2.0-alpha.apk` y `signed.json`. Conserva la misma clave para las actualizaciones y contrasta la huella del certificado con la de la entrega anterior. Un cambio de clave puede impedir la actualización in situ.

Para actualizar una instalación anterior, añade `--expected-cert SHA256_DEL_CERTIFICADO_ANTERIOR` al comando de firma. La comprobación de informes CI exige XML de pruebas completo y sin fallos, errores ni omisiones, además de Lint sin errores. El emulador usa únicamente una firma efímera y no prueba la autorización GitHub real.

### Prueba del hito 0.2.0-alpha

1. Verificar que la ejecución de Actions termina en verde y que el candidato corresponde al commit y SHA-256 publicados.
2. Firmar en el equipo propietario con la clave persistente; no subirla al repositorio ni a este chat.
3. Instalar en tablet y móvil (actualizar con la misma firma si ya existe instalación), probar Agenda, Relaciones, FM1 histórico, rotación, teclado, arrastre y recuperación local.
4. Solo con las dos GitHub Apps configuradas, probar lectura de un repo autorizado y una anotación de ensayo con destino privado dedicado. No usar datos sensibles ni repositorios públicos como destino.
5. Registrar resultado por criterio A01–A14. No declarar estable hasta aceptación.
