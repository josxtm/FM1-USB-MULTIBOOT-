"""Read the FM1 command inbox and observed packets at a consistent Git revision."""
import argparse
from datetime import datetime, timedelta
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

import auto_resolved_proof as proof
from cho.task_queue import reconcile_queue, write_queue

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
    dispatched = proof.generated(directory.parent.parent, edges, task_context, blob_id)
    require(not orders.keys() & dispatched.keys(), "order ID collision")
    for manual in orders.values():
        require(not manual["id"].startswith(("AR-TASK-", "AR-REVIEW-")), "reserved dispatch ID")
        if manual["action"] in {"resume-task", "directive"}:
            proof.check_spec(manual.get("result"))
            require(len(manual["targets"]) == 1 or "{node}" in manual["result"]["path"],
                    "each work recipient needs its own result path")
        if manual["action"] == "review-handoff":
            proof.load_seal(directory.parent.parent, manual["seal"])
    return {**orders, **dispatched}


def event_id(value):
    # These identifiers never form part of a path. Producers may namespace them.
    return (isinstance(value, str) and 0 < len(value) <= 96 and value.isprintable()
            and not any(char.isspace() for char in value))


def utc(value):
    instant = datetime.fromisoformat(value.replace("Z", "+00:00"))
    require("T" in value and instant.utcoffset() == timedelta(0), f"UTC required: {value}")
    return instant


def report(orders, edges, feeds, topology_blob, *, check_route=None, check_effect=None):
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
                    order = orders[key]
                    if order["action"] == "verify-route":
                        if check_route:
                            check_route(event["reference"], edge)
                    else:
                        require(check_effect is not None, "work proof verifier required")
                        if "review_id" in order:
                            require(state.get((order["review_id"], node), (None,))[0] == "completed",
                                    "handoff review must precede work closure")
                        check_effect(order, node, event)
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
    kb = directory.parent.parent
    effects = {}
    outbound = {}
    for key, order in orders.items():
        if order["action"] not in {"resume-task", "directive"}:
            continue
        for node in order["targets"]:
            effect = proof.published_result(kb, git, order, node)
            if not effect:
                continue
            effects[key, node] = effect
            target = order.get("deliver_to")
            if target:
                packet = "AR-DATA-" + hashlib.sha256((key + "/" + node).encode()).hexdigest()[:24]
                outbound[packet] = {**effect, "source": "kb", "target": target, "kind": "index",
                                    "edge_id": f"kb:{target}:index", "id": packet+"-sent",
                                    "packet_id": packet, "order_id": key, "state": "sent", "observer": "kb",
                                    "channel": "documentary-outbox", "evidence": effect["path"]}

    def check_effect(order, node, event):
        if order["action"] == "review-handoff":
            proof.validate_review(kb, order, event)
        else:
            effect = effects.get((order["id"], node))
            require(effect and all(effect[k] == event.get(k) for k in ("reference", "result_blob")),
                    "unknown, unrelated or unpublished work result")

    result = report(orders, edges, feeds, blob_id(data), check_route=check_route, check_effect=check_effect)
    for node, box in result["inboxes"].items():
        states = {o["id"]: o["state"] for o in box}
        for order in box:
            key = order["id"]
            effect = effects.get((key, node))
            if effect:
                order["published_result"] = effect
            if order["state"] == "completed":
                order["next_action"] = "closed"
            elif order.get("coordination", {}).get("eligibility", "eligible") != "eligible" and not effect:
                order["next_action"] = "hold"
            elif "review_id" in order and states.get(order["review_id"]) != "completed":
                order["next_action"] = "await_review"
            elif effect:
                order["next_action"] = "recover_receipt"
            else:
                order["next_action"] = "process"
    acknowledgements = set()
    for event in transfers:
        packet = event["packet_id"]
        if packet.startswith("AR-DATA-"):
            sent = outbound.get(packet)
            require(sent and event["state"] == "received" and
                    all(event.get(k) == sent[k] for k in ("edge_id","reference","result_blob")) and
                    utc(event["timestamp"]) >= utc(sent["timestamp"]) and packet not in acknowledgements,
                    "invalid or repeated delivery acknowledgement")
            acknowledgements.add(packet)
    result["deliveries"] = [{**event, "received": key in acknowledgements}
                            for key,event in outbound.items() if node_filter in {None,event["target"]}]
    result["packets"].extend(event for event in outbound.values() if node_filter in {None,event["target"]})
    result["packets"].extend(transfers)
    result["packets"].sort(key=lambda e: utc(e["timestamp"]))
    result["dashboard_commit"] = head
    return result


def chocor_reconciliation(observed):
    """Report concrete evidence gaps on existing tasks, never change their status.

    Only consume output of observe(), which validates the published effect,
    order completion and the receiver's acknowledgement against pinned Git.
    """
    rows = []
    for owner, orders in observed["inboxes"].items():
        for order in orders:
            context = order.get("coordination", {})
            effect = order.get("published_result")
            if (order["action"] != "resume-task" or not effect
                    or context.get("eligibility") != "eligible"
                    or context.get("task_status") not in {"pending", "in_progress"}):
                continue
            recipient = order.get("deliver_to")
            delivered = any(
                delivery["received"] is True and delivery["order_id"] == order["id"]
                and delivery["target"] == recipient
                and all(delivery[key] == effect[key] for key in ("reference", "result_blob"))
                for delivery in observed["deliveries"]
            )
            if order["state"] != "completed":
                state = "awaiting_work_receipt"
            elif recipient and not delivered:
                state = "awaiting_delivery_receipt"
            else:
                state = "review_task_closure"
            rows.append({"task_id": order["task_id"], "finding_id": context["finding_id"],
                         "request_id": context["request_id"], "owner": owner,
                         "order_id": order["id"], "task_status": context["task_status"],
                         "order_status": order["state"], "action": state,
                         "recipient": recipient, "delivery_received": delivered,
                         "result": effect})
    return {"scope": "Advisory only; no task or request is closed by this report.",
            "tasks": sorted(rows, key=lambda row: (row["task_id"], row["order_id"], row["owner"]))}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ref", required=True, help="Fetched fm1-dashboard-status revision")
    parser.add_argument("--node", help="Only show orders addressed to this recipient")
    parser.add_argument("--handoff", type=Path, help="Optional CHOA/CHOCOR handoff from Actions")
    parser.add_argument("--work", help="Recipient inbox, recoverable effects and incoming deliveries")
    parser.add_argument("--admit-base", help="Validate newly accepted assignments and handoffs for CI")
    parser.add_argument("--queue-dir", type=Path, help="Reconcile the existing queue with observed evidence")
    args = parser.parse_args()
    require(not args.queue_dir or (args.handoff and not (args.work or args.node)),
            "--queue-dir requires the full observer with --handoff")
    if args.admit_base:
        proof.admit_changes(args.admit_base, KB, task_context)
    result = observe(args.ref, node_filter=args.work or args.node)
    if args.handoff:
        result["handoff"] = handoff_evidence(args.handoff)
    if not (args.work or args.node):
        result["chocor_reconciliation"] = chocor_reconciliation(result)
    if args.work:
        result = {"inbox": result["inboxes"].get(args.work, []), "deliveries": result["deliveries"],
                  "dashboard_commit": result["dashboard_commit"]}
    elif args.node:
        result = result["inboxes"].get(args.node, [])
    if args.queue_dir:
        queue = json.loads((args.queue_dir / "chocor-task-queue.json").read_bytes())
        write_queue(args.queue_dir, reconcile_queue(queue, result))
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, TypeError, OSError, subprocess.CalledProcessError) as error:
        sys.exit(f"AUTO-RESOLVED: {error}")
