#!/usr/bin/env python3
"""Experimental single-session ALSA bridge. No automatic start or reconnect."""
import argparse
import json
import re
import signal
import time
import uuid
from collections import deque
from pathlib import Path
from midi_engine import load_profile, DESTINATIONS, NANOSECONDS, PPQN, validate_message
from control import RouteMonitor, ControlSocket
from profile_store import normalize_profile
from steppa_profile import SteppaGate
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
    if hasattr(engine,"steppa"):
        validate_steppa_identities(identities)
    return bound, identities, managed, inputs

def validate_steppa_identities(identities):
    if any(not str(d.get("generation","")).isdigit() or int(d["generation"]) < 1
           for d in identities.values()):
        raise ValueError("STEPPA requires the current USB generation")
    name=identities["minilab"]["port"]
    if re.search(r"(?<![a-z0-9])(?:mcu|hui|alv|daw|thru|din)(?![a-z0-9])",name,re.I):
        raise ValueError("STEPPA requires the enrolled musical MiniLab port")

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

class ClockTiming:
    """Bounded dispatch timing, not physical USB timing; reset on tempo/start."""
    LIMITS=(100_000,250_000,500_000,750_000,1_000_000,1_500_000,2_000_000,3_000_000,5_000_000,10_000_000)
    def __init__(self):
        self.bins=[0]*(len(self.LIMITS)+1)
        self.count=self.maximum=0
        self.jitter_bins=[0]*(len(self.LIMITS)+1)
        self.jitter_count=self.jitter_max=0
        self.previous=None

    def _record(self,bins,value):
        for i,limit in enumerate(self.LIMITS):
            if value<=limit:
                bins[i]+=1
                return
        bins[-1]+=1

    def observe(self,now,due,skipped):
        late=max(0,now-due)
        self._record(self.bins,late)
        self.count+=1
        self.maximum=max(self.maximum,late)
        if self.previous is not None and skipped==self.previous[2]:
            prev_now,prev_due,_=self.previous
            jitter=abs((now-prev_now)-(due-prev_due))
            self._record(self.jitter_bins,jitter)
            self.jitter_count+=1
            self.jitter_max=max(self.jitter_max,jitter)
        self.previous=(now,due,skipped)

    def _p95(self,bins,count,maximum):
        if not count:return None
        target=(95*count+99)//100
        total=0
        for limit,n in zip((*self.LIMITS,maximum),bins):
            total+=n
            if total>=target:return min(limit,maximum)

    def status(self):
        return {"scope":"software_pre_send_dispatch","samples":self.count,
                "p95_lateness_upper_ns":self._p95(self.bins,self.count,self.maximum),
                "max_lateness_ns":self.maximum if self.count else None,
                "interval_samples":self.jitter_count,
                "p95_interval_error_upper_ns":self._p95(self.jitter_bins,self.jitter_count,self.jitter_max),
                "max_interval_error_ns":self.jitter_max if self.jitter_count else None}

class Session:
    def __init__(self,engine,clock,send,allow_steppa=True):
        self.engine,self.clock,self.send=engine,clock,send
        self.allow_steppa=allow_steppa
        self.last_external=None
        self.started=False
        self.closed=False
        self.received=0
        self.sent=0
        self.recent=deque(maxlen=16)
        self.sequence=0
        self.held=set()
        self.pedals=set()
        self.last_musical=None
        self.profile_revision=0
        self.timing=ClockTiming()
        self.steppa=SteppaGate(engine.steppa) if hasattr(engine,"steppa") else None
        self.steppa_recent=deque(maxlen=16)

    @property
    def jam_diagnostic(self):
        return self.steppa is not None and self.steppa.mode=="jam-diagnostic"

    def panic_events(self):
        if self.steppa is None:
            return self.engine.panic()
        return [(role,(0x80 | ch,note,0)) for role,ch,note in sorted(self.steppa.active_notes)]

    def record(self,direction,role,message):
        if message[0] == 0xF8:
            return
        self.sequence+=1
        self.recent.append(dict(seq=self.sequence,direction=direction,role=role,bytes=list(message)))

    def send_tracked(self,role,message):
        self.send(role,message)
        if self.steppa is not None:
            self.steppa.delivered(role,message)

    def emit(self,events):
        if self.jam_diagnostic:
            return
        for role,message in events:
            self.send_tracked(role,message)
            self.sent+=1
            self.record('out',role,message)

    def start(self,now,autoplay=True):
        if self.started or self.closed:
            raise RuntimeError("session already started or closed")
        self.started=True
        self.last_musical=now
        if self.engine.master=="internal" and autoplay and not self.jam_diagnostic:
            self.clock.start(now)
            self.emit(self.engine.receive("internal",(0xFA,)))

    def receive(self,role,message,now,forward=True):
        if not self.started or self.closed:
            raise RuntimeError("session inactive")
        if role==self.engine.master and tuple(message) in ((0xF8,),(0xFA,),(0xFB,)):
            self.last_external=now
        # Legacy profiles retain the unmodified Engine path.
        if self.jam_diagnostic:
            data=validate_message(message)
            events=[]
            if role=="minilab" and data is not None and data[0]<0xF0:
                action=self.steppa.diagnostic(data,now) if forward else None
                if action is not None:
                    self.steppa_recent.append(action)
        else:
            events=self.engine.receive(role,message)
            if self.steppa is not None and role=="minilab" and message and message[0]<0xF0:
                action=self.steppa.local_transport(message,forward)
                if action=="stop" or (action=="start" and not self.engine.running):
                    self.command({"action":action},now)
                if forward and events:
                    events=self.steppa.normal_events(events)
        self.received+=1
        if role=='minilab' and message and message[0]<0xF0:
            self.last_musical=now
            kind=message[0]&0xF0
            channel=message[0]&15
            if kind in (0x80,0x90):
                key=(channel,message[1])
                if kind==0x90 and message[2]>0: self.held.add(key)
                else: self.held.discard(key)
            elif kind==0xB0 and message[1] in (64,66,69):
                key=(channel,message[1])
                if message[2]>=64: self.pedals.add(key)
                else: self.pedals.discard(key)
        if message:
            # Never include arbitrary SysEx or device-private payload in monitor.
            if message[0]<0xF0 or message[0] in (0xFA,0xFB,0xFC):
                self.record('in',role,tuple(message[:3]))
        if forward:
            self.emit(events)

    def tick(self,now):
        if not self.started or self.closed or self.jam_diagnostic:
            return
        if self.engine.master=="internal":
            pulse=self.clock.poll(now)
            if pulse:
                self.emit(self.engine.receive("internal",pulse))
                self.timing.observe(now,self.clock.last_due_ns,self.clock.skipped)
        elif self.engine.running and self.last_external is not None and now-self.last_external>1_000_000_000:
            raise RuntimeError("external MIDI clock lost")

    def status(self):
        result={"master":self.engine.master,"running":self.engine.running,
                "bpm":float(60*NANOSECONDS/(PPQN*self.clock.period)) if self.engine.master=="internal" else None,
                "skipped_clock_ticks":self.clock.skipped,
                "clock_timing":self.timing.status(),
                "received":self.received,"sent":self.sent,
                "held_notes":len(self.held),"held_pedals":len(self.pedals),
                "profile_revision":self.profile_revision,
                "routes":[dict(source=r.source,destination=r.destination,input_channel=r.input_channel,
                               output_channel=r.output_channel,kinds=list(r.kinds),cc_allow=list(r.cc_allow)) for r in self.engine.routes],
                "recent":list(self.recent)}
        if self.steppa is not None:
            result.update(steppa=self.engine.steppa, steppa_diagnostics={
                "mode":self.steppa.mode,"simulated_only":self.jam_diagnostic,
                "blocked":self.steppa.blocked,"recent":list(self.steppa_recent)})
        return result

    def command(self,data,now):
        if not self.started or self.closed:
            raise RuntimeError("session inactive")
        if not isinstance(data,dict) or not isinstance(data.get("action"),str):
            raise ValueError("invalid command")
        action=data["action"]
        if action=="apply_profile":
            if set(data)!={"action","profile","expected_revision"} or type(data["expected_revision"]) is not int:
                raise ValueError("invalid activation request")
            return self.apply_profile(data["profile"],data["expected_revision"],now)
        if action not in ("status","start","stop","continue","bpm","panic") or set(data)!=({"action","bpm"} if action=="bpm" else {"action"}):
            raise ValueError("unsupported command")
        if action=="status":
            return self.status()
        if self.jam_diagnostic:
            raise ValueError("JAM diagnóstico: ninguna salida MIDI")
        if action=="continue" and self.steppa is not None:
            raise ValueError("Continue no está acreditado para STEPPA")
        if action=="panic":
            self.emit(self.panic_events())
            return self.status()
        if self.engine.master!="internal":
            raise ValueError("transport and tempo controlled by external master")
        if action=="bpm":
            if type(data["bpm"]) not in (int,float):
                raise ValueError("BPM must be numeric")
            self.clock.set_tempo(data["bpm"],now)
            self.timing=ClockTiming()
        elif action=="stop":
            if self.engine.running:
                self.clock.stop()
                self.emit(self.engine.receive("internal",(0xFC,)))
                self.emit(self.panic_events())
            elif self.steppa is not None:
                # Live notes can exist while the transport is stopped.
                self.emit(self.panic_events())
        else:
            if self.engine.running:
                raise ValueError("stop before start or continue")
            self.clock.start(now)
            self.timing=ClockTiming()
            self.emit(self.engine.receive("internal",(0xFA if action=="start" else 0xFB,)))
        return self.status()

    def apply_profile(self,profile,expected_revision,now):
        if self.engine.master!="internal" or self.engine.running:
            raise ValueError("Detén el reloj interno antes de aplicar")
        if expected_revision!=self.profile_revision:
            raise ValueError("Perfil activo cambiado; actualiza el estado")
        candidate=normalize_profile(profile)
        if "steppa" in candidate and not self.allow_steppa:
            raise ValueError("STEPPA requires the recovery supervisor")
        if candidate["master"]!=self.engine.master:
            raise ValueError("Cambiar maestro requiere rearme manual")
        if self.held or self.pedals or now-self.last_musical<300_000_000:
            raise ValueError("Suelta teclas y pedales y espera 300 ms sin actividad")
        engine,clock=load_profile(candidate)
        # Clear the OLD channels before switching; no Start/Continue is emitted.
        # If a send fails the outer session shuts down; no partial profile commit.
        # Entering the diagnostic profile intentionally sends no traffic at all.
        if getattr(engine,"steppa",{}).get("mode")!="jam-diagnostic":
            self.emit(self.panic_events())
        if self.steppa is not None:
            self.steppa.invalidate()
        self.engine,self.clock=engine,clock
        self.steppa=SteppaGate(engine.steppa) if hasattr(engine,"steppa") else None
        self.steppa_recent.clear()
        self.timing=ClockTiming()
        self.profile_revision+=1
        return self.status()

    def shutdown(self):
        if self.closed:
            return []
        self.closed=True
        self.clock.stop()
        errors=[]
        if self.jam_diagnostic:
            self.steppa.invalidate()
            return errors
        # Best effort for each independent output, including after a send failure.
        events=[(d,(0xFC,)) for d in DESTINATIONS if d!=self.engine.master] if self.started else []
        if self.started:
            events+=self.panic_events()
        for d,msg in events:
            try:
                self.send_tracked(d,msg)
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
    parser.add_argument("--autostart",action="store_true",help="start internal clock immediately (opt-in)")
    parser.add_argument("--control-dir",type=Path,help="private local control socket directory")
    args=parser.parse_args()
    config=validate_config(json.loads(args.bindings.read_text()))
    engine,clock=load_profile(json.loads(args.profile.read_text()))
    if not args.run:
        state=bindings_state(config,snapshot(),engine)
        verify_routes(snapshot(),state,(),set())
        print(json.dumps({"bindings":state[0],"master":engine.master,"mode":"preflight"}))
        return
    if hasattr(engine,"steppa"):
        parser.error("STEPPA requires the recovery supervisor")
    if engine.master=="internal" and not args.autostart and not args.control_dir:
        parser.error("internal master requires --control-dir or explicit --autostart")
    import rtmidi
    stop=False
    def request_stop(*_):
        nonlocal stop
        stop=True
    signal.signal(signal.SIGTERM,request_stop)
    signal.signal(signal.SIGINT,request_stop)
    bridge=AlsaBridge(config,engine,rtmidi)
    monitor=RouteMonitor(lambda:verify_routes(bridge.scan(),bridge.state,bridge.virtual,bridge.expected))
    session=Session(engine,clock,bridge.send,allow_steppa=False)
    control=None
    try:
        if args.control_dir:
            control=ControlSocket(args.control_dir)
        monitor.start()
        monitor.assert_healthy()
        session.start(time.monotonic_ns(),autoplay=args.autostart)
        while not stop:
            monitor.assert_healthy()
            session.tick(time.monotonic_ns())
            if control:
                def handle(data):
                    monitor.assert_healthy()
                    return session.command(data,time.monotonic_ns())
            for role,msg in bridge.receive():
                monitor.assert_healthy()
                session.receive(role,msg,time.monotonic_ns())
                session.tick(time.monotonic_ns())
            if control:
                control.poll(handle)
            time.sleep(0.001)
    finally:
        monitor.close()
        if control:
            control.close()
        try:
            bridge.check()
        except Exception:
            pass  # do not send to unverified endpoints after topology change
        errors=session.shutdown()
        bridge.close()
        print(json.dumps({"skipped_clock_ticks":session.clock.skipped,"shutdown_errors":errors}),flush=True)

if __name__=="__main__":
    main()
