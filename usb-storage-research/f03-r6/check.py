"""Trace oracle. Reads packet boundaries, guest WAVs and manifest hashes, never parses FAT."""
import gzip
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/"f03-r7"))
import isolate

RAM = 0x1c00000
images = ["media/AUD005-A.img","media/AUD005-B.img"]
media = json.loads(Path("media/fixtures.json").read_text())
vectors = json.loads(Path("vectors/vectors.json").read_text())


def sha(data):
    return hashlib.sha256(data).hexdigest()


def record(name, raw):
    dest = Path("evidence",name+".trace.gz")
    dest.write_bytes(gzip.compress(raw,mtime=0))
    ref = HERE/"logs"/dest.name
    if ref.exists():
        assert gzip.decompress(ref.read_bytes()) == raw
    print(name, "trace_sha256", sha(raw))


def session(lines, idx, mode, cut, moved, start):
    variant = idx%2
    path = "vectors/MEDIA-B-MOVED.img" if variant and moved else images[variant]
    disk = Path(path).read_bytes()
    title = lines[0].split()
    assert title[:3] == [str(idx), "ABA"[idx], str(start)]
    assert (title[3]=="02000000") == (idx==0)
    assert lines[-1].endswith("resets=0 sentinel=c0ffee flash=unchanged")
    irq = retries = setup = 0
    transfers = []
    waves = []
    lost = False
    last = start
    for line in lines[1:]:
        p = line.split()
        if p[0].isdigit():
            assert last <= int(p[0]) < 100000
            last = int(p[0])
            event, addr, hexdata = p[2:]
            if event=="IRQ":
                assert not lost and addr=="00000009" and hexdata=="0200a000"
                irq += 1
            if lost and event=="R" and addr=="00011804":
                assert int(hexdata,16)==0
            if lost and event=="W" and hexdata=="00005400":
                retries += 1
            if event=="SETUP":
                setup += 1
            if event=="CBW":
                assert not lost and addr=="01c00080"
                data = bytes.fromhex(hexdata)
                tag = 1+len(transfers)
                assert data[:17] == struct.pack("<4sIIBBBBB",b"USBC",tag,512,128,0,10,40,0)
                assert data[21:]==bytes.fromhex("00000100000000000000")
                transfers.append((int.from_bytes(data[17:21],"big"),[]))
            if event=="RX_WINDOW":
                assert not lost
                transfers[-1][1].append((int(addr,16),bytes.fromhex(hexdata)))
        elif p[0]=="WAV":
            assert int(p[1])==len(waves)
            waves.append(bytes.fromhex(p[2]))
        elif p[0]=="FILES":
            assert len(transfers)==17 and len(waves)==2 and p[3]==f"old={idx}"
            assert irq==(171 if mode=="irq" else 0)
        elif p[0]=="CUT":
            assert not lost and len(transfers)==21 and p[2]==f"packets={cut}"
            lost = int(p[1])
        elif p[0]=="INVALID":
            end = int(p[1])
            assert p[2:]==[f"elapsed={end-lost}","retries=16"]
            assert 0<end-lost<256 and retries==16
        elif p[0]=="END":
            end = int(p[1].split("=")[1])
            assert end<100000 and idx==2
    assert setup==5 and len(waves)==2 and bool(lost)==(idx<2)
    assert irq==(171+(31+cut if lost else 0) if mode=="irq" else 0)
    assert len(transfers)==(21 if lost else 17)
    assert lines[-1].split()[1]==f"steps={end}"
    recovered = {}
    for tag,(lba,windows) in enumerate(transfers,1):
        assert len(windows)==(cut if tag==21 else 9)
        for i,(addr,data) in enumerate(windows):
            if i==8:
                assert addr==RAM+256 and data[:13]==struct.pack("<4sIIB",b"USBS",tag,0,0)
            else:
                offset = 512*lba+64*i
                assert data==disk[offset:offset+64]
                if tag<=17:
                    recovered[addr]=data
    for i,wav in enumerate(waves):
        base = RAM+4096+2048*i
        buf = b"".join(recovered[base+j] for j in range(0,len(wav),64))
        meta = media[variant]["files"][i]
        assert buf[:len(wav)]==wav and sha(wav)==meta["wav_sha256"]
        assert sha(wav[44:])==meta["pcm_sha256"]
        print(idx,meta["name"],len(wav),sha(wav),sha(wav[44:]))
    if variant and moved:
        assert [transfers[i][0] for i in [8,11,14]]==[1129,1377,1093]
    print(path, "end",end,"irq",irq,"cut",cut,"elapsed",end-lost if lost else 0,
          "lbas",*[t[0] for t in transfers])
    return end


def main():
    for path, meta in zip(images,media):
        assert sha(Path(path).read_bytes())==meta["media_sha256"]
    for row in vectors:
        assert sha(Path("vectors",row["case"]+".img").read_bytes())==row["media_sha256"]
    Path("evidence").mkdir(exist_ok=True)
    for mode in ("irq","poll"):
        subprocess.run([sys.executable,HERE/"guest.py",mode],check=True)
        print(mode,"guest",sha(Path("guest.bin").read_bytes()))
        for cut,moved in [(0,False),(8,False),(8,True)]:
            swap = {images[1]:"vectors/MEDIA-B-MOVED.img"} if moved else {}
            rc, raw = isolate.run("r6",[str(cut)],swap=swap)
            assert rc==0,raw[-400:]
            assert raw.count(b"PORT COMPUTER_UNPLUGGED->STICK")==1
            assert raw.count(b"LATE_CSW rejected")==int(cut==8)
            empty, *parts = raw.decode().split("SESSION ")
            assert not empty and len(parts)==3
            start=0
            for i,part in enumerate(parts):
                start=session(part.splitlines(),i,mode,[cut,3,None][i],moved,start)
            record(f"{mode}-{cut}"+("-moved" if moved else ""),raw)
    # Independent negative fixtures, in polling mode.
    for row in vectors:
        case = row["case"]
        if case=="MEDIA-B-MOVED":
            continue
        rc,raw = isolate.run("r6",["0"],swap={images[0]:"vectors/"+case+".img"})
        if case.startswith("FAT-"):
            assert rc==42 and b"GUEST_REJECT" in raw and b"WAV " not in raw
            print(case,raw.splitlines()[-1].decode())
        else:
            assert rc==0
            wav=bytes.fromhex(raw.split(b"WAV 1 ")[1].splitlines()[0].decode())
            assert sha(wav)!=media[0]["files"][1]["wav_sha256"]
            print(case,"external SHA mismatch",sha(wav))
        record(case,raw)
    print("PASS 6 continuous runs, 12 cuts, 36 WAV+PCM pairs, 6 negative controls")


if __name__=="__main__":
    main()
