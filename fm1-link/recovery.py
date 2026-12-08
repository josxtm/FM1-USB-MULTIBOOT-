#!/usr/bin/env python3
"""Opt-in recovery supervisor for INTERNAL clock only; no automatic musical resume."""
import argparse
import json
import resource
import sys
import signal
import subprocess
import time
from pathlib import Path
from alsa_bridge import AlsaBridge, Session, verify_routes, validate_steppa_identities
from control import ControlSocket, RouteMonitor
from midi_engine import load_profile
from profile_store import normalize_profile,profile_from_status
from usb_router import validate_config

FAULTS=(OSError,RuntimeError,ValueError,subprocess.SubprocessError)

def sleep_interval(phase,deadline,now_ns):
    # Never busy-wait; preserve input polling cap even with a distant deadline.
    if phase!='ready':return .01
    if deadline is None:return .001
    return max(0,min(1_000_000,deadline-now_ns))/1e9

class Recovery:
    def __init__(self,profile,open_bridge,make_monitor,now=time.monotonic_ns):
        self.profile=normalize_profile(profile)
        if self.profile["master"]!="internal":
            raise ValueError("recovery mode requires internal clock")
        self.open_bridge,self.make_monitor,self.now=open_bridge,make_monitor,now
        self.bridge=self.monitor=self.session=None
        self.phase="waiting"
        self.reason="waiting for verified USB devices"
        self.revision=0
        self.retry_at=0
        self.recoveries=0
        self.shutdown_errors=[]
        self.unresolved_note_releases=0
        self.worker_started_ns=time.monotonic_ns()
        self.cpu_started_ns=time.process_time_ns()

    def status(self):
        if self.session is None:
            data=dict(master="internal",bpm=self.profile["bpm"],running=False,
                      routes=self.profile["routes"],recent=[],received=0,sent=0,
                      skipped_clock_ticks=0,held_notes=0,held_pedals=0,
                      profile_revision=self.revision)
            if "steppa" in self.profile:
                data["steppa"]=self.profile["steppa"]
        else:
            data=self.session.status()
        elapsed=max(1,time.monotonic_ns()-self.worker_started_ns)
        worker_cpu=100*(time.process_time_ns()-self.cpu_started_ns)/elapsed
        monitor_metrics=self.monitor.diagnostics() if self.monitor is not None and hasattr(self.monitor,"diagnostics") else None
        data["worker_diagnostics"]={"scope":"midi_worker_only","cpu_average_percent":worker_cpu,
            "peak_rss_kib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss if sys.platform=="linux" else None,
            "route_monitor":monitor_metrics}
        return dict(data,recovery_state=self.phase,recovery_reason=self.reason,
                    recovery_count=self.recoveries,shutdown_errors=list(self.shutdown_errors),
                    unresolved_note_releases=self.unresolved_note_releases)

    def remember(self):
        if self.session is not None:
            s=self.session.status()
            self.profile=normalize_profile(profile_from_status(s))
            self.revision=max(self.revision,s["profile_revision"])

    def detach(self):
        # Never send to a destination whose identity/subscriptions cannot be confirmed.
        bridge,monitor,session=self.bridge,self.monitor,self.session
        self.bridge=self.monitor=self.session=None
        if monitor is not None: monitor.close()
        if bridge is not None:
            try:
                if session is not None and self.phase=="ready":
                    try:
                        bridge.check()
                    except FAULTS:
                        self.shutdown_errors=["Unverified routes: stop/panic not sent; inspect instruments"]
                    else:
                        self.shutdown_errors=session.shutdown()
            finally:
                if session is not None and session.steppa is not None:
                    pending=len(session.steppa.active_notes)
                    if pending:
                        self.unresolved_note_releases+=pending
                        self.shutdown_errors.append(
                            f"{pending} release(s) unverified; inspect instrument before arming")
                    session.steppa.invalidate()
                bridge.close()

    def fault(self,exc):
        self.remember()
        self.detach()
        self.phase="waiting"
        self.reason=str(exc)[:180] or type(exc).__name__
        self.revision+=1
        self.recoveries+=1
        self.retry_at=self.now()+2_000_000_000

    def connect(self):
        bridge=monitor=None
        try:
            engine,clock=load_profile(self.profile)
            bridge=self.open_bridge(engine)
            monitor=self.make_monitor(bridge)
            monitor.start()
            monitor.assert_healthy()
            def send(role,message):
                try: bridge.send(role,message)
                except Exception as exc: raise RuntimeError('MIDI send failed') from exc
            session=Session(engine,clock,send)
            session.start(self.now(),autoplay=False)
            session.profile_revision=self.revision
            self.bridge,self.monitor,self.session=bridge,monitor,session
            self.phase="disarmed"
            self.reason=("USB verified; inspect instruments for unresolved releases before arming"
                         if self.unresolved_note_releases else
                         "USB verified; release keys and pedals, then arm manually")
        except FAULTS as exc:
            if monitor is not None: monitor.close()
            if bridge is not None: bridge.close()
            self.reason=str(exc)[:180] or type(exc).__name__
            self.retry_at=self.now()+2_000_000_000

    def step(self):
        if self.phase=="maintenance":return
        if self.session is None:
            if self.now()>=self.retry_at: self.connect()
            return
        try:
            self.monitor.assert_healthy()
            for role,msg in self.bridge.receive():
                self.monitor.assert_healthy()
                self.session.receive(role,msg,self.now(),forward=self.phase=="ready")
                if self.phase=="ready": self.session.tick(self.now())
            if self.phase=="ready": self.session.tick(self.now())
        except FAULTS as exc:
            self.fault(exc)

    def command(self,data):
        if not isinstance(data,dict): raise ValueError("invalid command")
        if data=={"action":"status"}: return self.status()
        if data.get("action")=="prepare_rebind":
            state=self.status()
            if (set(data)!={"action","expected_revision"} or
                type(data["expected_revision"]) is not int or
                data["expected_revision"]!=state["profile_revision"]):
                raise ValueError("refresh session before changing USB assignments")
            if self.phase=="maintenance":return state
            if state["running"] or state["held_notes"] or state["held_pedals"]:
                raise ValueError("stop transport and release keys and pedals")
            if self.session is not None and self.now()-self.session.last_musical<300_000_000:
                raise ValueError("release keys and pedals; wait 300 ms")
            self.remember()
            self.detach()
            self.phase="maintenance"
            self.reason="USB reassignment; MIDI worker disconnected"
            self.revision+=1
            return self.status()
        if self.session is None: raise ValueError("USB not verified")
        try:
            self.monitor.assert_healthy()
        except FAULTS as exc:
            self.fault(exc)
            raise ValueError("USB not verified") from exc
        if data.get("action")=="arm":
            if (set(data)!={"action","expected_revision"} or
                type(data["expected_revision"]) is not int or
                data["expected_revision"]!=self.session.profile_revision):
                raise ValueError("refresh recovery state before arming")
            if self.phase!="disarmed": raise ValueError("not awaiting arm")
            s=self.session
            if s.held or s.pedals or self.now()-s.last_musical<300_000_000:
                raise ValueError("release keys and pedals; wait 300 ms")
            try:
                # Verify freshly on explicit STEPPA arm, not on the hot path.
                if s.steppa is not None:
                    self.bridge.check()
                # Best effort reset only through newly verified destinations.
                if not s.jam_diagnostic:
                    s.emit(s.engine.receive("internal",(0xFC,)))
                    s.emit(s.panic_events())
            except FAULTS as exc:
                self.fault(exc)
                raise ValueError("arm failed; inspect instruments") from exc
            self.phase="ready"
            self.reason=""
            self.shutdown_errors=[]
            return self.status()
        if self.phase!="ready": raise ValueError("manual arm required")
        try:
            if data.get("action")=="apply_profile" and isinstance(data.get("profile"),dict) and "steppa" in data["profile"]:
                if isinstance(self.bridge, AlsaBridge):
                    validate_steppa_identities(self.bridge.state[1])
                    self.bridge.check()
            self.session.command(data,self.now())
        except ValueError:
            raise
        except FAULTS as exc:
            self.fault(exc)
            raise ValueError("session lost; check status") from exc
        return self.status()

    def close(self):
        self.detach()

def run_supervisor(bindings,profile,control_dir):
    bindings=validate_config(bindings)
    profile=normalize_profile(profile)
    if profile["master"]!="internal": raise ValueError("internal master only")
    import rtmidi
    supervisor=Recovery(profile,lambda engine:AlsaBridge(bindings,engine,rtmidi),
                       lambda b:RouteMonitor(lambda:verify_routes(b.scan(),b.state,b.virtual,b.expected)))
    stopping=False
    def stop(*_):
        nonlocal stopping
        stopping=True
    signal.signal(signal.SIGTERM,stop)
    signal.signal(signal.SIGINT,stop)
    control=ControlSocket(control_dir)
    try:
        while not stopping:
            supervisor.step()
            control.poll(supervisor.command)
            now=time.monotonic_ns()
            deadline=supervisor.session.clock.deadline() if supervisor.session is not None else None
            time.sleep(sleep_interval(supervisor.phase,deadline,now))
    finally:
        try: supervisor.close()
        finally: control.close()

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bindings",type=Path)
    parser.add_argument("profile",type=Path)
    parser.add_argument("--control-dir",type=Path,required=True)
    parser.add_argument("--run",action="store_true",required=True)
    args=parser.parse_args()
    bindings=validate_config(json.loads(args.bindings.read_text()))
    profile=normalize_profile(json.loads(args.profile.read_text()))
    if profile["master"]!="internal": parser.error("internal master only")
    run_supervisor(bindings,profile,args.control_dir)

if __name__=="__main__":
    main()
