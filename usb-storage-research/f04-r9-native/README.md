# F04-R9 · transporte sintético Rust

Expediente aislado desde `862fdcd7f548292ef14ab8109be489f508f9c62b`. Rust 1.85.1, Linux x86_64, sin crates externos. Compilador y biblioteca estándar descargados como distribuciones oficiales y cotejados con SHA-256 del manifiesto de canal. [Toolchain](toolchain.txt).

`bot.rs` consume tramas locales de prueba y procesa CBW, CDB WRITE(10), fragmentos OUT, CSW provisional y reset. Cada resultado contiene CSW, LBA y payload listos para staging. En el ensayo sintético, el supervisor Python conserva exclusivamente la decisión de publicación, pines, validador FAT32, bloqueo y recibo. Un resultado de transporte no implica que la transacción se haya publicado. Cualquier ejecución con salida distinta de cero invalida toda su salida provisional.

No hay endpoint USB nativo conectado al invitado. USB real, STALL/sense, controladores e integración central quedan NOT_EXECUTED.

```bash
sha256sum -c SHA256SUMS
build_dir=$(mktemp -d)
rustc --edition=2021 -D warnings bot.rs -o "$build_dir/bot"
F04_HARDENING_DIR="$PWD/../f04-r9-hardening" F04_NATIVE_BIN="$build_dir/bot" \
  PYTHONDONTWRITEBYTECODE=1 prlimit --as=268435456 --fsize=1048576 \
  timeout --kill-after=2s 45s python3 -B -m unittest -v test_native
```

Repetir la compilación con `-O` para la variante optimizada. Resultados [debug](debug.log) y [optimizado](optimized.log): cinco métodos por compilación. Se reconstruye C desde los 14 comandos de AUD-008, se coteja con el lector independiente y se recupera el recibo del supervisor tras reapertura. Los controles negativos cubren opcode, rango, conteo, longitud, dirección, truncamiento, exceso, reset y presupuestos.
