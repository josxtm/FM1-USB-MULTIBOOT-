"""Optional reproducibility step. Only the three fixed public release files."""
import hashlib
import json
from pathlib import Path
import subprocess

out = Path("corpus")
out.mkdir(exist_ok=True)
for meta in json.loads(Path("code/releases.json").read_text()):
    url = meta["asset"]
    if not url.startswith("https://github.com/"+meta["repo"]+"/releases/download/"):
        raise ValueError("source")
    p = out / Path(url).name
    data = p.read_bytes() if p.exists() else subprocess.check_output(
        ["curl", "-fsSL", "--proto", "=https", "--retry", "2", "--max-filesize", "2097152", url])
    if len(data) != meta["size"] or hashlib.sha256(data).hexdigest() != meta["sha256"]:
        raise ValueError(p)
    if not p.exists():
        with p.open("xb") as f:
            f.write(data)
    print(meta["sha256"], p)
