# Paquete experimental FM1-FLOW-HOST para futura SEQTIK STUDIO 2.0
No es APK de SEQTIK ni parche aplicable automáticamente. No cambia su repositorio. 
- CONTRACT.md: contrato versionado de frontera y criterios de admisión.
- adapter07.hpp / abi1-bounds.hpp: host experimental de proyecto, presets y transporte.
- harness.cpp: prueba Linux x86_64 independiente contra Rack original y fuente exacta perfil 0.5.0.
- EXAMPLE-16.flowproj: proyecto musical canónico, 16 instancias, patrón original SCORE-006, 704 bloques, 520 eventos, 32 overrides, sin muestras; EXAMPLE-16.json espejo legible.
- El proyecto se reabre en el harness, no se presenta como formato .seq real.

## Reproducción
Desde la raíz del kit, con toolchain y dependencias gratuitas fijadas en android/BUILD.md:
~~~sh
cargo build --frozen --lib --release
bash engine/configure.sh desktop
cmake --build target/desktop --target integration07 -j4
target/desktop/integration07 --generate target/rebuilt.flowproj
cmp target/rebuilt.flowproj integration/EXAMPLE-16.flowproj
target/desktop/integration07 "$FMX" "$X86" integration/EXAMPLE-16.flowproj target/reopened.flowproj
cmp integration/EXAMPLE-16.flowproj target/reopened.flowproj
~~~
Usa FMX/AOT privados ya custodiados (pines en CONTRACT); no se incluyen ni se permite cargar otros. El harness solo calcula valores en memoria para comparar, no genera audio ni WAV. Integración Android/DAW debe aplicar contrato mediante revisión autorizada, no ejecutar este host x86 como librería Android.
