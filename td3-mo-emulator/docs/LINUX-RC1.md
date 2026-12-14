# Linux · TD-3-MO EMULATOR LAB v0.1.0-RC1

Candidata de código fuente para uso local sin interfaz gráfica. No hay publicación estable, instalador de sistema, servicio, plugin ni binario distribuido. Se ejecuta desde el directorio del proyecto. No se necesitan ROM, SDK, MIDI físico ni bibliotecas de audio. [Alcance de la validación](../evidence/TD3-CJ-002/README.md).

## 1. Preparar el entorno

Se probó en Debian 13 x86-64, Python 3.12.14, Git 2.56.1 y GNU g++ 14.2.0. Se requiere Python 3.12 o posterior, C++17 y arquitectura little-endian. Solo se usa la biblioteca estándar de Python. Si faltan herramientas en Debian 13, instalar los paquetes necesarios desde el gestor del sistema.

```sh
sudo apt-get update
sudo apt-get install ca-certificates git python3 g++ coreutils grep diffutils
python3 -V
g++ --version
git clone --single-branch --branch feat/td3-mo-codexjos-validation https://github.com/josxtm/FM1-USB-MULTIBOOT-.git
cd FM1-USB-MULTIBOOT-/td3-mo-emulator
python3 -m td3mo capabilities
```

Para reproducir el código ensayado después de que avance la rama se puede usar `git switch --detach afa7c7af084646b02e72fbce9765a3b1b8a7d4fe` en la copia nueva. Los registros de la validación se incorporaron en un commit documental posterior.

## 2. Compilar, probar y verificar

```sh
sh tools/validate_rc.sh output/validation
python3 -m tools.benchmark_native output/validation/build/native_voice --compare-export > output/validation/performance.json
```

El primer comando necesita un directorio de salida **nuevo**. Recupera los dos objetos Git de [LINK y FM1 Emulator Lab](TD3-DJ-001.md) desde `origin` si faltan y extrae solo los dos archivos Python en la salida. Comprueba SHA-256 antes de la importación. [El script de compilación](../tools/build_acid303.sh) recupera Acid-303 cuando falta `third_party/acid303`, comprueba revisión, limpieza y nueve blobs y compila el banco de pruebas y el adaptador. La primera ejecución necesita acceso a GitHub por HTTPS. Las siguientes pueden funcionar sin red si el checkout de Acid-303 y ambos objetos Git están disponibles localmente.

La prueba estricta ejecuta la suite normal y optimizada, rechaza fallos y omisiones, compara el ejecutable con el SHA-256 histórico y ejecuta las sesiones nativa y de referencia. Interop usa los pines independientes de [TD3-CJ-001](../evidence/TD3-CJ-001/README.md) y [TD3-DJ-001](TD3-DJ-001-evidence.json). Se cotejan WAV nativo y trazas. Los registros quedan en `normal.log`, `optimized.log`, `build/`, `sessions.sha256`, `native-interop.json` y `reference-interop.json`. El segundo comando mide cinco sesiones de dos segundos y dos exportaciones de 120 segundos.

Una variante del compilador, la biblioteca matemática o el enlazador puede producir huellas distintas. Si la reproducción estricta se detiene, conservar el registro y examinar la diferencia. No sustituir el pin por el hash del informe en discusión. Para repetir solo las pruebas con las fuentes ya extraídas y verificadas se puede ejecutar lo siguiente.

```sh
export TD3MO_NATIVE=output/validation/build/native_voice
export TD3_LINK_SOURCE=output/validation/midi_engine.py
export TD3_FM1_CONTRACT=output/validation/lab_contract.py
python3 -B -m unittest discover -s tests -v
PYTHONOPTIMIZE=1 python3 -O -B -m unittest discover -s tests -v
```

Sin `TD3MO_NATIVE` se omiten once pruebas de motor real. Sin las dos rutas externas se omiten otras dos. Un resultado con omisiones no valida la candidata.

## 3. Ejecutar una sesión

Para uso sin las pruebas de consumidores basta con `sh tools/build_acid303.sh third_party/acid303 output/local-build` y la ruta de ese ejecutable. Con el build del paso 2, ejecutar lo siguiente desde el laboratorio.

```sh
python3 -m td3mo.run fixtures/native.json output/toma --backend native \
  --executable output/validation/build/native_voice --prevent-clipping
python3 -m td3mo.interop output/toma fixtures/native.json \
  --expected-report-sha256 1dc2f52c65ddc28fb5c632cb96826fcdf302c160fdd42a9c1888e88eedb72811 \
  --expected-executable-sha256 25e4c3f2ebcf6bd4cfb7e9f4c215e1f5f61612bb22b7efc77e51f68b782bebd0
```

Los pines corresponden únicamente al patrón, revisión y build anteriores. La toma incluye `audio.wav`, `trace.json` y `report.json`. Para otras tomas se necesitan pines independientes propios. El verificador relee WAV y traza y coteja metadatos. No ejecuta el binario ni lee muestras F32 ausentes de la sesión. La elegibilidad del perfil FM1 v1 permanece desactivada.

## 4. Controlar el nivel

La salida nativa puede superar ±1. De forma predeterminada el exportador conserva la conversión anterior y avisa por stderr si recorta. Con `--prevent-clipping` y pico mayor que 1 aplica una ganancia constante de `0.98 / peak_f32` antes de redondear a PCM16. Registra la ganancia y el número original de muestras fuera de escala en `pcm_export`. El pico y la huella F32 describen la señal sin modificar. Si no hace falta atenuar, el informe y el WAV son idénticos a los de la exportación normal. Esta opción no corrige distorsión interna del circuito ni garantiza un techo de pico entre muestras.

## 5. Candidata consolidada TD3-RC1-INT-003
La guía y los resultados de arriba corresponden a CODEXJOS #251. Para el árbol consolidado usar la rama `feat/td3-mo-rc1-consolidated` y `sh tools/validate_rc.sh output/rc1-consolidated`. Esta versión exige 122 pruebas por modo, el recibo universal y los ensayos de pista con banco y ambos backends. La ejecución integral aún está pendiente. Véase [estado](../RC1-CONSOLIDATION.md).

## 6. Actualización INT-004
En la rama consolidada tools/validate_rc.sh requiere ahora 132 pruebas exactas, sin omisiones, por modo. La lectura del banco con DSP de referencia y la edición mediante BankPanel ya se han probado localmente; el render nativo de pistas y toda la puerta siguen pendientes. Véase [TD3-RC1-INT-004](TD3-RC1-INT-004.md).
