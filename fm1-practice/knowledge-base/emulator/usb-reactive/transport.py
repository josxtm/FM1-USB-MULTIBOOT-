# SPDX-License-Identifier: MIT
"""Sequential WebSocket transport for the FM1 virtual host, cable zero."""
import json
import time

import websocket


class RpcError(OSError):
    def __init__(self, error):
        self.code = error["code"]
        super().__init__(error["message"])


class Transport:
    def __init__(self, port=18137, wait_ms=5000):
        self.ws = websocket.create_connection(
            f"ws://127.0.0.1:{int(port)}/", timeout=2, suppress_origin=True)
        self.seq = 0
        self.closed = False
        end = time.monotonic() + wait_ms / 1000
        try:
            while True:
                state = self.state()
                if state["state"] == "ready":
                    self.generation = state["generation"]
                    self.dropped = state["dropped"]
                    return
                if state["state"] in ("failed", "disabled", "no_midi"):
                    raise ConnectionError(state["state"])
                if time.monotonic() >= end:
                    raise TimeoutError(state["state"])
                time.sleep(0.01)
        except Exception:
            self.close()
            raise

    def call(self, method, **params):
        if self.closed:
            raise ConnectionError("closed")
        self.seq += 1
        self.ws.settimeout(2 + params.get("timeoutMs", 0) / 1000)
        try:
            self.ws.send(json.dumps(dict(jsonrpc="2.0", id=self.seq,
                                         method="FM1." + method, params=params)))
            reply = json.loads(self.ws.recv())
            if reply.get("id") != self.seq:
                raise ConnectionError("unexpected RPC id")
        except Exception as exc:
            self.close()
            raise ConnectionError("RPC disconnected") from exc
        if "error" in reply:
            raise RpcError(reply["error"])
        return reply["result"]

    def state(self):
        return self.call("getUsbMidiState")

    @property
    def lost(self):
        if self.closed:
            return True
        try:
            state = self.state()
            if (state["state"] != "ready" or state["generation"] != self.generation
                    or state["dropped"] != self.dropped):
                self.close()
        except OSError:
            self.close()
        return self.closed

    def send(self, sysex):
        if self.lost:
            raise ConnectionError("USB session lost")
        payload = list(sysex)
        try:
            result = self.call("sendUsbMidi", generation=self.generation, data=payload)
            accepted = result.get("accepted") if isinstance(result, dict) else None
            if type(accepted) is not int or accepted != len(payload):
                raise ConnectionError("USB admission mismatch; session aborted")
        except RpcError:
            raise
        except Exception:
            self.close()
            raise

    def recv(self, timeout_ms):
        """Return one complete SysEx or None. Ignore non-SysEx like the installer."""
        end = time.monotonic() + max(0, timeout_ms) / 1000
        while not self.lost:
            wait = min(5000, max(0, int((end - time.monotonic()) * 1000)))
            try:
                msg = self.call("recvUsbMidi", generation=self.generation,
                                timeoutMs=wait)["data"]
            except RpcError:
                if self.lost:
                    return None
                raise
            if msg and msg[0] == 240:
                return None if self.lost else bytes(msg)
            if time.monotonic() >= end:
                break
        return None

    def close(self):
        if not self.closed:
            self.closed = True
            self.ws.close(timeout=1)


def finder(port=18137):
    """For fm1update.Updater. Retry only while the virtual bus enumerates."""
    try:
        return [Transport(port, wait_ms=250)]
    except TimeoutError:
        return []
