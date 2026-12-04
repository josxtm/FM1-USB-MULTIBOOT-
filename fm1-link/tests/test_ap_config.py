import configparser
import tempfile
import unittest
from pathlib import Path
from ap_config import render, generate
from profile_store import normalize_profile
import json

class APTests(unittest.TestCase):
    def test_profile(self):
        c=configparser.ConfigParser();c.read_string(render("a"*32,channel=11))
        self.assertEqual(c["wifi"]["mode"],"ap")
        self.assertEqual(c["wifi"]["band"],"bg")
        self.assertEqual(c["wifi"]["channel"],"11")
        self.assertEqual(c["ipv4"]["address1"],"10.42.17.1/24")
        self.assertEqual(c["ipv4"]["method"],"shared")
        self.assertFalse(c["connection"].getboolean("autoconnect"))
        self.assertEqual(c["wifi-security"]["key-mgmt"],"wpa-psk")
        self.assertEqual(c["ipv6"]["method"],"disabled")
    def test_invalid_inputs(self):
        for psk in ("short","a"*64,"a"*30+"\n"):
            with self.assertRaises(ValueError):render(psk)
        with self.assertRaises(ValueError):render("a"*30,"wlan0\n[evil]")
        with self.assertRaises(ValueError):render("a"*30,channel=True)
    def test_credentials_private_unique_no_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            a=generate(Path(tmp)/"a");b=generate(Path(tmp)/"b")
            self.assertEqual(a.stat().st_mode&0o777,0o700)
            for name in ("web-token","FM1-LINK.nmconnection"):
                self.assertEqual((a/name).stat().st_mode&0o777,0o600)
                self.assertNotEqual((a/name).read_bytes(),(b/name).read_bytes())
            with self.assertRaises(FileExistsError):generate(a)
    def test_shrub_example(self):
        f=Path(__file__).resolve().parents[1]/"profiles/shrub-163-dual.example.json"
        data=normalize_profile(json.loads(f.read_text()))
        self.assertEqual(len(data["routes"]),2)
        self.assertEqual(data["routes"][0]["cc_allow"],[16,17,18,19,64,71,74])

if __name__=="__main__":
    unittest.main()
