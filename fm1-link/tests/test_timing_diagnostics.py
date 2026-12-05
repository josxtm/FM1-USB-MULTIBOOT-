import unittest
from alsa_bridge import ClockTiming,Session
from midi_engine import Clock,Engine
from recovery import sleep_interval,Recovery
from control import RouteMonitor
from test_recovery import Bridge,Monitor,profile

class TimingTests(unittest.TestCase):
    def test_exact_due_timestamp_after_skip(self):
        c=Clock(125);c.start(0)
        self.assertIsNone(c.last_due_ns)
        c.poll(61_000_000)
        self.assertEqual(c.last_due_ns,60_000_000)
        self.assertEqual(c.skipped,3)
        c.set_tempo(100,62_000_000)
        self.assertIsNone(c.last_due_ns)
    def test_histogram_empty(self):
        d=ClockTiming().status()
        self.assertEqual(d["samples"],0)
        self.assertIsNone(d["p95_lateness_upper_ns"])
        self.assertIsNone(d["p95_interval_error_upper_ns"])
    def test_histogram_and_interval_error(self):
        t=ClockTiming()
        for i in range(100):
            due=i*20_000_000
            t.observe(due+(200_000 if i%2 else 100_000),due,0)
        d=t.status()
        self.assertEqual(d["samples"],100)
        self.assertEqual(d["p95_lateness_upper_ns"],200_000)
        self.assertEqual(d["interval_samples"],99)
        self.assertEqual(d["p95_interval_error_upper_ns"],100_000)
    def test_skip_not_counted_as_interval_error(self):
        t=ClockTiming()
        t.observe(0,0,0);t.observe(60_000_000,60_000_000,2)
        self.assertEqual(t.status()["interval_samples"],0)
        t.observe(80_200_000,80_000_000,2)
        self.assertEqual(t.status()["max_interval_error_ns"],200_000)
    def test_histogram_overflow_bounded(self):
        t=ClockTiming()
        for i in range(1000):t.observe(i*100_000_000+30_000_000,i*100_000_000,0)
        self.assertEqual(t.status()["p95_lateness_upper_ns"],30_000_000)
        self.assertEqual(len(t.bins),11)
        self.assertEqual(sum(t.bins),1000)
    def test_session_timing_and_reset(self):
        s=Session(Engine(),Clock(),lambda d,m:None)
        s.start(0,autoplay=False)
        s.tick(0)
        self.assertEqual(s.status()["clock_timing"]["samples"],0)
        s.command({"action":"start"},0)
        s.tick(100_000);s.tick(20_300_000)
        self.assertEqual(s.status()["clock_timing"]["samples"],2)
        self.assertEqual(s.status()["clock_timing"]["max_interval_error_ns"],200_000)
        s.command({"action":"bpm","bpm":100},21_000_000)
        self.assertEqual(s.status()["clock_timing"]["samples"],0)
        s.command({"action":"stop"},22_000_000)
        s.command({"action":"continue"},23_000_000)
        self.assertEqual(s.status()["clock_timing"]["samples"],0)
    def test_sleep_caps(self):
        self.assertEqual(sleep_interval("ready",None,0),.001)
        self.assertEqual(sleep_interval("ready",20_000_000,0),.001)
        self.assertEqual(sleep_interval("ready",500_000,0),.0005)
        self.assertEqual(sleep_interval("ready",10,20),0)
        for phase in ("waiting","disarmed","maintenance"):
            self.assertEqual(sleep_interval(phase,0,0),.01)
    def test_monitor_metrics_preserve_stale_detection(self):
        now=[0]
        def check():now[0]+=30_000_000
        m=RouteMonitor(check,now=lambda:now[0])
        self.assertIsNone(m.diagnostics()["last_duration_ns"])
        self.assertTrue(m.sample())
        self.assertEqual(m.diagnostics()["last_duration_ns"],30_000_000)
        self.assertEqual(m.diagnostics()["interval_ms"],250)
        now[0]=1_000_000_001
        with self.assertRaises(RuntimeError):m.assert_healthy()
    def test_worker_scope(self):
        r=Recovery(profile(),lambda engine:Bridge(),Monitor,now=lambda:0)
        d=r.status()["worker_diagnostics"]
        self.assertEqual(d["scope"],"midi_worker_only")
        self.assertGreaterEqual(d["cpu_average_percent"],0)
        self.assertIsNone(d["route_monitor"])

if __name__=="__main__":unittest.main()
