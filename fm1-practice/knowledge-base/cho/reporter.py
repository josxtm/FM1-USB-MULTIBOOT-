"""Deterministic output helpers."""
import json


def write_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_markdown(path, lines):
    path.write_text("\n".join([*lines, ""]), encoding="utf-8")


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
