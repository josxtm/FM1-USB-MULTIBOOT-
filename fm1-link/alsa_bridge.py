#!/usr/bin/env python3
"""Experimental single-session ALSA bridge. No automatic start or reconnect."""
import argparse
import json
import signal
import time
import uuid
from pathlib import Path
from midi_engine import load_profile, DESTINATIONS
from usb_router import validate_config, resolve, snapshot, run, parse_listing

def bindings_state(config, snap, engine):
    devices, edges, sources, sinks = snap
    bound = resolve(config, devices)
    if set(bound) != set(config):
        raise ValueError("all three bindings required")
    inputs = {"minilab"}
    if engine.master != "internal":
        inputs.add(engine.master)
    if any(bound[r] not in sources for r in inputs) or any(bound[r] not in sinks for r in DESTINATIONS):
        raise ValueError("incorrect ALSA port direction")
    slots = {v["slot"] for v in config.values()}
    managed = {ep for ep,d in devices.items() if d["slot"] in slots}
    identities = {r:devices[ep] for r,ep in bound.items()}
    return bound, identities, managed, inputs

def verify_routes(snap, state, virtual, expected):
    devices, edges, _, _ = snap
    bound, identities, managed, _ = state
    if any(devices.get(ep) != identities[r] for r,ep in bound.items()):
        raise RuntimeError("USB identity changed; stop and rebind")
    slots = {v["slot"] for v in identities.values()}
    managed = managed | {ep for ep,d in devices.items() if d["slot"] in slots} | set(virtual)
    touching = {(a,b) for a,b in edges if a in managed or b in managed}
    if touching != expected:
        raise RuntimeError("ALSA subscriptions changed; stop and inspect")

class Session:
    def __init__(self,engine,clock,send):
        self.engine,self.clock,self.send=engine,clock,send
        self.last_external=None
        self.started=False
        self.closed=False

    def emit(self,events):
        for role,message in events:
            self.send(role,message)

    def start(self,now):
        if self.started or self.closed:
            raise RuntimeError("session already started or closed")
        self.started=True
        if self.engine.master=="internal":
            self.clock.start(now)
            self.emit(self.engine.receive("internal",(0xFA,)))

    def receive(self,role,message,now):
        if not self.started or self.closed:
            raise RuntimeError("session inactive")
        if role==self.engine.master and tuple(message) in ((0xF8,),(0xFA,),(0xFB,)):
            self.last_external=now
        self.emit(self.engine.receive(role,message))

    def tick(self,now):
        if not self.started or self.closed:
            return
        if self.engine.master=="internal":
            pulse=self.clock.poll(now)
            if pulse:
                self.emit(self.engine.receive("internal",pulse))
        elif self.engine.running and self.last_external is not None and now-self.last_external>1_000_000_000:
            raise RuntimeError("external MIDI clock lost")

    def shutdown(self):
        if self.closed:
            return []
        self.closed=True
        self.clock.stop()
        errors=[]
        # Best effort for each independent output, including after a send failure.
        events=[(d,(0xFC,)) for d in DESTINATIONS if d!=self.engine.master] if self.started else []
        if self.started:
            events+=self.engine.panic()
        for d,msg in events:
            try:
                self.send(d,msg)
            except Exception as exc:
                errors.append(str(exc))
        return errors

class AlsaBridge:
    def __init__(self,config,engine,rtmidi,scan=snapshot,command=run):
        self.scan,self.command=scan,command
        self.state=bindings_state(config,scan(),engine)
        self.ins,self.outs={},{}
        self.names={}
        self.expected=set()
        self.virtual=set()
        self.verified=False
        self.closed=False
        verify_routes(scan(),self.state,(),set())
        tag="FL-"+uuid.uuid4().hex[:12]
        try:
            for role in sorted(self.state[3]):
                port=rtmidi.MidiIn(rtmidi.API_LINUX_ALSA,tag,1024)
                self.ins[role]=port
                port.ignore_types(True,False,True)
                name=tag+"-in-"+role
                port.open_virtual_port(name)
                self.names[("in",role)]=name
            for role in DESTINATIONS:
                port=rtmidi.MidiOut(rtmidi.API_LINUX_ALSA,tag)
                self.outs[role]=port
                name=tag+"-out-"+role
                port.open_virtual_port(name)
                self.names[("out",role)]=name
            ports,_=parse_listing(command("-l"))
            endpoints={}
            for key,name in self.names.items():
                matches=[ep for ep,(card,label) in ports.items() if card is None and label==name]
                if len(matches)!=1:
                    raise RuntimeError("virtual port missing or ambiguous")
                endpoints[key]=matches[0]
            self.virtual=set(endpoints.values())
            bound=self.state[0]
            wanted={(bound[r],endpoints[("in",r)]) for r in self.ins}
            wanted|={(endpoints[("out",r)],bound[r]) for r in self.outs}
            for edge in sorted(wanted):
                verify_routes(scan(),self.state,self.virtual,self.expected)
                command(*edge)
                self.expected.add(edge)
            self.check()
        except BaseException:
            self.close()
            raise

    def check(self):
        self.verified=False
        verify_routes(self.scan(),self.state,self.virtual,self.expected)
        self.verified=True

    def send(self,role,message):
        if self.closed or not self.verified:
            raise RuntimeError("ALSA bridge is not verified")
        self.outs[role].send_message(list(message))

    def receive(self):
        # Bound each turn so a busy controller cannot starve the clock indefinitely.
        for role,port in self.ins.items():
            for _ in range(32):
                item=port.get_message()
                if item is None:
                    break
                yield role,item[0]

    def close(self):
        self.verified=False
        self.closed=True
        for port in (*self.ins.values(),*self.outs.values()):
            try:
                port.close_port()
            except Exception:
                pass
        self.ins.clear()
        self.outs.clear()

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bindings",type=Path)
    parser.add_argument("profile",type=Path)
    parser.add_argument("--run",action="store_true",help="explicitly enable live transport")
    args=parser.parse_args()
    config=validate_config(json.loads(args.bindings.read_text()))
    engine,clock=load_profile(json.loads(args.profile.read_text()))
    if not args.run:
        state=bindings_state(config,snapshot(),engine)
        verify_routes(snapshot(),state,(),set())
        print(json.dumps({"bindings":state[0],"master":engine.master,"mode":"preflight"}))
        return
    import rtmidi
    stop=False
    def request_stop(*_):
        nonlocal stop
        stop=True
    signal.signal(signal.SIGTERM,request_stop)
    signal.signal(signal.SIGINT,request_stop)
    bridge=AlsaBridge(config,engine,rtmidi)
    session=Session(engine,clock,bridge.send)
    try:
        session.start(time.monotonic_ns())
        next_check=time.monotonic_ns()+500_000_000
        while not stop:
            now=time.monotonic_ns()
            if now>=next_check:
                bridge.check()
                next_check=time.monotonic_ns()+500_000_000
            session.tick(time.monotonic_ns())
            for role,msg in bridge.receive():
                session.receive(role,msg,time.monotonic_ns())
                session.tick(time.monotonic_ns())
            time.sleep(0.001)
    finally:
        try:
            bridge.check()
        except Exception:
            pass  # do not send to unverified endpoints after topology change
        errors=session.shutdown()
        bridge.close()
        print(json.dumps({"skipped_clock_ticks":clock.skipped,"shutdown_errors":errors}),flush=True)

if __name__=="__main__":
    main()
