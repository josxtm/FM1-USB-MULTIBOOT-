"""Exact Workbench reactor reproduction recipe. Run from a fresh work directory with verified source/ and wasi-sdk-27.0-x86_64-linux/. No installation, publishing, or firmware execution."""
import hashlib, pathlib, subprocess
base=pathlib.Path.cwd()
src=base/'source'
sdk=base/'wasi-sdk-27.0-x86_64-linux'
# Linux translation of the pinned tools/Build-Web.ps1 Build-Simulator
# flags and ordinal source list. Never build hardware firmware or HTML.
names=sorted(p.relative_to(src).as_posix() for folder in ('app','web','third_party/synth')
    for p in (src/folder).rglob('*') if p.is_file() and p.suffix=='.c'
    and not p.relative_to(src).as_posix().startswith('app/board/'))
if not names or 'web/engine/Simulator.c' not in names:
    raise RuntimeError('missing reactor sources')
flags=['--sysroot='+str(sdk/'share/wasi-sysroot'),'-std=c11','-O2','-fwrapv',
    '-fno-fast-math','-ffp-contract=off','-DFM1_HOST_TEST','-DFM1_OPEN_WEB','-Wall','-Wextra','-Werror',
    '-Wno-unused-function','-Wno-array-parameter','-mexec-model=reactor']
flags += ['-I'+str(src/n) for n in ('web/engine','web/synth','third_party/synth','sdk/include','app/synth','app')]
flags += [str(src/n) for n in names]
flags += ['-Wl,--strip-all','-Wl,-z,stack-size=131072','-Wl,--initial-memory=4194304','-Wl,--max-memory=33554432']
expected='a62ea3c162750815e8b18b5760ba24c4b5e12fdcd690ce69c038c3c76f3c9b80'
hashes=[]
for i in range(2):
    out=base/('reactor-'+str(i)+'.wasm')
    subprocess.run([str(sdk/'bin/clang'),*flags,'-o',str(out)],check=True,timeout=150)
    raw=out.read_bytes()
    if raw[:8]!=b'\0asm\x01\0\0\0': raise RuntimeError('not WASM v1')
    digest=hashlib.sha256(raw).hexdigest(); hashes.append(digest)
    print('FM1_WORKBENCH_BUILD',i,len(raw),digest,flush=True)
print('FM1_WORKBENCH_REPRODUCTION', 'EXACT_MATCH' if hashes==[expected,expected] else 'DIFFERENT_CANDIDATE_NOT_ACCEPTED')
if hashes[0]!=hashes[1]: raise RuntimeError('nondeterministic output')
