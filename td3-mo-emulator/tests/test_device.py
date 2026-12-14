import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from td3mo.device import VirtualDevice, DEFAULT_CONFIG, canonical
from td3mo.virtual import frame, ACK, NAK, empty_payload


class DeviceTests(unittest.TestCase):
    def setUp(self):
        self.d = VirtualDevice()

    def test_identity(self):
        for cmd, data, reply in [(4,b'',frame(5,b'P0DTD\x00')), (6,b'',frame(7,b'TD-3\x00')), (8,b'\x00',frame(9,bytes([0,2,0,1])))]:
            self.assertEqual(self.d.exchange(frame(cmd,data)),reply)

    def test_all_config_setters(self):
        for cmd, data in [(14,[1,3,7]),(15,[24]),(17,[12,0]),(18,[0]),(20,[1]),(25,[0]),(26,[3]),(27,[2]),(28,[127])]:
            self.assertEqual(self.d.exchange(frame(cmd,bytes(data))),ACK)
        self.assertEqual(self.d.exchange(frame(0x75)),frame(0x76,bytes([3,7,24,12,0,1,0,3,2,127])))

    def test_bad_config_no_mutation(self):
        for cmd,data in [(14,[1,16,0]),(17,[2,1]),(18,[3]),(20,[2]),(26,[4]),(27,[]),(0x75,[0])]:
            with self.assertRaises(ValueError): self.d.exchange(frame(cmd,bytes(data)))
            self.assertEqual(self.d.config,DEFAULT_CONFIG)

    def test_prohibited_and_unknown(self):
        for cmd in (3,0x50,0x7d,0x7e,0x55):
            with self.assertRaises(ValueError): self.d.exchange(frame(cmd))
        self.assertEqual(self.d.config,DEFAULT_CONFIG)

    def test_bank_roundtrip(self):
        for g in range(4):
            for s in range(16):
                raw=bytearray(empty_payload()); raw[0]=g; raw[1]=s
                self.assertEqual(self.d.exchange(frame(0x78,bytes([g,s])+raw)),ACK)
        data=self.d.export_bank()
        self.assertEqual(len(data),7872)
        other=VirtualDevice(); other.import_bank(data)
        self.assertEqual(other.export_bank(),data)
        self.assertEqual(other.exchange(frame(0x77,b'\x04\x00')),NAK)
        other.import_bank(b''.join(data[i:i+123] for i in range(len(data)-123,-1,-123)))
        self.assertEqual(other.export_bank(),data)

    def test_invalid_bank_transaction(self):
        original=self.d.export_bank()
        data=bytearray(original); data[-2]=16
        for invalid in (original[:-1],original[:123]+original[:123]+original[246:],data):
            with self.assertRaises(ValueError): self.d.import_bank(invalid)
            self.assertEqual(self.d.export_bank(),original)

    def test_snapshot_roundtrip(self):
        self.d.exchange(frame(0x1b,b'\x02'))
        raw=bytearray(empty_payload()); raw[2]=5
        self.d.exchange(frame(0x78,b'\x00\x01'+raw))
        data=self.d.snapshot(); other=VirtualDevice.from_snapshot(data)
        self.assertEqual(other.snapshot(),data)
        self.assertEqual(other.config,self.d.config)
        self.assertEqual(other.export_bank(),self.d.export_bank())

    def test_tamper(self):
        obj=json.loads(self.d.snapshot()); obj['payload']['config']='00'*10
        with self.assertRaises(ValueError): VirtualDevice.from_snapshot(canonical(obj))
        obj['payload']['hardware_access']=True
        obj['sha256']=hashlib.sha256(canonical(obj['payload'])).hexdigest()
        with self.assertRaises(ValueError): VirtualDevice.from_snapshot(canonical(obj))

    def test_invalid_validly_hashed_snapshot(self):
        obj=json.loads(self.d.snapshot()); obj['payload']['config']='ff'*10
        obj['sha256']=hashlib.sha256(canonical(obj['payload'])).hexdigest()
        with self.assertRaises(ValueError): VirtualDevice.from_snapshot(canonical(obj))

    def test_persistence_no_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'snapshot.json'; self.d.save(path)
            before=path.read_bytes()
            self.assertEqual(VirtualDevice.load(path).snapshot(),before)
            with self.assertRaises(FileExistsError): self.d.save(path)
            self.assertEqual(path.read_bytes(),before)
