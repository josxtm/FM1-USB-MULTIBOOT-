import base64, tempfile, unittest, struct, zlib, json
from pathlib import Path
from unittest.mock import patch
from tutorial_studio import Tutorial, png_rgba

class FakeSession:
    expected_sha = "a"*64
    def __init__(self): self.color=0; self.calls=[]
    def call(self, method, **params):
        self.calls.append((method,params))
        if method=="pressButton": self.color=255
        return {"w":240,"h":240,"data":base64.b64encode(bytes([self.color,0,0,255])*57600).decode()}

class Tests(unittest.TestCase):
    def test_lossless(self):
        raw=bytes(range(256))*900
        png=png_rgba(240,240,raw)
        self.assertEqual(png[:8],b"\x89PNG\r\n\x1a\n")
        pos=8; chunks={}
        while pos<len(png):
            n=struct.unpack(">I",png[pos:pos+4])[0]
            tag=png[pos+4:pos+8]; data=png[pos+8:pos+8+n]
            self.assertEqual(zlib.crc32(tag+data)&0xffffffff,struct.unpack(">I",png[pos+8+n:pos+12+n])[0])
            chunks[tag]=data; pos+=12+n
        rows=zlib.decompress(chunks[b"IDAT"])
        self.assertEqual(b"".join(rows[i+1:i+961] for i in range(0,len(rows),961)),raw)
    def test_invalid_format(self):
        with self.assertRaises(ValueError): png_rgba(1,1,b"1234")
    def test_duplicate_and_transition(self):
        with tempfile.TemporaryDirectory() as d:
            s=FakeSession(); t=Tutorial(s,Path(d)/"out")
            a=t.capture("<script>"); self.assertEqual(a,t.capture("same"))
            with patch("tutorial_studio.time.sleep"): b=t.button("next",7)
            self.assertNotEqual(a,b)
            m=t.finish()
            self.assertEqual(len(m["frames"]),2); self.assertEqual(len(m["steps"]),3)
            self.assertEqual(m["coverage"],"scripted_partial")
            self.assertEqual(m["display"],"single_rpc_lcd_240x240")
            self.assertEqual(m["steps"][-1]["action"]["button"],"GLO")
            self.assertIn("&lt;script&gt;",(t.output/"tutorial.html").read_text())
            self.assertEqual(json.loads((t.output/"manifest.json").read_text()),m)
    def test_bad_button(self):
        with tempfile.TemporaryDirectory() as d:
            s=FakeSession(); t=Tutorial(s,Path(d)/"out")
            for invalid in (-1,14,40,41,999,True):
                with self.assertRaises(ValueError): t.button("bad",invalid)
            self.assertEqual(s.calls,[])
if __name__=="__main__": unittest.main()
