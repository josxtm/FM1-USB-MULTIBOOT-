# VisorPR

Android project for read-only monitoring of authorized GitHub repositories, with Agenda and Relations views and a private development feedback channel.

Current milestone: v0.3.0-alpha (code 4), unsigned candidate verified in CI 46890445754 and independently downloaded and hash-checked. Not an installable or accepted release. The v0.2.0-alpha candidate and its evidence remain historical. Use the signing tool from the exact candidate revision. See `docs/MILESTONE-0.3.0-ALPHA.md`.

Status: development started 2026-12-01; unsigned v0.2.0-alpha candidate (code 3) verified by CI 46787801557 and emulator; not an accepted release. Owner signing, real GitHub authorization and physical visual acceptance remain pending. The user approved the master specification and implementation plan and authorized starting development. Main remains the ecosystem index; this product stays on `feat/visorpr-android`.

Mandatory: reproduce the original Agenda GUI, with fixed side menu, no rings/zoom, persistent node positions, and real evidence for states and packets. The movable non-modal Feedback window supports adaptive text, draft, capture, attachments and editable Spanish dictation. Feedback destination updated by the owner on 2026-12-02: public Issues in josxtm/FM1-USB-MULTIBOOT-. No source-code write permission, explicit per-note public review, and no automatic publication of previous drafts or attachments. The old private delivery path is historical until the replacement is implemented. Group APK packaging by test milestones. No changes to Agenda, other modules, agents or schedules.

See `docs/STATUS.md` and `docs/GUI-BASELINE.md` for evidence and pending gates.

### Probar el visor local en desarrollo

Abre **Agenda**, elige una PR y pulsa **Ver relaciones**. La muestra pública de las PR [#106](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/106) y [#104](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/104) se consultó el 1 de diciembre de 2026 a las 03:52 UTC. Es una instantánea incluida en la aplicación. La ficha muestra las ramas, el commit y un enlace al original. Los checks y las revisiones carecen de observación en esta muestra.

En **Relaciones**, toca Origen o Destino para leer la rama completa. Arrastra un nodo para recolocarlo. La app recupera la posición de cada orientación y la última selección. Desde cualquiera de las vistas, **Feedback** abre el editor local. Una nota conserva su origen al navegar. **Nueva nota** toma la selección actual. La captura solo se habilita cuando la nota corresponde a la vista y selección visibles.

El botón de tema alterna entre claro y oscuro y conserva tu elección al volver a abrir la app.

Validación de desarrollo con JDK 17, Gradle 8.13 y SDK Android 35, desde `visorpr/`: `gradle :app:compileDebugKotlin :app:testDebugUnitTest :app:lintDebug`. El CI rápido genera informes. La entrega de APK corresponde al hito de empaquetado.

### Firma de la Alpha v0.2.0 (referencia histórica)

**Importante:** las instrucciones y huellas siguientes pertenecen exclusivamente a v0.2.0-alpha. Para esa versión recupera la herramienta de firma de su revisión `0dd9c4bd0340c6096fb6a2b018a710fae67f96cd` o la revisión posterior compatible `0d6de8d1d9b916365b5f92d01e03c1e38777bc13` (esta última contiene la puerta owner-sign). No uses las huellas anteriores ni el firmador de otra versión para v0.3.0-alpha. Para el nuevo candidato se requieren SHA y run independientes de su propio CI.

Un commit de hito con `[alpha-candidate]` en la rama de VisorPR compila la variante release y prueba en el emulador una copia con la firma temporal del runner. Tras superar el ensayo, el artefacto `VisorPR-v0.2.0-alpha-for-signing` conserva el APK sin firmar y su manifiesto con commit, ejecución y SHA-256. El código de versión es 3.

Para producir la APK instalable en el equipo que custodia la clave de pruebas, extrae el artefacto y ejecuta desde `visorpr/`, con Python 3.11+ y Android SDK Build Tools 35.0.0:

```sh
python3 tools/alpha_package.py owner-sign directorio-del-candidato ruta-al-almacen alias directorio-de-entrega \
  --expected-source 0dd9c4bd0340c6096fb6a2b018a710fae67f96cd \
  --expected-digest 2891c8566c4442637d43b80e980142805741e5e01a9df8f66558f98f71f6a2fa \
  --expected-run 46787801557 --first-install
```

El firmador pide la contraseña en el terminal, verifica identidad, versión, alineación y certificado, y escribe `VisorPR-v0.2.0-alpha.apk` y `signed.json`. Conserva la misma clave para las actualizaciones y contrasta la huella del certificado con la de la entrega anterior. Un cambio de clave puede impedir la actualización in situ.

Los valores anteriores proceden del log del CI validado, no del ZIP. Usa `--first-install` solo si no existe instalación anterior que deba conservar datos. Para actualizar, reemplázalo obligatoriamente por `--expected-cert SHA256_DEL_CERTIFICADO_ANTERIOR`. No desinstales una instalación existente para resolver una incompatibilidad de firma. `sign --emulator-test` es exclusivamente para ensayos y no genera una identidad de distribución. La comprobación de informes CI exige XML de pruebas completo y sin fallos, errores ni omisiones, además de Lint sin errores. El emulador usa únicamente una firma efímera y no prueba la autorización GitHub real.

### Prueba del hito 0.2.0-alpha

1. Verificar que la ejecución de Actions termina en verde y que el candidato corresponde al commit y SHA-256 publicados.
2. Firmar en el equipo propietario con la clave persistente; no subirla al repositorio ni a este chat.
3. Instalar en tablet y móvil (actualizar con la misma firma si ya existe instalación), probar Agenda, Relaciones, FM1 histórico, rotación, teclado, arrastre y recuperación local.
4. Solo con las dos GitHub Apps configuradas, probar lectura de un repo autorizado y una anotación de ensayo con destino privado dedicado. No usar datos sensibles ni repositorios públicos como destino.
5. Registrar resultado por criterio A01–A14. No declarar estable hasta aceptación.

### Candidato 0.3.0-alpha (actual)
[Descargar candidato sin firmar](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46890445754/artifacts/15610175605). SHA-256 del APK, comprobado tras descargar: `9244f2af3412456cafd466ad8e68c9cd41a41215338293edcce10f1883bf9d00`. Commit `76142902ea988e9ef7ac6461fd3cc430f97f40a9`, run `46890445754`. Utilizar el firmador de ese commit. Requiere clave persistente custodiada por el propietario; seguir instrucciones owner-sign de arriba sustituyendo las tres referencias por las de este candidato y elegir primera instalación o certificado previo. No instalar una copia firmada para emulador.

## Cambio de destino de Feedback
La activación privada descrita en documentación previa queda sustituida por el canal público de Issues. Ver `docs/PUBLIC-FEEDBACK-CHANNEL.md`. La APK existente aún no incorpora este cambio.

## Arquitectura común FM1 UNIVERSE

Consultar [mapa maestro](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/main/FM1-UNIVERSE.json) y [documentación](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/main/FM1-UNIVERSE.md) de `main` integrado antes de trabajar o representar relaciones. Fijar SHA, preservar IDs y etiquetar como obsoleta cualquier copia que no pueda actualizarse. No sustituir contratos técnicos, permisos, estados, telemetría ni aristas operativas de AUTO-RESOLVED. No reactivar módulos ni ampliar alcance por esta referencia.
