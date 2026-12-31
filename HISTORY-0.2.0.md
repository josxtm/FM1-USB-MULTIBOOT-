# FM1-FLOW-LAB-001 · 0.2.0

Prototipo autónomo para ensayos físicos de FM1 SYNTH LAB con Wasmi 0.47.2. La verificación del instrumento original en Linux acreditó 30 parámetros y 16 voces independientes. Se observaron bloques tardíos. La versión Android está compilada y firmada, pendiente de ejecutar en un teléfono.

[Descargar APK ARM64](release/FM1-FLOW-LAB-001-0.2.0-arm64.apk) · [Informe técnico](REPORT-0.2.0.md) · [Huellas](SHA256SUMS) · [Registro de dirección](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/264)

## Prueba física

1. Utiliza Android 8 o posterior, ABI arm64-v8a y un volumen inicial bajo. Copia al teléfono la APK y el archivo privado FM1_SYNTH_LAB_v1.fmx.json sin editar. Compara la huella de la APK con el informe. Instala la versión de prueba con el instalador del dispositivo o mediante `adb install release/FM1-FLOW-LAB-001-0.2.0-arm64.apk`. La clave de laboratorio no es una clave de producción.
2. Activa modo avión, abre FM1 Flow Lab, pulsa **Abrir FMX**, elige el archivo local y pulsa **Iniciar**. La aplicación exige coincidencia binaria SHA-256. El original y el HTML permanecen fuera del paquete. Sin el archivo la aplicación no genera audio. La app no guarda una copia persistente.
3. Pulsa las notas para mantenerlas o soltarlas. Prueba 1, 4, 8 y 16 teclas durante un minuto por carga. **Soltar 16** libera las teclas de la pantalla. **Silenciar** detiene el motor. Al salir de la aplicación el audio se detiene.
4. Prueba los 30 controles y **Barrido** para automatizar el corte del filtro. Al parar el barrido vuelve el valor del deslizador. Para un teclado externo, conecta el controlador antes de pulsar **MIDI**. Se usa el puerto de salida 0 del primer dispositivo con salida. Los canales se combinan. CC 20–49 controlan los parámetros 0–29. CC 120 y 123 detienen el motor.
5. Anota SoC, API, versión, ruta, volumen, tasa efectiva de salida, notas activas, tiempo, bloques tardíos, máximo en µs y cortes indicados por AudioTrack. Los contadores son acumulativos desde **Iniciar**. Para comparar cargas, detén y reinicia. Registra además ruido, latencia, recuperación tras pausa y notas atascadas. No dar por aprobado el tiempo real a partir de la mediana.

## Reproducción del banco offline

Instala Rust 1.90.0, Python 3.12 con NumPy 2.3.5 y las herramientas indicadas en [Android](android/BUILD.md). Descarga una vez las dependencias con `cargo fetch --locked` tras instalar el destino ARM64. Conserva la caché. Los comandos siguientes se ejecutan desde la raíz con FMX apuntando al original.

~~~sh
export FMX=/ruta/privada/FM1_SYNTH_LAB_v1.fmx.json
sha256sum -c SHA256SUMS
cargo test --release --frozen -- --test-threads=1
CARGO_PROFILE_RELEASE_PANIC=abort cargo build --release --frozen --lib --bins
target/release/fm1-flow-lab "$FMX"
OPENBLAS_NUM_THREADS=1 python3 measure.py "$FMX" voices automate fx soak
bash tests/jni.sh "$FMX"
python3 tests/check_apk.py release/*.apk "$FMX"
~~~

El banco publica medidas numéricas. La CLI requiere el original local. Nunca se emplea un WAV. Los ensayos de polifonía y efectos usan ajustes temporales mediante el ABI. El código de síntesis permanece intacto.

[Revisión inicial y licencias](HISTORY-0.1.0.md) · [Cambios](CHANGELOG.md) · [Incidencias](KNOWN_ISSUES.md) · [Siguientes criterios](ROADMAP.md)
