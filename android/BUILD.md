# Compilación independiente ARM64

Linux x86-64, Java 21, keytool, Bash, ZIP, GCC para ensayos JNI locales, Rust 1.90.0, cargo y Python 3.12. Ver [sumas de herramientas](tools.sha256). Dependencias gratuitas descargadas de Google y Maven Central. Respetar sus licencias. No se distribuyen SDK, NDK ni claves.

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
export LAB_KEY="$HOME/fm1-test-local.p12"
read -rs -p 'Contraseña local de prueba ' LAB_PASS
export LAB_PASS
bash android/build.sh
unset LAB_PASS
~~~

El script crea una clave RSA local si falta. Usa una contraseña de seis o más caracteres. No subas la clave al repositorio ni al archivo de entrega. Una recompilación con otra firma exige desinstalar previamente la copia de prueba y cambia su SHA-256. La APK de salida se encuentra en target. Se usaron NDK r27c, plataforma 35 rev. 2, Build Tools 35.0.0, ECJ 3.39.0 y API mínima 26. La preparación requiere red, la ejecución local del instrumento funciona con el archivo importado.

El hilo de audio posee la instancia Wasmi y consume eventos de una cola limitada. Procesa 256 tramas por llamada y pasa estéreo F32 a AudioTrack. La app recorta a ±1 y atenúa a 0,32 en la salida de escucha. Esta protección está fuera del DSP. Las pruebas numéricas miden la salida anterior a esa etapa. Los avisos de terceros se incluyen en [NOTICE.txt](NOTICE.txt) y en los recursos APK.
