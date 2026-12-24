# Reproducción R2 (sin instalación del motor ni guest)

Fuentes upstream c782d1ea02d02b65b957e5b54378220f407d2886, delta R1 PR #284 HEAD 4c8297b94a1848996197d8788008cc7317b22be7. Mantener el origen intacto y preparar copia limpia; SHA de `Cargo.lock` ba68c14cb09def5850441b4077c3082b3951bed6d68c2ea695261811b9275665 y de parche 57b9d39b04f4af722ea2cc93dddfdb18042320cfce9e4d7db760d7a9b655bea0. `git apply --check` antes de `git apply`, verificar cinco fuentes con informe R1 y otra vez tras compilar.

Cadena privada: [manifest oficial Rust 1.100.1](https://static.rust-lang.org/dist/channel-rust-1.100.1.toml) y su .sha256; obtener `rustc`, `cargo` y `rust-std` x86_64-unknown-linux-gnu según `xz_url`/`xz_hash` del manifiesto verificado. Instalar exclusivamente bajo un directorio de trabajo mediante los instaladores oficiales `install.sh --prefix=<ruta privada> --disable-ldconfig`; no sudo, no modificar PATH global ni sistema. CP Rust exactos en evidencia. Adquirir paquetes Debian del snapshot configurado 20261221T000000Z, verificar InRelease con la keyring Debian ya instalada y Packages.xz contra su SHA256; `native-dependencies.json` registra 36 paquetes y pines. Extraer `.deb` con `dpkg-deb -x` en sysroot de trabajo, no instalar sistema. `cargo fetch --locked --target x86_64-unknown-linux-gnu` con CARGO_HOME privado; comprobar los 77 archivos `.crate` contra checksums de Cargo.lock. Luego desconectar adquisición de dependencias por modo offline. No asegurar reproducibilidad bit a bit entre anfitriones: distinta ruta/linker puede variar, se fija revisión, dependencia y comandos.

Comandos ejecutados (rutas relativas al entorno privado): exportar PATH que incluya `toolchain/bin`, `CARGO_HOME` y `CARGO_TARGET_DIR` a carpetas privadas, `CARGO_NET_OFFLINE=true`, `PKG_CONFIG_SYSROOT_DIR=<sysroot>`, `PKG_CONFIG_LIBDIR=<sysroot>/usr/lib/x86_64-linux-gnu/pkgconfig:<sysroot>/usr/share/pkgconfig`, `LIBRARY_PATH=<sysroot>/usr/lib/x86_64-linux-gnu`, `C_INCLUDE_PATH=<sysroot>/usr/include:<sysroot>/usr/include/x86_64-linux-gnu`. En checkout candidato:

```
cargo test --release --locked --offline -p fm1-soc --lib usb::tests
cargo test --release --locked --offline -p fm1-core --test pi32v2
cargo build --release --locked --offline -p fm1-live
cargo build --release --locked --offline -p fm1-emu
cargo test --release --locked --offline -p fm1-live --bin fm1-live panel::tests
```

Del test binario fm1-soc generado: filtro `usb::reactive::tests`; del fm1-live generado: `--exact remote::tests::a_part_of_the_lcd_is_inside_the_lcd` y `--exact remote::tests::the_hash_moves_with_any_pixel_and_base64_pads`. Ejecutables release: `--help` únicamente, comparar bytes con stock R1. Verificar manifiesto SHA256, tamaño, ELF, dependencias, fuente y estado de admisión. Los outputs no constituyen una admisión ni una licencia para utilizar firmware. No ejecutar el guest, no cambiar pines ni sustituir 0.6.0 hasta aceptación del entorno y Dirección.
