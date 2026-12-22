# SPDX-License-Identifier: MIT
"""No data blocks sent. Requires the external Adafruit library on PYTHONPATH."""
import time
import fm1proto as proto
import fm1update
from transport import Transport, RpcError

t = Transport()
try:
    print("initial", t.state())
    for method in ("getInfo", "getEngineState", "lcdHash"):
        print(method, sorted(t.call(method)))
    g = t.generation
    for args, code in [
        (dict(generation=g, data=[240, 1]), -32602),
        (dict(generation=g, data=[240]+[0]*8191+[247]), -32602),
        (dict(generation=g, data=[144, 256, 1]), -32602),
        (dict(generation=g-1, data=[248]), -32001),
        (dict(generation=g, timeoutMs=5001), -32602),
    ]:
        try:
            t.call("sendUsbMidi" if "data" in args else "recvUsbMidi", **args)
        except RpcError as exc:
            print("rejected", exc.code, str(exc))
            if exc.code != code:
                raise
        else:
            raise RuntimeError("expected rejection")
    time.sleep(1.2)
    link = fm1update.Link(t, fm1update.Clock())
    for i in range(2):
        identity = proto.identity(link.query(proto.CMD_IDENTITY))
        print("identity", identity)
        if identity != "FM-1_015":
            raise RuntimeError("unexpected identity")
        if i == 0:
            try:
                link.query(proto.CMD_CAPABILITY, ms=500)
            except fm1update.FM1Timeout:
                print("CAPABILITY timeout")
            else:
                print("CAPABILITY response")
    start = time.monotonic()
    if t.recv(50) is not None or t.lost:
        raise RuntimeError("unexpected message or disconnect")
    print("empty wait ms", round((time.monotonic()-start)*1000), t.state())
    link.send(proto.KICK)
    packet = link.read(1500)
    if not packet or packet[0] != proto.CMD_READ:
        raise RuntimeError("missing read request")
    req = proto.read_request(packet[1])
    print("CMD_READ", req, t.state())
    if req != (0, 0, 512) or t.lost:
        raise RuntimeError("unexpected request or lost USB")
    print("quit", t.call("quit"))
finally:
    t.close()
print("closed", t.lost)
