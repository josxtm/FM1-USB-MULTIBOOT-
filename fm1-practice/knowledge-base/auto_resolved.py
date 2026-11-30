"""Read the FM1 command inbox and observed packets at a consistent Git revision."""
import argparse
from datetime import datetime, timedelta
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

KB = Path(__file__).resolve().parent
ORDERS = KB / "auto-resolved" / "orders"
DATA = "dashboard/data/"
ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,95}")
SHA = re.compile(r"[a-f0-9]{40}")
PRIORITIES = ["urgent", "high", "normal", "low"]
PILOT = "GOD-TEST-001"
LEGACY_BLOB = "6db7a7ba56d05515296082aa6ed5d05afc328c5c"
STATES = {None: {"received", "blocked"}, "received": {"completed", "blocked"},
          "blocked": {"received"}, "completed": set()}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def blob_id(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


def items(table, key, context):
    require(isinstance(table, list), f"{context}: expected list")
    result = {}
    for item in table:
        name = item[key]
        require(isinstance(name, str) and name not in result, f"{context}: duplicate or invalid {name}")
        result[name] = item
    return result


def routes(topology):
    require(type(topology["schema"]) is int and topology["schema"] == 1, "topology schema")
    nodes = items(topology["nodes"], "id", "nodes")
    edges = items(topology["edges"], "id", "edges")
    for node in nodes:
        require(ID.fullmatch(node), f"invalid node: {node}")
    for edge in edges.values():
        source, target, kind = (edge[k] for k in ("source", "target", "kind"))
        require(source in nodes and target in nodes and edge["id"] == f"{source}:{target}:{kind}",
                f"invalid edge: {edge['id']}")
    return edges


def task_context(task_id, node, coordination):
    """Resolve an existing CHOCOR assignment without granting new authority."""
    def record(folder, key, identity):
        require(isinstance(key, str) and re.fullmatch(r"[a-z0-9][a-z0-9_-]*", key),
                f"invalid coordination ID: {key}")
        row = json.loads((coordination / folder / (key + ".json")).read_bytes())
        require(row[identity] == key, f"{folder}/{key}: wrong ID")
        return row

    task = record("tasks", task_id, "task_id")
    request = record("requests", task["request_id"], "request_id")
    dependencies = [record("requests", key, "request_id") for key in request["dependencies"]]
    waiting = [d["request_id"] for d in dependencies if d["status"] not in {"validated", "closed"}]
    if task["project"] != node:
        eligibility = "reassigned"
    elif (task["status"] not in {"pending", "in_progress"}
          or request["status"] not in {"pending", "accepted", "in_progress"}):
        eligibility = "inactive"
    elif waiting:
        eligibility = "waiting_dependencies"
    else:
        eligibility = "eligible"
    return {"eligibility": eligibility, "request_id": request["request_id"], "module": request["module"],
            "task_status": task["status"], "waiting_for": waiting, "finding_id": task.get("finding_id")}


def load_orders(directory, edges, coordination=None):
    require(directory.is_dir(), "order directory missing")
    orders = {}
    for path in sorted(directory.glob("*.json")):
        data = path.read_bytes()
        order = json.loads(data)
        key = order["id"]
        require(type(order["schema"]) is int and order["schema"] == 1 and
                ID.fullmatch(key) and key == path.stem and key not in orders, f"invalid order: {path}")
        targets = order["targets"]
        require(isinstance(targets, list) and targets and len(targets) == len(set(targets))
                and all(f"orders:{t}:order" in edges and t != "agenda" for t in targets),
                f"{key}: unknown, empty or duplicate destination")
        require(order["mode"] in {"once", "standing"} and order["priority"] in PRIORITIES and
                order["action"] in {"verify-route", "review-handoff", "resume-task", "directive"}, f"{key}: type")
        require(all(isinstance(order[k], str) and order[k].strip() for k in ("objective", "acceptance")),
                f"{key}: missing objective or acceptance")
        context = {}
        if order["action"] == "resume-task":
            require(len(targets) == 1 and order["mode"] == "once", f"{key}: one assigned task owner")
            context["coordination"] = task_context(order["task_id"], targets[0],
                                                   coordination or KB / "coordination")
        orders[key] = {**order, "blob": blob_id(data), **context}
    return orders


def event_id(value):
    # These identifiers never form part of a path. Producers may namespace them.
    return (isinstance(value, str) and 0 < len(value) <= 96 and value.isprintable()
            and not any(char.isspace() for char in value))


def utc(value):
    instant = datetime.fromisoformat(value.replace("Z", "+00:00"))
    require("T" in value and instant.utcoffset() == timedelta(0), f"UTC required: {value}")
    return instant


def report(orders, edges, feeds, topology_blob, *, check_route=None):
    packets, state, ids = [], {}, set()
    for node, events, legacy in feeds:
        require(isinstance(events, list), f"{node}: events must be a list")
        for event in events:
            key, stage = event["order_id"], event["state"]
            require(key in orders and node in orders[key]["targets"], f"{node}: wrong recipient for {key}")
            require(legacy == (key == PILOT) and (not legacy or node == "analyzer"),
                    f"{key}: wrong channel")
            edge = event["edge_id"]
            require(edge == f"orders:{node}:order" and edge in edges, f"{key}: wrong edge")
            require(event_id(event["id"]), f"{node}: invalid event ID")
            require((node, event["id"]) not in ids, f"{node}: repeated event ID")
            ids.add((node, event["id"]))
            when = utc(event["timestamp"])
            before, last_time = state.get((key, node), (None, None))
            require(stage in STATES[before] and (last_time is None or when >= last_time),
                    f"{node}/{key}: invalid transition {before} -> {stage}")
            require(isinstance(event["evidence"], str) and event["evidence"].strip(), f"{key}: evidence")
            if legacy:
                require(event["id"] == f"{key}-{stage}" and LEGACY_BLOB in event["evidence"],
                        f"{key}: pilot evidence")
            else:
                require(event["order_blob"] == orders[key]["blob"], f"{key}: order version mismatch")
                if stage == "completed":
                    require(SHA.fullmatch(event["reference"]), f"{key}: missing evidence SHA")
                    if check_route and orders[key]["action"] == "verify-route":
                        check_route(event["reference"], edge)
            state[key, node] = stage, when
            packets.append({**event, "source": "orders", "target": node, "kind": "order",
                            "channel": "pilot" if legacy else "status"})
    boxes = {}
    for order in sorted(orders.values(), key=lambda o: (PRIORITIES.index(o["priority"]), o["id"])):
        for node in order["targets"]:
            stage = state.get((order["id"], node), ("pending", None))[0]
            boxes.setdefault(node, []).append({**order, "state": stage})
    return {"schema": 1, "topology_blob": topology_blob, "inboxes": boxes,
            "packets": sorted(packets, key=lambda e: (utc(e["timestamp"]), e["target"]))}


def git(*args):
    return subprocess.check_output(["git", "-C", str(KB), *args])


def observe_transfers(node, records, edges, nodes):
    """Attribute each observation to the endpoint that published it."""
    require(isinstance(records, list), f"{node}: packets must be a list")
    observed = []
    for event in items(records, "id", node).values():
        edge = edges[event["edge_id"]]
        stage = event["state"]
        require(edge["kind"] != "order" and stage in {"sent", "received", "completed", "blocked"},
                f"{node}: invalid packet kind/state")
        endpoint = edge["source"] if stage == "sent" else edge["target"]
        require(node == endpoint or nodes[endpoint].get("parent") == node, f"{node}: wrong endpoint")
        require(event_id(event["id"]) and event_id(event["packet_id"]) and
                SHA.fullmatch(event["reference"]) and isinstance(event["evidence"], str)
                and event["evidence"].strip(), f"{node}: incomplete packet evidence")
        utc(event["timestamp"])
        observed.append({**event, "source": edge["source"], "target": edge["target"],
                         "kind": edge["kind"], "observer": node, "channel": "status"})
    return observed


def handoff_evidence(path):
    data = path.read_bytes()
    handoff = json.loads(data)
    require(handoff["schema"] == 1 and handoff["producer"] == "CHOA" and
            handoff["consumer"] == "CHOCOR" and SHA.fullmatch(handoff["source_commit"]),
            "expected a commit-bound CHOA/CHOCOR artifact")
    return {"edge_id": "choa:chocor:finding", "source_commit": handoff["source_commit"],
            "artifact_sha256": hashlib.sha256(data).hexdigest(),
            "findings": len(handoff["findings"]), "tracked": len(handoff["tracked_findings"]),
            "proposals": len(handoff["task_proposals"]), "state": "produced"}


def observe(ref, directory=ORDERS, node_filter=None):
    head = git("rev-parse", "--verify", "--end-of-options", ref + "^{commit}").decode().strip()
    paths = set(git("ls-tree", "--full-tree", "-r", "--name-only", head, "--", DATA).decode().splitlines())

    def read(path):
        return git("show", f"{head}:{DATA}{path}")

    data = read("god-mode-topology.json")
    topology = json.loads(data)
    edges = routes(topology)
    nodes = items(topology["nodes"], "id", "nodes")
    orders = load_orders(directory, edges)
    feeds = []
    transfers = []
    for node in sorted({e["target"] for e in edges.values() if e["kind"] == "order"} - {"agenda"}):
        if node_filter is not None and node != node_filter:
            continue
        path = f"status/{node}.json"
        if DATA + path in paths:
            status = json.loads(read(path))
            require(status["key"] == node and status["schema"] == 1, f"{path}: wrong owner/schema")
            feeds.append((node, status.get("auto_resolved_events", []), False))
            transfers.extend(observe_transfers(node, status.get("auto_resolved_packets", []), edges, nodes))
        if node == "analyzer" and DATA + "god-mode-events/analyzer.json" in paths:
            pilot = json.loads(read("god-mode-events/analyzer.json"))
            require(pilot["node"] == node and pilot["schema"] == 1, "pilot owner/schema")
            feeds.append((node, pilot["events"], True))
    verified = {blob_id(data): edges}
    historical_maps = set()

    def check_route(blob, edge):
        if blob not in verified:
            if not historical_maps:
                filename = DATA + "god-mode-topology.json"
                revisions = git("log", "--format=%H", head, "--", ":(top)" + filename)
                for revision in revisions.decode().splitlines():
                    objects = git("ls-tree", "--full-tree", revision, "--", filename).split()
                    if objects:
                        historical_maps.add(objects[2].decode())
            require(blob in historical_maps, f"{blob}: not a published topology on this branch")
            verified[blob] = routes(json.loads(git("cat-file", "blob", blob)))
        require(edge in verified[blob], f"{blob}: missing {edge}")

    if any(legacy and events for _, events, legacy in feeds):
        check_route(LEGACY_BLOB, "orders:analyzer:order")
    result = report(orders, edges, feeds, blob_id(data), check_route=check_route)
    result["packets"].extend(transfers)
    result["packets"].sort(key=lambda e: utc(e["timestamp"]))
    result["dashboard_commit"] = head
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ref", required=True, help="Fetched fm1-dashboard-status revision")
    parser.add_argument("--node", help="Only show orders addressed to this recipient")
    parser.add_argument("--handoff", type=Path, help="Optional CHOA/CHOCOR handoff from Actions")
    args = parser.parse_args()
    result = observe(args.ref, node_filter=args.node)
    if args.handoff:
        result["handoff"] = handoff_evidence(args.handoff)
    if args.node:
        result = result["inboxes"].get(args.node, [])
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, TypeError, OSError, subprocess.CalledProcessError) as error:
        sys.exit(f"AUTO-RESOLVED: {error}")
