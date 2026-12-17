import os
import sys
import tempfile
import unittest
import subprocess
from pathlib import Path
from group_journal import Journal, Invalid, sha, H
from fat_tx import B, RES, FATSZ, DATA, COUNT, NAME, PAYLOAD, fixture, Volume, p32, u32

BASE=fixture()
NEW=b'NEW     WAV'
CONTENT=bytes((i*17+2)%256 for i in range(1300))

def child(path, stage):
    j=Journal(path,BASE)
    def crash(s):
        if s==stage: os._exit(73)
    j.commit(j.token,Volume(j.image).plan(NAME,CONTENT,True),crash=crash)
    os._exit(74)


def independent_read(image,name,start=0):
    # Separate readback, derives geometry and walks FAT from directory metadata.
    boot=image[start*B:(start+1)*B]
    res=int.from_bytes(boot[14:16],'little'); fats=boot[16]
    size=u32(boot,36); data=start+res+fats*size
    root=data+u32(boot,44)-2
    for slot in range(root*B,(root+1)*B,32):
        if image[slot]==0: break
        if image[slot:slot+11]==name:
            length=u32(image,slot+28)
            c=int.from_bytes(image[slot+20:slot+22],'little')*65536+int.from_bytes(image[slot+26:slot+28],'little')
            out=bytearray(); seen=set()
            while c<0x0ffffff8:
                if c<2 or c in seen or len(seen)>=8: raise ValueError('chain')
                seen.add(c); pos=(data+c-2)*B; out.extend(image[pos:pos+B])
                a=u32(image,(start+res)*B+4*c)&0x0fffffff
                b=u32(image,(start+res+size)*B+4*c)&0x0fffffff
                if a!=b: raise ValueError('mirror')
                c=a
            if len(seen)!=(length+B-1)//B: raise ValueError('length')
            return bytes(out[:length])
    raise ValueError('missing')


class Tests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.path=Path(self.temp.name)/'store'; self.j=Journal(self.path,BASE,create=True)

    def apply(self,name,data,replace=False):
        self.j.commit(self.j.token,Volume(self.j.image).plan(name,data,replace))

    def reopen(self): return Journal(self.path,BASE)

    def check_file(self,image,name,data,start=0):
        self.assertEqual(Volume(image,start).read(name),data)
        self.assertEqual(independent_read(image,name,start),data)

    def test_pinned_fixture(self):
        self.assertEqual(sha(BASE).hex(),'c50db53b9cb48c9e11345d5a5955f813e3c5fde5a495cc3663dcf8c57e17e790')
        self.check_file(BASE,NAME,PAYLOAD)

    def test_create(self):
        self.apply(NEW,CONTENT); r=self.reopen()
        self.check_file(r.image,NEW,CONTENT); self.check_file(r.image,NAME,PAYLOAD)
        self.assertEqual(sha(r.base),sha(BASE))
        self.assertEqual(len(Volume(r.image).free),COUNT-6)

    def test_replace_shrink_grow(self):
        self.apply(NAME,b'Q',True); r=self.reopen(); self.check_file(r.image,NAME,b'Q')
        self.assertEqual(len(Volume(r.image).free),COUNT-2)
        self.j=r; self.apply(NAME,CONTENT,True); r=self.reopen(); self.check_file(r.image,NAME,CONTENT)
        self.assertEqual(len(Volume(r.image).free),COUNT-4)

    def test_mbr(self):
        base=fixture(True); j=Journal(Path(self.temp.name)/'mbr',base,True)
        j.commit(j.token,Volume(j.image,2048).plan(NEW,CONTENT))
        r=Journal(j.path,base); self.check_file(r.image,NEW,CONTENT,2048)
        self.assertEqual(r.image[:2048*B],base[:2048*B])

    def test_four_process_exits(self):
        for stage,committed in [('log_synced',False),('marker_synced',False),('marker_replaced',True),('directory_synced',True)]:
            with self.subTest(stage=stage), tempfile.TemporaryDirectory() as d:
                p=Path(d)/'store'; j=Journal(p,BASE,True)
                j.commit(j.token,Volume(j.image).plan(NEW,CONTENT))
                r=subprocess.run([sys.executable,__file__,'child',str(p),stage],timeout=15)
                self.assertEqual(r.returncode,73)
                reopened=Journal(p,BASE)
                self.check_file(reopened.image,NAME,CONTENT if committed else PAYLOAD)
                self.check_file(reopened.image,NEW,CONTENT)

    def test_partial_group(self):
        plan=Volume(self.j.image).plan(NAME,CONTENT,True)
        n=sum(H.size+len(b)+32 for _,b in plan)
        for cut in (0,1,16,559,560,561,n//2,n-1,n):
            with self.subTest(cut=cut):
                j=self.reopen()
                with self.assertRaises(Invalid): j.commit(j.token,plan,cut=cut)
                r=self.reopen(); self.assertEqual(r.image,BASE); self.assertEqual(r.seq,0)

    def test_committed_prefix_loss(self):
        self.apply(NEW,CONTENT); self.j.log.write_bytes(self.j.prefix[:-560])
        with self.assertRaises(Invalid): self.reopen()

    def test_invalid_operation(self):
        v=Volume(BASE)
        for name,data,replace in [(NAME,CONTENT,False),(NEW,CONTENT,True),(b'bad     WAV',CONTENT,False),(NEW,b'',False),(NEW,b'X'*4097,False)]:
            with self.assertRaises(Invalid): v.plan(name,data,replace)
        self.assertEqual(self.j.prefix,b'')

    def test_mirror_corruption(self):
        b=bytearray(BASE); p32(b,(RES+FATSZ)*B+12,8)
        with self.assertRaises(Invalid): Volume(b)

    def test_orphan(self):
        b=bytearray(BASE)
        for off in (RES,RES+FATSZ): p32(b,off*B+8*4,0x0fffffff)
        with self.assertRaises(Invalid): Volume(b)

    def test_crosslink(self):
        b=bytearray(BASE); e=DATA*B; b[e+32:e+64]=b[e:e+32]; b[e+32:e+43]=NEW
        with self.assertRaises(Invalid): Volume(b)

    def test_fsinfo_corruption(self):
        b=bytearray(BASE); p32(b,1*B+488,0)
        with self.assertRaises(Invalid): Volume(b)

    def test_overlapping_group_rejected(self):
        with self.assertRaises(Invalid): self.j.commit(self.j.token,[(0,b'A'*B),(0,b'B'*B)])
        self.assertEqual(self.j.prefix,b'')

    def test_full_root(self):
        for i in range(15): self.apply(f'F{i:07d}BIN'.encode(),b'Z')
        r=self.reopen(); self.assertEqual(len(Volume(r.image).entries),16)
        with self.assertRaises(Invalid): Volume(r.image).plan(NEW,CONTENT)


if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='child': child(sys.argv[2],sys.argv[3])
    else: unittest.main()
