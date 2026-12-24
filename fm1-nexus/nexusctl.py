#!/usr/bin/env python3
"""One fixed read-only entry point for FM1 NEXUS pilot N1–N5."""
import json
from pathlib import Path
import subprocess
import sys
ROOT=Path(__file__).resolve().parent
ROUTES={
 "core":"nexus.py",
 "history":"n2/nexus_history.py",
 "guide":"n3/guide_qa.py",
 "timing":"n4/timing_qa.py",
 "catalog":"n5/catalog.py",
}
def main(argv=None):
    args=list(sys.argv[1:] if argv is None else argv)
    if args in (["info"],["--help"],["-h"],[]):
        print(json.dumps({"schema":"fm1.nexus.cli/v1","version":"0.5.0-dev","status":"LOCAL_CANDIDATE",
             "groups":list(ROUTES),"usage":"nexusctl.py GROUP [group arguments]; GROUP --help",
             "execution_permission":"NOT_GRANTED","live_status":"UNKNOWN"},sort_keys=True))
        return 0
    group=args[0]
    if group not in ROUTES:
        print(json.dumps({"schema":"fm1.nexus.cli/v1","status":"REJECTED","reason":"unknown fixed group"}))
        return 2
    # Dispatch only to reviewed local CLI files, never paths or shell commands supplied by the caller.
    try:
        return subprocess.run([sys.executable,*["-O"]*bool(sys.flags.optimize),"-B",str(ROOT/ROUTES[group]),*args[1:]],timeout=45).returncode
    except (OSError,subprocess.TimeoutExpired):
        print(json.dumps({"schema":"fm1.nexus.cli/v1","status":"BLOCKED","reason":"local adapter unavailable"}))
        return 3
if __name__=="__main__":raise SystemExit(main())
