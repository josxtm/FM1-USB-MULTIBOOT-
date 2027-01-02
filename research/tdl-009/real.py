"""Verificar el corpus real desde dos procesos independientes."""
from pathlib import Path
import demo
import lab
from evidence import Journal, require
import sys
import json

db = Journal(sys.argv[1])
for i in range(len(lab.fwsc.CATALOG)):
    raw, meta = demo.sample(i)
    try:
        proof = lab.firmware(raw, meta)
    except lab.parser.Invalid as error:
        if str(error) != "TRIMMED_PADDING":
            raise
        proof = lab.firmware(raw, meta, allow_trim=True)
        require(not proof["strict_pass"], "expected omitted padding")
    print(meta["repo"], json.dumps(proof, sort_keys=True), db.commit(meta["sha256"], proof))
