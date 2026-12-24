#!/usr/bin/env python3
"""Single local CLI entry point for NEXUS 1.0.0-pre2 candidate."""
import json
from pathlib import Path
import subprocess
import sys
ROOT=Path(__file__).resolve().parents[2]
GROUPS=("core","history","guide","timing","catalog","envelope","doctor")
def main(argv=None):
    args=list(sys.argv[1:] if argv is None else argv)
    if args in ([],["info"],["--help"],["-h"]):
        print(json.dumps({"schema":"fm1.nexus.cli/v1-draft","version":"1.0.0-pre2",
          "status":"LOCAL_CANDIDATE","groups":GROUPS,"usage":"nexus_v1.py GROUP [group arguments]",
          "production_admission":"NOT_GRANTED","live_status":"UNKNOWN"},sort_keys=True));return 0
    if args[0] not in GROUPS:
        print(json.dumps({"schema":"fm1.nexus.cli/v1-draft","status":"REJECTED","reason":"unknown fixed group"}));return 2
    if args[0]=="envelope":cmd=[str(ROOT/"v1/envelope.py"),*args[1:]]
    elif args[0]=="doctor":cmd=[str(Path(__file__).with_name("doctor.py")),*args[1:]]
    else:cmd=[str(ROOT/"nexusctl.py"),*args]
    try:return subprocess.run([sys.executable,*["-O"]*bool(sys.flags.optimize),"-B",*cmd],timeout=45).returncode
    except (OSError,subprocess.TimeoutExpired):
        print(json.dumps({"schema":"fm1.nexus.cli/v1-draft","status":"BLOCKED","reason":"local adapter unavailable"}));return 3
if __name__=="__main__":raise SystemExit(main())
