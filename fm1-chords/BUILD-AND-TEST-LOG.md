# FM1 CHORDS — test log

2026-12-13 · 0.1.0-alpha · source commit `8f5b7f87f5ef3f17e63c6b3ba06982c16473d980`.

Local Linux OpenJDK 21.0.12.1: javac -encoding UTF-8 -d out Score.java ScoreTest.java; java -cp out ScoreTest. Result: `Score assertions PASS`. Both tested files' Git blob hashes match the repository tree: Score.java `89d9fad7af52053854c68fd4cc6f6b9f6a92f4e8`, ScoreTest.java `6ee008bd0d0b1383be50fd9e645a1588030561ed`. Checks nine stage boundaries, eight voices per stage, exact pitch at boundaries, descending chromatic fixture and clamp. This is a pure JVM fixture, not Android execution or visual/audio parity.

Android SDK/Gradle unavailable in local environment; assembleDebug, emulator, install, rendering, audio playback, signing and archive: NOT RUN. No APK generated. No new workflow or scheduled automation. Universe documentary PR #219 open; no merge performed. Next: compile in authorized Android build environment, collect APK and checksums, test real phone/tablet, measure reference alignment using a predeclared weighted parity rubric. Follow FM1 central archive policy after artifact exists.

## 0.1.1-alpha — H01 calibration
Reference measurements and acceptance criteria in H01-REFERENCE-PARITY.md. Android SDK/Gradle still unavailable; attempted DNS access to Google SDK and Gradle distributions failed. Revised source tests included; execution evidence to follow separately. No APK, no physical or render validation.

### H01 test result
Source commit `e00a44d47d7ddf2e8fb62749edcdf5586212b0de`. Linux OpenJDK 21.0.12.1, exact Git blob hashes verified: Score.java `3379cd5ea8416167be0e958b4c79a780bc1c619b`, ScoreTest.java `7159d3cf0e4cfcad730e5b208873fc3ec3b4ae05`. `javac -encoding UTF-8 -d out Score.java ScoreTest.java && java -cp out ScoreTest` → `Score H01 assertions PASS`. Nine state boundaries and preceding frames, 72 stage pitches, keyboard range, chromatic line, octave corrections, clamp/wrap, sampled pitches at 60 Hz. This tests deterministic model only. Registry PR #219 audit success: https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/49108081087/job/151061242416 . No merge by this agent; Android compilation, APK, visual/audio parity, installation and private archive remain pending.

## 0.1.2-alpha — H02 transport audit
2026-12-13. Base source 025dd8eeb3d1f229402810cee959c1907933e066. Android official AudioTrack docs (https://developer.android.com/reference/android/media/AudioTrack#getPlaybackHeadPosition()): MODE_STATIC reports cumulative frames played since reset, not current buffer offset; prior seek implementation conflated the two. New pure JVM PlaybackClock maps cumulative unsigned counter deltas to seek origin. Local Linux OpenJDK 21.0.12.1: javac -encoding UTF-8 -d out PlaybackClock.java PlaybackClockTest.java && java -cp out PlaybackClockTest → PlaybackClock assertions PASS: 16. Exact tested source Git blob hashes: 7726c152b45e4ca399e2c553f7e55e55f6d45f5a and 96e57375a354701802be3c6a0838681b8b4ebbc3. Tests cover seek with nonzero counter, restart, pause/resume baseline, wrap and clamping. Not proof of Android AudioTrack execution. Reference video independently confirmed via ffprobe: 510x732, 1083 frames, 30 fps, 36.1 s. Local gradle/sdkmanager/adb absent; dl.google.com and services.gradle.org DNS unavailable. Manual build script added; APK/physical/parity remain pending. Registry PR #219 audit success independently rechecked; no product workflow runs at base. No new automation.

## 0.1.2-alpha — H03 CODEXJAV

13 de diciembre de 2026, UTC. Orden `H03-CODEXJAV-001`. Rama `feat/fm1-chords-android`, punta remota inicial `dcd095a9afc37220bcfe987410ca87fec3ac77a7`, fuente del APK H03 `43b009430257893d8faecd8eb8902cde909d0937`. Arquitectura, inventario, estándar documental y protocolo de archivo consultados en `main` a la revisión `11d3ecb6d285c854a27979e99fe929cd6a28c0ad`.

### Compilación y corrección

- Zulu OpenJDK 17.0.19, Gradle 8.7, AGP 8.5.2, Android SDK 34 revisión 3 y Build Tools 34.0.0. Ambas revisiones se compilaron con `bash build-android.sh`. El fallo inicial de preparación fue `PKIX path building failed` al descargar el SDK con el almacén de certificados de Zulu. Se usaron los certificados de sistema y el proxy del entorno para SDK y Gradle. El compilador emitió el aviso de API deprecada en `MainActivity.java`.
- El constructor de `AudioTrack` en `MODE_STATIC` deja la pista en `STATE_NO_STATIC_DATA`. La revisión inicial la liberaba antes de escribir las muestras. H03 carga todas las muestras PCM y verifica después `STATE_INITIALIZED`. [AudioTrack en Android 14](https://android.googlesource.com/platform/frameworks/base/+/refs/tags/android-14.0.0_r1/media/java/android/media/AudioTrack.java).
- `ScoreTest` y `PlaybackClockTest` pasaron con ambas APK. La segunda suite ejecutó 16 aserciones. `gradle --no-daemon :app:testDebugUnitTest` terminó con `NO-SOURCE`. Las dos suites existentes están bajo `tests/` y las ejecuta el script manual.
- APK `FM1-CHORDS-0.1.2-alpha-H03-debug.apk`, 27 667 bytes. Paquete `com.josxtm.fm1chords`, `versionCode 3`, Android 6.0 o posterior. ZIP íntegro y firma de depuración v1/v2 verificada con `apksigner`. Certificado SHA-256 `807a35fe14b8dc2c6e58a5fa0c61b72068da7dab6cc72af7415f7d29ce991c02`.
- SHA-256 del APK `54952da9bffa084c4a19fcf0e108fb3b42723f82d32c812f32b339ec5171a98e`.

### Emulador Android 14

- Android Emulator 37.3.10, imagen Google APIs x86_64 API 34 revisión 14, pantalla de 480×800. `/dev/kvm` ausente y `emulator -accel-check` devolvió código 3 con `KVM requires a CPU that supports vmx or svm`. Se usó TCG y SwiftShader. El chequeo inicial de disco bloqueó la creación del AVD. Se alojaron los datos de prueba en un archivo disperso en RAM.
- El primer arranque llegó a ADB. Una instalación anticipada agotó su tiempo de espera sin confirmar instalación. El registro del invitado mostró `WATCHDOG KILLING SYSTEM PROCESS: Blocked in handler on  on main thread (main) for 91s`, seguido de `DeadSystemException`. El incidente ocurrió antes de arrancar la app. Se amplió el tiempo de espera del watchdog del AVD y se hizo un último arranque en frío, sin snapshots, con instalación condicionada a `sys.boot_completed=1`.
- El último intento devolvió `sys.boot_completed=1` al vencer el presupuesto de 240 segundos. El script de supervisión imprimió también su mensaje de vencimiento y apagó el AVD antes de llegar al comando de instalación. Se conservaron ambas líneas y se dio por terminado el intento. El cierre de este intento se debió al límite del script. El fallo de `system_server` corresponde al arranque anterior.

  ```text
  sys.boot_completed=1
  sys.boot_completed=1 no observado dentro de 240 s
  OK: killing emulator, bye bye
  ```

- **Pendiente en Android físico.** Instalar y arrancar la APK H03. Verificar reproducción, audio, animaciones, teclas iluminadas, pausa y reanudación, búsqueda temporal y reinicio de ciclo. Medir sincronización entre AudioTrack y renderizado, fluidez, latencia y errores gráficos. Las capturas y la grabación de la aplicación quedan pendientes.


### Archivo y alcance de validación

- FM1 Central Archive v1.4. Dropbox `HASH_VERIFIED` para el APK. Se consultó el índice de réplicas, se guardó una copia versionada, se comprobó el tamaño y se recuperó el binario. El SHA-256 y la comparación byte a byte coincidieron con el original.
- Biblioteca central `BLOCKED_ACCESS`. El índice canónico y una herramienta de lectura/escritura binaria en la Biblioteca del propietario no estuvieron accesibles en esta sesión. Resultado del APK `VALIDATED_SINGLE`, con réplica central pendiente de conciliación. Aprobación de producto y pruebas físicas pendientes.
- El vídeo privado original no estuvo disponible en esta ejecución. Se consultó [la referencia y rúbrica H01](H01-REFERENCE-PARITY.md). La comparación directa, la puntuación del 99 % y la validación en la tablet del propietario quedan pendientes.

## 0.1.3-alpha — H04 selector (source candidate)
2026-12-26. Base 207cafc5d40f6f6a1acd7fa87fa4649610aaa148; architecture main 17da98a781b9f57246976edb2a40577aa56ce31e. Removed the Unison display label (A3). Added immutable chord formulas, native root/type picker, exact shared pitch mapping, generation-token guarded audio reload and demo restore. Added ChordTest for all 204 root/type combinations; Android SDK 34 and Gradle unavailable in this session; assembleDebug, emulator, physical device, APK hash and archive NOT RUN. Preserve H03 APK. No workflow or external integration created.

H04 JVM verification: OpenJDK 21.0.12.1, javac -encoding UTF-8 -d out Chord.java ChordTest.java; java -cp out com.josxtm.fm1chords.ChordTest → ChordTest PASS: 204 chords. Tested Git blob hashes: Chord.java 477284d8f3dc84411d4a5281de9573ff7a991329, ChordTest.java 606e6572419bea01ccf738797455ed4d85747c75. Validates formula, MIDI range and enharmonic spelling; no Android runtime evidence. API 23 compatible integer modulo used instead of Math.floorMod in production.

## 0.1.4-alpha H05 · 2026-12-26 UTC

### Alcance y revisiones

Base H04 `c80b0dc54f856ee75d8fdda8e3540becd0a7fce3` del [PR 288](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/288).
Se consultaron AGENTS, README, STATUS, PROJECTS, FM1-UNIVERSE.md y JSON,
FM1 DOCUMENTATION STANDARD v1.0 y CENTRAL ARCHIVE v1.4 de main
`17da98a781b9f57246976edb2a40577aa56ce31e`. La entrada de inventario corresponde
a la rama de producto. El trabajo sigue la rama H04 del PR. Código y pruebas
`e99705aa3a92347837ce9b1328e83b385ca4e4a8`. Sin cambios de manifiesto, otros módulos,
firmware, permisos ni flujos de trabajo. Véanse [uso y arquitectura](README.md)
y [cambios](CHANGELOG.md).

### Compilación y controles

Cloud Linux con Corretto 17.0.21.1, Gradle 8.7, AGP 8.5.2, SDK 34 y Build Tools 34.0.0.
Se preparó la cadena fuera del repositorio. Se ejecutó `bash build-android.sh`,
se amplió y repitió la parte JVM y se recompiló el ajuste final de ventana con
`gradle --offline :app:assembleDebug`. Advertencia de API obsoleta en MainActivity.
La primera prueba de diferenciación encontró la misma ruta armónica y diatónica.
Se ajustaron las cadencias y las penalizaciones de raíz repetida y se repitió la suite.

- H01 Score PASS, PlaybackClock 16 comprobaciones PASS y ChordTest 204 PASS.
- TransitionTest PASS en 5520 ms con `-Xmx32m` en la ejecución registrada.
  Incluye 41 616 pares directos ordenados, 204 pares con un intermedio y
  C → Am con los siete perfiles, AUTO, 0–16, regeneración y semillas distintas.
  No se cruzó cada pareja con todos los perfiles y longitudes.
- Se comprobaron fórmulas, inversiones, dos notas retenidas de C a Am,
  ausencia de cruces, entradas y bajas de voces, duplicación de fundamental,
  registro 36–72, extremos, límites de evento, duración y ceros de envolvente.
  PCM de 18 eventos a 40, 137 y 200 BPM de 1 190 700, 347 650 y 238 140 bytes.
  El límite de heap del proceso de pruebas no mide la memoria máxima en Android.
- Semilla 5, Armónico, de cero a tres intermedios produjo C → Am,
  C → E7 → Am, C → Fsus2 → E7 → Am y C → F7 → B♭ → E7 → Am.
  AUTO con semilla 42 produjo Cmaj7 → Bsus4 → E7 → Asus2 → C♯7 → F♯m9.
  Las referencias no están codificadas en el generador.

### APK de depuración

`FM1-CHORDS-0.1.4-alpha-H05-debug.apk` · 50 199 bytes · SHA-256
`fabd733dcbf1c1d5fdc3b210ceb234c0baf10e7741f62dfd6a73b41f20066e27`.
`unzip -tq`, `zipalign -c 4` y `apksigner verify --verbose --min-sdk-version 23 --print-certs`
correctos, v1 y v2. Certificado Android Debug SHA-256
`40e1975bf5f4313d195b86ad0b2c11f8aef5ca2d17f06b7c5ca8d70c8362a464`.
`aapt dump badging` y `aapt dump permissions` confirman versión 5, 0.1.4-alpha,
mínimo 23, destino 34 y sin permisos solicitados.

### Android e incidencias

Sin KVM. La imagen API 34 exigía más espacio para datos del disponible al iniciar.
Con disco disperso siguió offline en ADB y se detuvo. El emulador x86 API 23
sí completó el arranque por software. El primer intento de interfaz mostró
superposición de la barra de estado tras cerrar el selector. Se retiró el modo
inmersivo y se reinstaló la compilación corregida con `adb install -r`.
`adb shell am start -W -n com.josxtm.fm1chords/.MainActivity` devolvió
`Status: ok` y 4401 ms de TotalTime en esta máquina emulada.

Se inspeccionaron capturas PNG de `adb exec-out screencap -p` a 480 × 800,
240 dpi. Inicio a 80 BPM, apertura del selector, GENERAR a 41 BPM, Bucle,
reproducción de E7 y Am, REGENERAR en marcha (Fsus2 cambió a Fm),
pausa en E7, reinicio a C y salto con reanudación. El transporte continuó más
de un ciclo. La captura de E7 mostró cuatro voces y notas E, G♯, B y D.
`dumpsys meminfo` marcó PSS total de 14 165 KiB tras reiniciar, una muestra
puntual. El emulador notificó fotogramas omitidos y se ejecutó con `-no-audio`.
No certifica escucha, latencia, continuidad sin huecos ni ausencia de residuos.

Tras Inicio de Android y regreso a la tarea se observó el transporte pausado.
Se cambió la densidad del mismo emulador a 120 dpi (640 dp de ancho).
La vista de tablet y el diálogo conservaron ruta regenerada, tempo y bucle.
Se enviaron cambios rápidos de tempo y pulsaciones repetidas de regeneración.
La pantalla final mostró 57 BPM y el registro de fallos estaba vacío. No se
midió la latencia de cada orden ni se comprobó acústicamente su cancelación.
Prueba visual en vertical, sin hardware físico. Pendientes validación auditiva,
rendimiento en dispositivos reales y ejecución Android 34.

### FM1 Central Archive v1.4

APK y fichero de suma versionados en Dropbox, módulo CHORDS. Se descargaron
ambas copias y se verificaron con `cmp` y SHA-256. Estado HASH_VERIFIED.
Biblioteca central BLOCKED_ACCESS en Cloud. No se encontró el índice maestro
en Pages ni una interfaz autorizada para leer y escribir binarios de la Biblioteca.
PENDING_REPLICA. APK VALIDATED_SINGLE. El resultado de la verificación posterior
del paquete de fuentes, informe y capturas se registra en el PR sin publicar
enlaces privados. La aceptación del producto sigue pendiente.
