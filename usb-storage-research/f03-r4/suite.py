"""Run each libtest separately. Supply executables printed by cargo test --no-run."""
import concurrent.futures, subprocess, sys
def run(job):
    exe, test = job
    try:
        p = subprocess.run([exe, '--exact', test], capture_output=True, text=True, timeout=180)
        ok = p.returncode == 0 and '1 passed' in p.stdout
        print(test, 'PASS' if ok else (p.returncode, p.stdout, p.stderr), flush=True)
        return ok
    except subprocess.TimeoutExpired:
        print(test, 'TIMEOUT', flush=True)
        return False

jobs = [(exe, line[:-6]) for exe in sys.argv[1:]
        for line in subprocess.check_output([exe,'--list'], text=True).splitlines()
        if line.endswith(': test')]
with concurrent.futures.ThreadPoolExecutor(2) as pool:
    passed = sum(pool.map(run, jobs))
print('passed', passed, 'total', len(jobs))
sys.exit(not jobs or passed != len(jobs))
