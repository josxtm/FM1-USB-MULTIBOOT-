"""Offline route planner. No external I/O, authorization, or emulation."""
from dataclasses import dataclass
from contract import ContractError
from trace_v2 import read_session

@dataclass(frozen=True)
class Route:
    device_id: str
    port: int
    instance_id: str
    profile_id: str
    backend: str

def plan_batch(lines, *, run_id, session_id, routes, max_events=64):
    """Validate a whole batch before planning. Synthetic fixtures only.
    Real captures require a separate authenticated admission/dispatch layer.
    """
    table = {}
    instances = set()
    for route in routes:
        if not isinstance(route, Route):
            raise ContractError("route_type")
        if route.backend not in ("FM1", "TD3"):
            raise ContractError("backend")
        for value in (route.device_id, route.instance_id, route.profile_id):
            if not isinstance(value, str) or not value.strip() or len(value)>128:
                raise ContractError("route_identity")
        if type(route.port) is not int or not 0 <= route.port < 65536:
            raise ContractError("route_port")
        key = (route.device_id, route.port)
        if key in table or route.instance_id in instances:
            raise ContractError("ambiguous_route")
        table[key] = route
        instances.add(route.instance_id)
        if len(table)>64:
            raise ContractError("route_quota")
    if not table:
        raise ContractError("no_routes")
    events = read_session(lines,run_id=run_id,session_id=session_id,
                          routes=set(table),max_events=max_events)
    result = []
    for event in events:
        if event["source"] != "SYNTHETIC":
            raise ContractError("real_dispatch_not_implemented")
        if event["direction"] != "TX":
            raise ContractError("rx_not_dispatch")
        route = table[(event["device_id"],event["port"])]
        result.append(dict(event=event,instance_id=route.instance_id,
                           profile_id=route.profile_id,backend=route.backend,
                           status="PLANNED_SYNTHETIC_ONLY"))
    return result
