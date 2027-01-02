set -eu
d=build/eng/crates/fm1-eng/src/bin
python3 - "$d" <<'PY'
from pathlib import Path
import sys
d=Path(sys.argv[1])
s=(d/'l0trace.rs').read_text()
a=s.index('            // (perf mode stops')
b=s.index('            if ra.is_ok()',a)
s=s[:a]+'''            // TDL-009 diagnostic, DecBr ONLY. Align by reported guest instructions.
            assert_eq!(label,"DecBr");
            assert_eq!(ra.as_ref().unwrap().0,1);
            let budget=rb.as_ref().unwrap().0;
            assert!((1..=64).contains(&budget));
            for _ in 1..budget {
                ra=ca.run_fast(sa,1);
                assert_eq!(ra.as_ref().unwrap().0,1);
            }
'''+s[b:]
(d/'l0aligned.rs').write_text(s)
PY
export CARGO_TARGET_AARCH64_UNKNOWN_LINUX_GNU_LINKER=$PWD/build/port/zig-link
export RUSTFLAGS="-Ctarget-cpu=cortex-a53 -Cdebuginfo=0"
export CARGO_PROFILE_RELEASE_LTO=off
(cd build/eng; cargo build --offline --locked --release --target aarch64-unknown-linux-gnu -p fm1-eng --bin l0aligned)
PERF=1 KINDS=DecBr WALL=180 bash sim.sh l0aligned 2 0 /corpus/astra-0.1.fwsc /corpus/fm-kick-0.5.1.fwsc >logs/aligned.log 2>&1
echo $? >logs/aligned.exit
