import sys
import unittest
import json
import tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'network'))
import ap_lifecycle as a
ID='3e2d49b9-b2e1-4adf-9f31-1d3eb6499e73'
OTHER='bd3319a2-3842-4c65-90a0-970481f38f22'

class Fake:
    def __init__(self):
        self.table=False;self.active=None;self.calls=[];self.fail_up=False;self.fail_down=False;self.bad_address=False;self.bad_profile=False
    def __call__(self,*args):
        self.calls.append(args)
        if args[:4]==('nmcli','-t','-f','UUID,DEVICE'): return self.active+':wlan0' if self.active else ''
        if args[:2]==('nmcli','-g'):
            return {'connection.id':'FM1-LINK','connection.interface-name':'wlan0','connection.autoconnect':'yes' if self.bad_profile else 'no','802-11-wireless.mode':'ap','802-11-wireless.ssid':'FM1-LINK','802-11-wireless-security.key-mgmt':'wpa-psk','ipv4.method':'shared','ipv4.addresses':'10.42.17.1/24','ipv4.never-default':'yes','ipv6.method':'disabled'}[args[2]]
        if args==('nft','list','tables'):return 'table inet fm1_link_guard' if self.table else ''
        if args[:2]==('nft','-c'): return ''
        if args[:2]==('nft','-f'):self.table=True;return ''
        if args[:2]==('nft','delete'):self.table=False;return ''
        if args[0]=='nmcli' and 'up' in args:
            self.active=ID
            if self.fail_up:raise RuntimeError('AP activation failed')
            return ''
        if args[0]=='nmcli' and 'down' in args:
            if self.fail_down:raise RuntimeError('AP deactivation failed')
            self.active=None;return ''
        if args[0]=='ip':return json.dumps([{'addr_info':[{'local':'10.42.17.2' if self.bad_address else a.ADDRESS,'prefixlen':24}]}])
        raise AssertionError(args)

class LifecycleTests(unittest.TestCase):
    def test_firewall_first(self):
        f=Fake();a.up(f,ID)
        self.assertTrue(f.table);self.assertEqual(f.active,ID)
        self.assertLess(f.calls.index(('nft','-f',a.RULES)),next(i for i,c in enumerate(f.calls) if 'up' in c))
    def test_down_before_delete(self):
        f=Fake();a.up(f,ID);a.down(f,ID)
        self.assertIsNone(f.active);self.assertFalse(f.table)
        self.assertLess(next(i for i,c in enumerate(f.calls) if 'down' in c),f.calls.index(('nft','delete','table','inet',a.TABLE)))
    def test_existing_connection(self):
        f=Fake();f.active=OTHER
        with self.assertRaises(RuntimeError):a.up(f,ID)
        self.assertFalse(f.table);self.assertEqual(f.active,OTHER)
    def test_existing_table(self):
        f=Fake();f.table=True
        with self.assertRaises(RuntimeError):a.up(f,ID)
        self.assertTrue(f.table)
    def test_wrong_profile(self):
        f=Fake();f.bad_profile=True
        with self.assertRaises(RuntimeError):a.up(f,ID)
        self.assertFalse(f.table)
    def test_activation_rollback(self):
        f=Fake();f.fail_up=True
        with self.assertRaises(RuntimeError):a.up(f,ID)
        self.assertFalse(f.table);self.assertIsNone(f.active)
    def test_wrong_address_rollback(self):
        f=Fake();f.bad_address=True
        with self.assertRaises(RuntimeError):a.up(f,ID)
        self.assertFalse(f.table);self.assertIsNone(f.active)
    def test_failed_rollback_retains_firewall(self):
        f=Fake();f.fail_up=f.fail_down=True
        with self.assertRaisesRegex(RuntimeError,'firewall retained'):a.up(f,ID)
        self.assertTrue(f.table);self.assertEqual(f.active,ID)
    def test_other_active_connection_retains_firewall(self):
        f=Fake();f.table=True;f.active=OTHER
        with self.assertRaises(RuntimeError):a.down(f,ID)
        self.assertTrue(f.table);self.assertEqual(f.active,OTHER)
    def test_missing_live_address(self):
        f=Fake();f.table=True;f.active=ID;f.bad_address=True
        with self.assertRaises(RuntimeError):a.verify_live(f,ID)
    def test_lock_excludes_second_operation(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'lock'
            fd=a.os.open(path,a.os.O_CREAT|a.os.O_RDWR,0o600)
            try:
                a.fcntl.flock(fd,a.fcntl.LOCK_EX|a.fcntl.LOCK_NB)
                f=Fake()
                with self.assertRaises(BlockingIOError):a.locked('up',f,ID,path)
                self.assertEqual(f.calls,[])
            finally:a.os.close(fd)
            a.locked('up',f,ID,path)
            self.assertTrue(f.table)
    def test_symlink_lock_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'lock';target=Path(tmp)/'target'
            target.write_text('untouched');path.symlink_to(target)
            f=Fake()
            with self.assertRaises(OSError):a.locked('up',f,ID,path)
            self.assertEqual(f.calls,[])
            self.assertEqual(target.read_text(),'untouched')

if __name__=='__main__':unittest.main()
