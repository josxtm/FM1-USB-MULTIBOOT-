"""Audit R9 CPU/MMIO traces against the pinned AUD-005 medium without parsing FAT."""
from hashlib import sha256
from itertools import groupby
import struct

RAM = 0x1c00000
USB = 0x11800


def verify(raw, profile, mode, disk, metadata):
    lines = raw.decode("ascii").splitlines()
    assert lines[0].startswith(f"BOOT {profile['part']} RDID={profile['jedec']} PC=02000120 ")
    assert lines[1] == "INPUT K1=1 at=400 ticks_per_step=2880"
    pc = None
    steps = irq = 0
    switches, contacts, setup, transfers, waves = [], [], [], [], []
    shift = latched = previous = 0
    dma = {}
    counts = []
    ep = 0
    sie = None
    for line in lines[2:]:
        data = line.split()
        if data[0] == "P":
            assert int(data[1]) == steps
            pc = int(data[2],16)
            assert 0x02000120 <= pc < 0x0200a050
            steps += 1
        elif data[0] == "WAV":
            assert int(data[1]) == len(waves)
            waves.append(bytes.fromhex(data[2]))
        elif data[0] in ("END","OBS"):
            continue
        else:
            cycle, at, op, addr, value = data
            a = int(addr,16)
            if op == "IRQ":
                assert int(cycle)==steps and a==9 and value=="0200a000"
                irq += 1
                continue
            assert int(cycle)==steps-1 and int(at,16)==pc
            v = int(value,16)
            if op=="W":
                if a==0x50000:
                    if v&8 and not previous&8:
                        shift = ((shift<<1) | ((v>>4)&1)) & 0xffff
                    if v&2 and not previous&2:
                        latched = shift
                    previous = v
                if a==USB and len(switches)<4:
                    switches.append((a,v))
                if a==0x51000:
                    switches.append((a,v))
                if a in (USB+24,USB+28,USB+40):
                    dma[a] = v
                if a==USB+4:
                    if v==0xf03:
                        switches.append((a,v))
                    if v>>8==14:
                        ep=v&255
                    sie=v
            elif op=="R":
                if a==0x50004:
                    assert switches==[(USB,5)]
                    assert latched==0xffff ^ (1<<(8+len(contacts)%2))
                    contacts.append((v>>5)&1)
                if a==USB+4 and ep==2 and sie==0x5600:
                    counts.append(v-0x8000)
            elif op=="SETUP":
                assert switches[-1]==(USB+4,0xf03) and dma[USB+24]==a
                setup.append(value)
            elif op=="CBW":
                assert ep==1 and sie==0x1101 and a==dma[USB+28]==RAM+128
                cbw=bytes.fromhex(value)
                assert cbw[:17]==struct.pack("<4sIIBBBBB",b"USBC",len(transfers)+1,512,128,0,10,40,0)
                assert cbw[21:]==bytes.fromhex("00000100000000000000")
                transfers.append((int.from_bytes(cbw[17:21],"big"),[]))
            elif op=="RX_WINDOW":
                assert ep==2 and sie==0x1420 and a==dma[USB+40]
                transfers[-1][1].append((a,bytes.fromhex(value)))
            else:
                assert op=="EP0"
    assert switches==[(USB,5),(USB,0),(0x51000,0x630),(USB,37),(USB+4,0xf03)]
    assert len(contacts)%2==0
    states=[2*a+b for a,b in zip(contacts[::2],contacts[1::2])]
    assert [s for s,_ in groupby(states)]==[3,2,0,1,3]
    assert setup==["8006000100000800","0005010000000000","8006000200002000",
                   "0009010000000000","a1fe000000000100"]
    assert irq==(171 if mode=="irq" else 0)
    assert 0<steps<50000 and lines[-1]==f"END steps={steps} irq={irq} CPU1=0 NOR=unchanged USB=unchanged"
    assert lines[-2]=="OBS lcd_frames=0 revision=0 rgb565=00000000 audio_samples=0 halves=0 pcm16=00000000"
    assert len(transfers)==17 and counts==([64]*8+[13])*17
    ram={}
    for tag,(lba,windows) in enumerate(transfers,1):
        assert len(windows)==9
        for i,(a,packet) in enumerate(windows[:8]):
            offset=lba*512+i*64
            assert len(packet)==64 and packet==disk[offset:offset+64]
            ram[a]=packet
        a,csw=windows[8]
        assert a==RAM+256 and csw[:13]==struct.pack("<4sIIB",b"USBS",tag,0,0)
    assert len(waves)==2
    for i,w in enumerate(waves):
        base=RAM+4096+2048*i
        assert b"".join(ram[base+k] for k in range(0,len(w),64))[:len(w)]==w
        assert sha256(w).hexdigest()==metadata[i]["wav_sha256"]
        assert sha256(w[44:]).hexdigest()==metadata[i]["pcm_sha256"]
    return dict(cpu0=steps,cpu1=0,irq9=irq,cbws=len(transfers),csws=len(transfers),
                packets=len(counts),k1="11/10/00/01/11",wav=[sha256(w).hexdigest() for w in waves])
