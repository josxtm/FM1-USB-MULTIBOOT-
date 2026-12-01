# VisorPR

Android project for read-only monitoring of authorized GitHub repositories, with Agenda and Relations views and a private development feedback channel.

Status: development started 2026-12-01; no APK or visual acceptance yet. The user approved the master specification and implementation plan and authorized starting development. Main remains the ecosystem index; this product stays on `feat/visorpr-android`.

Mandatory: reproduce the original Agenda GUI, with fixed side menu, no rings/zoom, persistent node positions, and real evidence for states and packets. The movable non-modal Feedback window supports adaptive text, draft, capture, attachments and editable Spanish dictation. Private feedback only; never send it to this public repository. Group APK packaging by test milestones. No changes to Agenda, other modules, agents or schedules.

See `docs/STATUS.md` and `docs/GUI-BASELINE.md` for evidence and pending gates.

### Probar el visor local en desarrollo

Abre **Agenda**, elige una PR y pulsa **Ver relaciones**. La muestra pública de las PR [#106](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/106) y [#104](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/104) se consultó el 1 de diciembre de 2026 a las 03:52 UTC. Es una instantánea incluida en la aplicación. La ficha muestra las ramas, el commit y un enlace al original. Los checks y las revisiones carecen de observación en esta muestra.

En **Relaciones**, toca Origen o Destino para leer la rama completa. Arrastra un nodo para recolocarlo. La app recupera la posición de cada orientación y la última selección. Desde cualquiera de las vistas, **Feedback** abre el editor local. Una nota conserva su origen al navegar. **Nueva nota** toma la selección actual. La captura solo se habilita cuando la nota corresponde a la vista y selección visibles.

El botón de tema alterna entre claro y oscuro y conserva tu elección al volver a abrir la app.

Validación de desarrollo con JDK 17, Gradle 8.13 y SDK Android 35, desde `visorpr/`: `gradle :app:compileDebugKotlin :app:testDebugUnitTest :app:lintDebug`. El CI rápido genera informes. La entrega de APK corresponde al hito de empaquetado.
