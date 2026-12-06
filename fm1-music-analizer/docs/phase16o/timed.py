"""Cronometra un hijo aislado; ru_maxrss en KiB en Linux."""
from pathlib import Path
import resource
import subprocess
import sys
import time

def run(log, command):
    start=time.perf_counter()
    r=subprocess.run(command,check=False)
    rss=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
    Path(log).write_text(f"{time.perf_counter()-start:.6f} {rss}\n")
    return r.returncode

if __name__ == "__main__":
    raise SystemExit(run(sys.argv[1],sys.argv[2:]))
