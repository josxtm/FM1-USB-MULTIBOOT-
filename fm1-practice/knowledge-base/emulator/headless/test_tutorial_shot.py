import tempfile
import unittest
import json
from pathlib import Path
from tutorial_shot import HEADER, ENGINE, FIRMWARE, KEYS, DURATION, convert_ppm, import_shot
from tutorial_studio import digest

class ShotTests(unittest.TestCase):
    def fixture(self, root):
        source=root/"source"
        (source/"frames").mkdir(parents=True)
        (source/"work").mkdir()
        a=HEADER+bytes([0,10,255])*57600
        b=HEADER+bytes([255,0,10])*57600
        files={}
        def write(name,data):
            (source/name).write_bytes(data)
            files[name]={"bytes":len(data),"sha256":digest(data)}
        for i in range((DURATION+15)//16):
            write(f"frames/{i:06}.ppm",a if i<125 else b)
        write("work/lcd.ppm",b)
        write("engine.log",b"synthetic fixture only")
        (source/"manifest.json").write_text(json.dumps({"mode":"FULL_SYSTEM","engine_sha256":ENGINE,"firmware_sha256":FIRMWARE,"exit":0,"duration_ms":DURATION,"keys":KEYS,"usb":False,"files":files}))
        return source

    def test_exact_rgb_conversion(self):
        raw=HEADER+bytes([10,32,255])*57600
        self.assertEqual(convert_ppm(raw),bytes([10,32,255,255])*57600)
        with self.assertRaises(ValueError): convert_ppm(raw+b"X")

    def test_timeline(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            source=self.fixture(root)
            result=import_shot(source,root/"out")
            self.assertEqual(result["frame_count"],282)
            self.assertEqual(len(result["frames"]),2)
            self.assertEqual(result["transitions"][1]["nominal_ms"],2000)
            self.assertEqual(result["execution_attestation"],"not_independently_verified")

    def test_tampering(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            source=self.fixture(root)
            (source/"frames/000125.ppm").write_bytes(b"bad")
            with self.assertRaises(ValueError): import_shot(source,root/"out")
            self.assertFalse((root/"out").exists())

if __name__=="__main__": unittest.main()
