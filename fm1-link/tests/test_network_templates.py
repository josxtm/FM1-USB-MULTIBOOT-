import unittest
from pathlib import Path
from ap_config import ADDRESS, PORT

ROOT=Path(__file__).resolve().parents[1]
class NetworkTemplateTests(unittest.TestCase):
    def test_scoped_table_no_global_flush(self):
        rules=(ROOT/"network/fm1-link.nft").read_text()
        active="\n".join(x for x in rules.splitlines() if not x.lstrip().startswith("#"))
        self.assertIn("table inet fm1_link_guard",active)
        self.assertNotIn("flush ruleset",active)
        self.assertIn('iifname "wlan0" counter drop',active)
        self.assertIn('oifname "wlan0" counter drop',active)
        self.assertIn("hook forward",active)
        self.assertIn(f"ip daddr {ADDRESS} tcp dport {PORT} accept",active)
    def test_web_service_manual(self):
        s=(ROOT/"systemd/fm1-link-web.service").read_text()
        self.assertIn(f"--bind {ADDRESS} --port {PORT}",s)
        self.assertIn("Requires=fm1-link-recovery.service",s)
        self.assertIn("Restart=no",s)
        self.assertNotIn("[Install]",s)
        self.assertNotIn("--autostart",s)

if __name__=="__main__":
    unittest.main()
