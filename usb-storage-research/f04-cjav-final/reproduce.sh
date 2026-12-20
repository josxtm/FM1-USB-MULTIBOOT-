#!/usr/bin/env bash
# Start from a clean disposable checkout of pinned fm1-emu; never reuse an old output directory.
set -euo pipefail
umask 077
D=$(cd "$(dirname "$0")" && pwd)
test ! -e evidence
logs=$(mktemp -d ../f04-logs.XXXXXXXX)
{
    date -u +%FT%TZ
    git rev-parse HEAD
    rustc --version
    cargo --version
    cc --version | head -1
    python3 --version
    /usr/bin/python3 --version
    bwrap --version
    for key in cpu.max memory.max pids.max; do
        if test -r "/sys/fs/cgroup/$key"; then echo "$key $(cat "/sys/fs/cgroup/$key")"; fi
    done
    df -B1 --output=size,avail .
    bwrap --unshare-all --as-pid-1 --new-session --die-with-parent --clearenv --cap-drop ALL \
      --ro-bind /usr /usr --symlink usr/lib /lib --symlink usr/lib64 /lib64 --remount-ro / -- /usr/bin/true
    echo 'PASS bwrap preflight'
    bash "$D/setup.sh"
    bash "$D/build.sh"
} 2>&1 | sed -e "s|$PWD|<emu>|g" -e 's/ *$//' | tee "$logs/f04-build.log"
python3 -B "$D/run.py" 2>&1 | tee "$logs/f04-execution.log"
cp "$logs"/f04-{build,execution}.log evidence/
(cd evidence && sha256sum * > ../evidence.sha256 && sha256sum -c ../evidence.sha256)
