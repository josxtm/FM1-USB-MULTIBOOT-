"""Deterministic output helpers."""
import json
import os
import tempfile
from pathlib import Path


def write_text(path, text):
    """Local atomic publication; identical content needs no new write."""
    path = Path(path)
    raw = text.encode("utf-8")
    if path.exists() and path.read_bytes() == raw:
        return False
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent, prefix=".fm1-report-", delete=False) as stream:
            temporary = Path(stream.name)
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
    return True


def write_json(path, data):
    return write_text(path, json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def write_markdown(path, lines):
    return write_text(path, "\n".join([*lines, ""]))


def project_state(out, state):
    write_json(out / "project-state.json", state)
    lines = ["# Estado de proyectos", ""]
    for key, events in state["projects"].items():
        lines.extend([f"## {key}", ""])
        lines.extend(f"- {event['module']} · {event['version']} · {event['kind']} · "
                     f"{event['event_id']} · {event['reference']}" for event in events)
        if not events:
            lines.append("- Sin eventos registrados.")
        lines.append("")
    write_markdown(out / "project-state.md", lines)
