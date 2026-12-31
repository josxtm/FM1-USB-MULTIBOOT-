# Compilación independiente ARM64

Linux x86-64, Java 21, keytool, Bash, ZIP, GCC 14, cabeceras OpenSSL para el banco, CMake 3.31.6, Ninja 1.11.1, Rust 1.90.0, cargo y Python 3.12. Ver [sumas de herramientas](tools.sha256). Dependencias gratuitas descargadas de Google y Maven Central. Respetar sus licencias. No se distribuyen SDK, NDK ni claves.

~~~sh
rustup target add aarch64-linux-android
cargo fetch --locked
export TOOLS="$HOME/fm1-build-tools"
mkdir -p "$TOOLS"
(
  cd "$TOOLS"
  for pkg in android-ndk-r27c-linux build-tools_r35_linux platform-35_r02
  do
    curl -fsSLO "https://dl.google.com/android/repository/$pkg.zip"
  done
  curl -fsSL https://repo.maven.apache.org/maven2/org/eclipse/jdt/ecj/3.39.0/ecj-3.39.0.jar -o ecj.jar
)
(cd "$TOOLS" && sha256sum -c "$OLDPWD/android/tools.sha256")
for pkg in android-ndk-r27c-linux build-tools_r35_linux platform-35_r02
do
  unzip -q "$TOOLS/$pkg.zip" -d "$TOOLS"
done
export NDK="$TOOLS/android-ndk-r27c"
export WAMR="$TOOLS/wamr"
export OBOE="$TOOLS/oboe"
git clone --depth 1 -b WAMR-2.4.1 https://github.com/bytecodealliance/wasm-micro-runtime "$WAMR"
git clone --depth 1 -b 1.9.3 https://github.com/google/oboe "$OBOE"
bash engine/verify-deps.sh
export LAB_KEY="$HOME/fm1-test-local.p12"
read -rs -p 'Contraseña local de prueba ' LAB_PASS
export LAB_PASS
bash android/build.sh
unset LAB_PASS
~~~

El script crea una clave RSA local si falta. Usa una contraseña de seis o más caracteres. No subas la clave al repositorio ni al archivo de entrega. Una recompilación con otra firma exige desinstalar previamente la copia de prueba y cambia su SHA-256. La APK de salida se encuentra en target. Se usaron NDK r27c, plataforma 35 rev. 2, Build Tools 35.0.0, ECJ 3.39.0 y API mínima 26. La preparación requiere red, la ejecución local del instrumento funciona con el archivo importado.

## Generar el AOT privado

Se necesita el JSON exacto. Los dos AOT son derivados del instrumento y deben permanecer fuera del árbol publicado. En Linux x86-64, con gh, tar y las variables anteriores, usa el compilador de la versión fijada.

~~~sh
export FMX=/ruta/privada/FM1_SYNTH_LAB_v1.fmx.json
export PRIVATE="$HOME/fm1-private"
umask 077
(
  cd "$TOOLS"
  gh release download WAMR-2.4.1 -R bytecodealliance/wasm-micro-runtime -p 'wamrc-2.4.1-x86_64-ubuntu-22.04.tar.gz'
  echo 'fb0c656f98613bdd9df7e67b653c6afc9ff8f090785dfe8edf56ceaeb7e9bacd  wamrc-2.4.1-x86_64-ubuntu-22.04.tar.gz' | sha256sum -c -
  tar xzf wamrc-2.4.1-x86_64-ubuntu-22.04.tar.gz
)
python3 engine/aot.py "$FMX" "$TOOLS/wamrc" "$PRIVATE"
export ARM="$PRIVATE/FM1-FLOW-LAB-002-0.3.0-aarch64.aot"
export X86="$PRIVATE/FM1-FLOW-LAB-002-0.3.0-x86_64.aot"
~~~

El script verifica el JSON, el WebAssembly descomprimido y wamrc antes de generar archivos. Se fijan CPU genérica, nivel 3, comprobaciones de memoria y pila en software y SIMD desactivado. Se verifica la huella resultante en cada arquitectura. Un AOT es código nativo de confianza. No desactives la verificación para probar binarios externos.

## Repetir pruebas

~~~sh
sha256sum -c SHA256SUMS
cargo test --release --frozen -- --test-threads=1
bash engine/bank.sh "$FMX" "$X86"
bash tests/check-native.sh "$FMX" "$ARM"
python3 engine/summary.py
~~~

El banco imprime una pasada de 1.000 bloques por carga, la toma larga de una pista WAMR y otra pasada de 1.001. Para repetir la tercera pasada tras compilar utiliza `target/desktop/bench "$FMX" "$X86" 1000`. El resumen lee las tres capturas publicadas. El control negativo de check-native pasa deliberadamente el AOT ARM a la herramienta x86-64 y espera un rechazo por huella. Para que el ensayo del paquete sea reproducible, check-native apunta a la APK de release. El script de compilación comprueba por separado la que se acaba de generar.

Para la comprobación funcional opcional, instala el destino Rust aarch64-unknown-linux-gnu. Extrae mediante dpkg-deb -x los paquetes de [entorno](../evidence/v3/environment.log) bajo un mismo directorio ARMQA. Linux-headers.deb corresponde a linux-libc-dev-arm64-cross 6.12.38-1cross1. Usa `export ARMQA=/ruta/absoluta` y `bash tests/arm.sh "$FMX" "$ARM"`. Se enlaza un ejecutable estático para Linux ARM64 y se ejecuta en QEMU user. No instala Android ni mide el rendimiento del teléfono.

El puente C de android/bridge.c y tests/jni.sh se conservan como referencia de 0.2.0. El enlace actual usa engine/audio.cpp. [Avisos de distribución](NOTICE.txt).

## 0.4.0 (diferencial)
Usar las mismas revisiones WAMR/Oboe, SDK35, NDK r27c, Rust 1.90.0 y ECJ 3.39.0. Alternativa verificada a checkout Git: archivos tar.gz de las revisiones exactas, denominados wamr.tgz y oboe.tgz, extraídos en carpetas separadas. export FLOW_DEP_ARCHIVES=/ruta/herramientas; engine/verify-archives.py verifica SHA de los archivos y relectura de todos los miembros, sin simular commit Git. Las rutas por checkout Git siguen soportadas. No distribuir herramientas, FMX, AOT ni claves. CARGO_TARGET_DIR puede fijarse a una ruta separada; engine/configure.sh enlaza esa biblioteca ARM64.

```sh
# variables TOOLS, NDK, WAMR, OBOE y firmante local según arriba
cargo build --frozen --lib --release
bash engine/configure.sh desktop
cmake --build target/desktop --target bench4 -j4
target/desktop/bench4 "$FMX" "$X86" 300
# Toma más larga de una combinación, e.g.
target/desktop/bench4 "$FMX" "$X86" 1500 32 4
bash android/build.sh
python3 tests/check_apk.py target/FM1-FLOW-LAB-003-0.4.0-arm64.apk "$FMX" "$ARM"
```

El host mide el bloque de render+mezcla sin reloj de audio; solo valores numéricos en memoria y CSV/log, no archivos de audio. Secuencial 1 emplea al productor; >1 usa trabajadores persistentes con Rack local. La optimización solo omite suma exacta de cero si no hay gates. 

## 0.4.1 compilación diferencial (recomendada)
Reutilizar exactamente APK 0.4.0 de custodia (SHA256 fijado por el script). La biblioteca ARM64 entera y NOTICE se extraen y cotejan byte a byte, sin recompilar DSP. Deben estar disponibles SDK35, build-tools35, ECJ 3.39.0 verificados con `tools.sha256`. Única APK:

~~~sh
export TOOLS=/ruta/herramientas
export BASE_APK=/ruta/privada/FM1-FLOW-LAB-003-0.4.0-arm64.apk
export LAB_KEY=/ruta/privada/sign-local.p12
read -rs -p 'Clave local de test: ' LAB_PASS; export LAB_PASS
bash android/build-041.sh
unset LAB_PASS
java -jar "$TOOLS/ecj.jar" -17 -proc:none -d target/bench-jvm android/BenchJournal.java tests/BenchJournalTest.java android/StreamMidi.java tests/MidiCheck.java
java -cp target/bench-jvm org.fm1.flowlab.BenchJournalTest
java -cp target/bench-jvm org.fm1.flowlab.MidiCheck
~~~
El script no distribuye la clave. Para prueba con nueva firma, la identidad lab41 coexiste con lab4; conserva instalaciones y exporta el historial a carpeta local. No se incluyen originales FMX/AOT ni binarios históricos en el nuevo expediente.

## 0.5.0 compilación
No utilizar build-041.sh: el JNI del scheduler ha cambiado y debe recompilarse wrapper ARM64 con WAMR/Oboe/Rust fijados. Mismas fuentes y pines que 0.4.1; scripts anteriores permanecen históricos. APK experimental independiente.
~~~sh
# TOOLS, NDK, WAMR, OBOE, CARGO_HOME, LAB_KEY y LAB_PASS como en secciones anteriores
export OUT="$PWD/target/FM1-FLOW-LAB-005-0.5.0-arm64.apk"
bash android/build.sh
python3 tests/check_apk.py "$OUT" "$FMX" "$ARM"
g++ -std=c++17 -pthread -Iengine tests/scheduler5.cpp -o target/scheduler5
target/scheduler5
bash engine/configure.sh desktop
cmake --build target/desktop --target bench5 -j4
target/desktop/bench5 "$FMX" "$X86" 500
# Solo 16/2, perfil ref/opt/afinidad y telemetría activada/desactivada:
target/desktop/bench5 "$FMX" "$X86" 1000 16 2 0 1
target/desktop/bench5 "$FMX" "$X86" 1000 16 2 1 1
target/desktop/bench5 "$FMX" "$X86" 1000 16 2 2 1
java -jar "$TOOLS/ecj.jar" -17 -proc:none -d target/bench-jvm android/BenchJournal.java tests/BenchJournalTest.java tests/BenchFocusTest.java android/StreamMidi.java tests/MidiCheck.java
java -cp target/bench-jvm org.fm1.flowlab.BenchJournalTest
java -cp target/bench-jvm org.fm1.flowlab.BenchFocusTest
java -cp target/bench-jvm org.fm1.flowlab.MidiCheck
~~~
El banco host no reproduce Oboe ni el hardware Android. No publicar los originales. Las métricas se leen por CSV/JSON, nombres previos conservados; perfil solicitado y efectivo distinguidos.

## 0.6.0
Recompilar wrapper ARM64/JNI con los mismos pins anteriores; `android/build.sh` (no usar build-041.sh histórico).
~~~sh
export OUT="$PWD/target/FM1-FLOW-LAB-006-0.6.0-arm64.apk"
bash android/build.sh
python3 tests/check_apk.py "$OUT" "$FMX" "$ARM"
bash engine/configure.sh desktop
cmake --build target/desktop --target bench6 pace6 -j4
target/desktop/bench6 "$FMX" "$X86"
target/desktop/pace6 "$FMX" "$X86"
g++ -std=c++17 -pthread -Iengine -I"$WAMR/core/iwasm/include" tests/realtime6.cpp -o target/realtime6
target/realtime6
g++ -std=c++17 -pthread -Iengine -I"$WAMR/core/iwasm/include" tests/trace_sim6.cpp -o target/trace_sim6
target/trace_sim6 target/sim6
python3 engine/decode-trace6.py target/sim6-producer.f6trace target/sim6-callback.f6trace --out target/sim6-decoded
java -jar "$TOOLS/ecj.jar" -17 -proc:none -d target/bench-jvm android/TraceFiles.java android/BenchJournal.java tests/BenchJournalTest.java tests/BenchFocusTest.java tests/RealtimeJournalTest.java android/StreamMidi.java tests/MidiCheck.java
java -cp target/bench-jvm org.fm1.flowlab.BenchJournalTest
java -cp target/bench-jvm org.fm1.flowlab.BenchFocusTest
java -cp target/bench-jvm org.fm1.flowlab.RealtimeJournalTest
java -cp target/bench-jvm org.fm1.flowlab.MidiCheck
# analizar ZIP físico local (no se sube audio):
python3 engine/decode-trace6.py /ruta/local/benchmark.zip --out target/physical-decoded
~~~

## 0.7.0
Recompilar wrapper/JNI con los mismos pins anteriores (selector fuente legacy050, cap escucha). android/build.sh como antes; no usar build-041.sh. Host independiente:
~~~sh
export OUT="$PWD/target/FM1-FLOW-LAB-007-0.7.0-arm64.apk"
bash android/build.sh
python3 tests/check_apk.py "$OUT" "$FMX" "$ARM"
cargo build --frozen --lib --release
bash engine/configure.sh desktop
cmake --build target/desktop --target integration07 -j4
target/desktop/integration07 --generate target/rebuilt.flowproj
cmp target/rebuilt.flowproj integration/EXAMPLE-16.flowproj
target/desktop/integration07 "$FMX" "$X86" integration/EXAMPLE-16.flowproj target/reopened.flowproj
g++ -std=c++17 -Iengine tests/audition07.cpp -o target/audition07 && target/audition07
java -jar "$TOOLS/ecj.jar" -17 -proc:none -d target/bench-jvm android/ListeningEvidence.java android/TraceFiles.java android/BenchJournal.java tests/BenchJournalTest.java tests/BenchFocusTest.java tests/RealtimeJournalTest.java tests/FinalCampaignTest.java android/StreamMidi.java tests/MidiCheck.java
java -cp target/bench-jvm org.fm1.flowlab.BenchJournalTest
java -cp target/bench-jvm org.fm1.flowlab.BenchFocusTest
java -cp target/bench-jvm org.fm1.flowlab.RealtimeJournalTest
java -cp target/bench-jvm org.fm1.flowlab.FinalCampaignTest
java -cp target/bench-jvm org.fm1.flowlab.MidiCheck
~~~
No genera audio fuera de tablet, no framework SEQTIK. OpenSSL SHA sólo harness host. Ver integration/CONTRACT.md.
