import random
import unittest
from fractions import Fraction
from midi_engine import Clock,Engine,Route,validate_message,DESTINATIONS,TRANSPORT

class ReferenceClock:
    """R19 clock algorithm retained as independent regression oracle."""
    def __init__(self,bpm):
        self.period=Fraction(60_000_000_000,24)/Fraction(str(bpm))
        self.origin=None
        self.index=self.skipped=0
    def start(self,t):
        self.origin=t
        self.index=self.skipped=0
    def deadline(self):
        return None if self.origin is None else self.origin+round(self.period*self.index)
    def poll(self,t):
        deadline=self.deadline()
        if deadline is None or t<deadline:return None
        last=max(self.index,int(Fraction(t-self.origin)/self.period))
        if self.origin+round(self.period*(last+1))<=t:last+=1
        self.skipped+=last-self.index
        self.index=last+1
        return (0xF8,)
    def stop(self):
        self.origin=None
    def set_tempo(self,bpm,t):
        if self.origin is not None:
            self.origin=max(t,self.deadline());self.index=0
        self.period=Fraction(60_000_000_000,24)/Fraction(str(bpm))

class ReferenceEngine(Engine):
    def receive(self,source,message):
        data=validate_message(message)
        if data is None:return []
        if data[0] in TRANSPORT:return self.transport(source,data[0])
        return [(r.destination,out) for r in self.routes
                if r.source==source and (out:=r.transform(data)) is not None]

def full_routes():
    return [Route("minilab",d,ch,ch,kinds=(128,144,160,176,192,208,224),cc_allow=(1,64,74))
            for ch in range(1,17) for d in DESTINATIONS]

class OptimizationTests(unittest.TestCase):
    def test_rounding_exact(self):
        for bpm in (40,80,125,137,160,200,240,"137.125","199.999999"):
            c=Clock(bpm)
            for i in (*range(100),100000,1000000000):
                self.assertEqual(c._offset(i),round(c.period*i))
    def test_half_even_ties(self):
        c=Clock(160)
        # 160 BPM -> 15,625,000 ns exact; exercise the generic rational tie branch.
        c._set_period(Fraction(21,2))
        self.assertEqual([c._offset(i) for i in range(5)],[0,10,21,32,42])
    def test_random_poll_equivalence(self):
        rng=random.Random(8271)
        for bpm in (40,125,137,240,"125.5","123.456789"):
            a,b=Clock(bpm),ReferenceClock(bpm)
            a.start(123456789);b.start(123456789)
            for i in range(3000):
                t=a.deadline()+rng.choice((-1,0,1,700000,100000000))
                self.assertEqual(a.poll(t),b.poll(t))
                self.assertEqual((a.index,a.skipped,a.deadline()),(b.index,b.skipped,b.deadline()))
    def test_tempo_and_restart_equivalence(self):
        a,b=Clock(137),ReferenceClock(137)
        a.start(100);b.start(100)
        for i,bpm in enumerate((40,240,"125.5",137)*50):
            t=a.deadline()+i*100
            a.poll(t);b.poll(t)
            a.set_tempo(bpm,t);b.set_tempo(bpm,t)
            self.assertEqual((a.deadline(),a.period),(b.deadline(),b.period))
        a.stop();b.stop()
        self.assertEqual(a.poll(999999999999),b.poll(999999999999))
        a.start(0);b.start(0)
        self.assertEqual(a.poll(1),b.poll(1))
    def test_full_channel_matrix_equivalence(self):
        rng=random.Random(42)
        routes=full_routes();rng.shuffle(routes)
        for master in ("internal","minilab","fm1_a","fm1_b"):
            a,b=Engine(routes,master),ReferenceEngine(routes,master)
            for source in ("internal","minilab","fm1_a","fm1_b"):
                for ch in range(16):
                    for kind in (128,144,160,176,192,208,224):
                        for value in (0,1,64,74,119,127):
                            msg=(kind|ch,value) if kind in (192,208) else (kind|ch,value,100)
                            self.assertEqual(a.receive(source,msg),b.receive(source,msg))
                for msg in ((248,),(250,),(251,),(252,),(254,),(240,1,247)):
                    self.assertEqual(a.receive(source,msg),b.receive(source,msg))
                    self.assertEqual(a.running,b.running)
    def test_empty_and_sparse_routes(self):
        for routes in ([],full_routes()[::5]):
            a,b=Engine(routes),ReferenceEngine(routes)
            for ch in range(16):
                self.assertEqual(a.receive("minilab",(144|ch,60,100)),b.receive("minilab",(144|ch,60,100)))

if __name__=="__main__":unittest.main()
