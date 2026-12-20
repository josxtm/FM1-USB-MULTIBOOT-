"""Run a bounded QA process and publish its kernel high-water RSS and elapsed time."""
import os
import resource
import subprocess
import sys
import time
from pathlib import Path

mode = sys.argv[1]
if mode not in ('normal','optimized'):
    raise SystemExit('expected normal or optimized')
cwd = Path(__file__).resolve().parent
env = dict(os.environ, PYTHONPATH=str(cwd.parent/'f04-r8'), PYTHONOPTIMIZE='0', PYTHONDONTWRITEBYTECODE='1')
command = ['prlimit','--as=268435456','--fsize=1048576','--cpu=80',
           'timeout','--kill-after=2s','90s',sys.executable,'-B']
if mode == 'optimized':
    command.append('-O')
started = time.monotonic()
result = subprocess.run(command+['-m','unittest','-v','test_hardening'], cwd=cwd, env=env)
print(f'QA {mode}: exit={result.returncode} RSS_peak_KiB={resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss} elapsed_s={time.monotonic()-started:.3f}')
sys.exit(result.returncode)
