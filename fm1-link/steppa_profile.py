"""STEPPA 1.0.1 policy for LINK. No device I/O, mapper writes or SysEx."""
from types import MappingProxyType

VERSION = "1.0.1"
SCHEMA = "fm1-link-steppa/1"
JAM_TTL_NS = 2_000_000_000
ROLES = ("fm1_a", "fm1_b")


def integer(value, low, high):
    return type(value) is int and low <= value <= high


def validate(policy, routes, master):
    if (not isinstance(policy, dict)
            or set(policy) != {"schema", "firmware", "mode", "transport", "jam"}
            or policy["schema"] != SCHEMA or policy["firmware"] != VERSION
            or master != "internal"):
        raise ValueError("STEPPA 1.0.1 needs a versioned profile and one internal master")
    mode = policy["mode"]
    transport, jam = policy["transport"], policy["jam"]
    if not isinstance(transport, list) or not isinstance(jam, list):
        raise ValueError("invalid STEPPA bindings")
    if mode == "normal" and not jam:
        mixer_roles = set()
        for route in routes:
            if (route.input_channel > 14 or route.output_channel > 14
                    or not set(route.kinds) <= {128, 144, 176}
                    or not set(route.cc_allow) <= {111}
                    or (route.cc_allow and 176 not in route.kinds)
                    or (route.output_channel == 10 and route.cc_allow)):
                raise ValueError("reserved STEPPA channel or unsupported message")
            if route.cc_allow:
                if route.destination in mixer_roles:
                    raise ValueError("only one mixer button per destination")
                mixer_roles.add(route.destination)
        actions = set()
        keys = set()
        if len(transport) > 2:
            raise ValueError("too many STEPPA transport bindings")
        for row in transport:
            if (not isinstance(row, dict) or set(row) != {"channel", "cc", "action"}
                    or not integer(row["channel"], 1, 14) or not integer(row["cc"], 0, 119)
                    or row["action"] not in ("start", "stop")
                    or row["action"] in actions
                    or (row["channel"], row["cc"]) in keys
                    or any(r.input_channel == row["channel"] for r in routes)):
                raise ValueError("invalid or overlapping STEPPA transport binding")
            keys.add((row["channel"], row["cc"]))
            actions.add(row["action"])
    elif mode == "jam-diagnostic" and not routes and not transport:
        keys = set()
        if len(jam) > 32:
            raise ValueError("too many JAM diagnostic bindings")
        for row in jam:
            if (not isinstance(row, dict)
                    or set(row) != {"channel", "number", "kind", "role", "action", "encoding"}
                    or not integer(row["channel"], 1, 16) or not integer(row["number"], 0, 127)
                    or row["role"] not in ROLES
                    or row["action"] not in ("observe-knob", "observe-button", "observe-note")
                    or (row["kind"], row["encoding"], row["action"]) not in (
                        ("cc", "absolute", "observe-knob"),
                        ("cc", "relative-twos-complement", "observe-knob"),
                        ("cc", "edge", "observe-button"),
                        ("note", "edge", "observe-note"))
                    or (row["kind"], row["channel"], row["number"]) in keys):
                raise ValueError("invalid or overlapping JAM diagnostic binding")
            keys.add((row["kind"], row["channel"], row["number"]))
    else:
        raise ValueError("STEPPA normal and JAM diagnostic bindings must be separate")


class SteppaGate:
    """Session-scoped edge tracking; diagnostics have no route to a MIDI sink."""
    def __init__(self, policy):
        self.mode = policy["mode"]
        self.generation = object()
        self.transport = {(r["channel"], r["cc"]): r["action"] for r in policy["transport"]}
        self.jam = {(128 if r["kind"] == "note" else 176, r["channel"], r["number"]):
                    MappingProxyType(dict(r)) for r in policy["jam"]}
        self.confirmed = {}
        self.edges = {}
        self.active_notes = set()
        self.mixer_down = set()
        self.blocked = 0

    def confirm_simulated(self, role, generation, version, mode, now):
        """For offline replay only. Never called by HTTP, ALSA or a saved profile."""
        if (self.mode != "jam-diagnostic" or generation is not self.generation
                or role not in ROLES or version != VERSION or mode != "jam"
                or type(now) is not int or now < 0):
            return False
        since, until = self.confirmed.get(role, (0, 0))
        if not since <= now < until:
            self.edges = {key: held for key, held in self.edges.items() if held != role}
        self.confirmed[role] = (now, now + JAM_TTL_NS)
        return True

    def invalidate(self):
        self.generation = object()
        self.confirmed.clear()
        self.edges.clear()
        self.active_notes.clear()
        self.mixer_down.clear()

    def diagnostic(self, data, now):
        kind = data[0] & 240
        if kind not in (128, 144, 176):
            return None
        key = (128 if kind == 144 else kind, (data[0] & 15) + 1, data[1])
        row = self.jam.get(key)
        if row is None:
            return None
        role = row["role"]
        since, until = self.confirmed.get(role, (0, 0))
        if not since <= now < until:
            self.blocked += 1
            self.edges.pop(key, None)
            return None
        value = data[2]
        encoding = row["encoding"]
        if encoding == "edge":
            pressed = (value >= 64 if kind == 176 else kind == 144 and value > 0)
            if pressed == (key in self.edges):
                return None
            if pressed:
                self.edges[key] = role
            else:
                self.edges.pop(key)
            value = "press" if pressed else "release"
        elif encoding == "relative-twos-complement":
            if value == 0:
                return None
            value = value if value < 64 else value - 128
        return {"role": role, "action": row["action"], "value": value}

    def normal_events(self, events):
        for role, message in events:
            kind = message[0] & 240
            if kind in (128, 144):
                key = (role, message[0] & 15, message[1])
                pressed = kind == 144 and message[2] > 0
                if pressed == (key in self.active_notes):
                    continue
                if pressed:
                    self.active_notes.add(key)
                # Keep the note pending until the sink accepts its release.
            elif kind == 176:
                # The only optional performance CC is the documented mixer toggle.
                # A fixture-configured button is high on press, low on release.
                key = (role, message[0] & 15)
                if message[2] < 64:
                    self.mixer_down.discard(key)
                    continue
                if key in self.mixer_down:
                    continue
                self.mixer_down.add(key)
                message = (message[0], 111, 127)
            yield role, message

    def delivered(self, role, message):
        kind = message[0] & 240
        if kind == 128 or (kind == 144 and message[2] == 0):
            self.active_notes.discard((role, message[0] & 15, message[1]))

    def local_transport(self, data, forward):
        if data[0] & 240 != 176:
            return None
        key = (176, (data[0] & 15) + 1, data[1])
        action = self.transport.get(key[1:])
        if action is None:
            return None
        if data[2] < 64:
            self.edges.pop(key, None)
        elif key not in self.edges:
            self.edges[key] = "transport"
            if forward:
                return action
        return None
