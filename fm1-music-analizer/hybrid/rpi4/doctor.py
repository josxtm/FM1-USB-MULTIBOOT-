"""Informe de diagnóstico sin datos privados; solo biblioteca estándar."""
import json, os, platform, shutil, subprocess, sys
from pathlib import Path

def read(path):
    try:
        return Path(path).read_text().strip()
    except OSError:
        return None

def run(args):
    try:
        return subprocess.run(args, capture_output=True, text=True, timeout=5).stdout.strip() or None
    except (OSError, subprocess.TimeoutExpired):
        return None

def report():
    mem = {}
    for line in (read('/proc/meminfo') or '').splitlines():
        key, _, value = line.partition(':')
        if key in ('MemTotal', 'MemAvailable', 'SwapTotal', 'SwapFree'):
            mem[key] = value.strip()
    cgroup = {}
    for line in (read('/proc/self/cgroup') or '').splitlines():
        if line.startswith('0::'):
            relative = line[3:].lstrip('/')
            if '..' in Path(relative).parts:
                break
            root = Path('/sys/fs/cgroup') / relative
            for name in ('memory.current', 'memory.peak', 'memory.max', 'memory.swap.current', 'memory.swap.max', 'memory.events'):
                cgroup[name] = read(root / name)
    return {'version_informe': 1, 'arquitectura': platform.machine(), 'sistema': platform.system(),
            'kernel': platform.release(), 'python': platform.python_version(),
            'libc': list(platform.libc_ver()), 'memoria': mem,
            'almacenamiento_libre_bytes': shutil.disk_usage(Path.home()).free,
            'temperatura_miligrados_c': read('/sys/class/thermal/thermal_zone0/temp'),
            'throttling': run(['vcgencmd', 'get_throttled']),
            'servicio': run(['systemctl', '--user', 'is-active', 'fm1-analizer.service']),
            'cgroup_v2': cgroup,
            'advertencia': 'Lecturas locales no certifican compatibilidad física ni precisión musical.'}

if __name__ == '__main__':
    text = json.dumps(report(), ensure_ascii=False, indent=2) + '\n'
    if len(sys.argv) == 1:
        print(text, end='')
    elif len(sys.argv) == 3 and sys.argv[1] == '--output':
        fd = os.open(sys.argv[2], os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, 'w', encoding='utf-8') as f:
            f.write(text)
    else:
        raise SystemExit('Uso: doctor.sh [--output INFORME.json]')
