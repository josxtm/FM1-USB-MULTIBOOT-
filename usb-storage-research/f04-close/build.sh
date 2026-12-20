#!/usr/bin/env bash
set -euo pipefail
D=$(cd "$(dirname "$0")" && pwd)
cargo build --locked -p fm1-soc --example lab
deps=target/debug/deps
rustc --edition=2021 --crate-type cdylib "$D/bridge.rs" -L dependency=$deps \
 --extern fm1_core="$(echo "$deps"/libfm1_core-*.rlib)" \
 --extern fm1_soc="$(echo "$deps"/libfm1_soc-*.rlib)" -o target/bridge.so
cargo test --locked -p fm1-soc --lib -- usb host audio midi fwsc::tests::container_counts_blocks_and_reads_the_identity the_flash_part_sets_the_fm1s_jedec_id --test-threads=1
