"""Linux test-worker limits; not a sandbox for untrusted code."""
import os, resource, subprocess, sys

def limits():
    for key, n in [(resource.RLIMIT_AS, 1024*1024**2), (resource.RLIMIT_FSIZE, 1024**2), (resource.RLIMIT_CPU, 20), (resource.RLIMIT_NOFILE, 64), (resource.RLIMIT_CORE, 0)]:
        resource.setrlimit(key, (n,n))

def run(args, timeout=30):
    return subprocess.run([sys.executable,*args], preexec_fn=limits, timeout=timeout, capture_output=True, text=True)

if __name__ == '__main__':
    r=run(sys.argv[1:]); print(r.stdout,end=''); print(r.stderr,end='',file=sys.stderr); sys.exit(r.returncode)
