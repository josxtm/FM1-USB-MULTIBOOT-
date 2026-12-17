"""Cross-check observer events with AUD-005 and the final RAM copy."""
import hashlib
import json
import struct
import sys
from collections import defaultdict
from pathlib import Path

if not __debug__:
    raise SystemExit("verification requires assertions")
mode, trace = sys.argv[1:]
assert mode in ("irq", "poll")
RAM = 0x1c00000
LBAS = [0, 32, 33, 1072, 1089, 1090, 1173, 1117, 1281, 67584, 1173, 1173]


def digest(data):
    return hashlib.sha256(data).hexdigest()


def wavs(sectors, meta):
    root = sectors[1072]
    fat = sectors[32] + sectors[33]
    for f in meta["files"]:
        name = f["name"].split(".")[0].ljust(8).encode() + b"WAV"
        entry, = [root[i:i+32] for i in range(0, 512, 32) if root[i:i+11] == name]
        assert entry[20:22] == bytes(2)
        cluster, length = struct.unpack_from("<HI", entry, 26)
        blocks = []
        while cluster < 0xffffff8:
            assert len(blocks) < len(f["lbas"])
            blocks.append(1072 + cluster - 2)
            cluster = struct.unpack_from("<I", fat, 4*cluster)[0] & 0xfffffff
        assert blocks == f["lbas"] and length == f["wav_bytes"]
        wav = b"".join(sectors[lba] for lba in blocks)[:length]
        assert digest(wav) == f["wav_sha256"]
        assert digest(wav[44:]) == f["pcm_sha256"]
        print(f["name"], blocks, "wav", digest(wav), "pcm", digest(wav[44:]))


def check(index, variant, lines):
    meta, = [m for m in json.loads(Path("media/fixtures.json").read_text())
             if m["variant"] == variant]
    disk = Path(f"media/AUD005-{variant}.img").read_bytes()
    assert digest(disk) == meta["media_sha256"]
    result = Path(f"{index}-result.bin").read_bytes()
    csws = Path(f"{index}-csw.bin").read_bytes()
    snapshots = defaultdict(list)
    reads = defaultdict(list)
    irq = 0
    ep = 0
    request = None
    con = []
    end = lines.pop().split()
    assert end == ["steps", end[1], "end", f"{0x2000000+int(Path('main.len').read_text()):08x}"]
    assert 0 < int(end[1]) < 20000
    for line in lines:
        step, pc, op, a, v = line.split()
        a, pc = int(a, 16), int(pc, 16)
        assert int(step) < int(end[1]) and 0x2000000 <= pc < 0x200a050
        if op == "IRQ":
            assert (a, v) == (9, "0200a000")
            irq += 1
        elif op not in ("W", "R"):
            snapshots[op].append((a, bytes.fromhex(v)))
        elif a == 0x11800:
            con.append(int(v, 16))
        elif a == 0x11804:
            val = int(v, 16)
            if op == "W":
                assert request is None
                request = val
                if val >> 8 == 14:
                    ep = val & 255
            else:
                assert request is not None and val >> 8 == 128
                reg = request >> 8
                if reg >= 64:
                    reg -= 64
                    if reg in (6, 2, 4):
                        assert (pc >= 0x200a000) == (mode == "irq")
                    reads[ep if reg >= 16 else None, reg].append(val & 255)
                else:
                    assert val & 255 == request & 255
                request = None
    assert request is None
    assert irq == (105 if mode == "irq" else 0)
    assert con == [37] + [0x825, 37]*irq
    assert reads[None, 12] == [1]
    sof = reads[None, 6]
    assert len(sof) == 105 and sof[0] == 8 and set(sof) <= {0, 8}
    assert [b.hex() for a, b in snapshots["SETUP"] if a == RAM] == [
        "8006000100000800", "0005010000000000", "8006000200002000",
        "0009010000000000", "a1fe000000000100", "21ff000000000000",
        "0201000001000000", "0201000081000000"]
    dev, cfg, lun = snapshots["EP0"]
    assert dev[1][:8].hex() == "1201000200000040" and lun[1][0] == 0
    assert cfg[1].hex() == "0902200001010080320904000002080650000705010240000007058102400000"
    assert reads[0, 22] == [8, 32, 1] and reads[0, 17] == [0, 1, 0]*8
    assert reads[1, 17] == [0]*10 + [32, 0]
    assert len(snapshots["CBW"]) == 12
    windows = iter(snapshots["RX_WINDOW"])
    counts, flags, sectors = [], [(0, 0)], {}
    for tag, (lba, packet) in enumerate(zip(LBAS, snapshots["CBW"]), 1):
        out = tag == 11
        cbw = struct.pack("<4sIIBBB", b"USBC", tag, 512, 0 if out else 128, 0, 10)
        cbw += struct.pack(">BBIBHB6x", 42 if out else 40, 0, lba, 0, 1, 0)
        assert packet == (RAM+128, cbw)
        flags.append((2, 0))
        if tag not in (10, 11):
            block = disk[lba*512:(lba+1)*512]
            assert result[(tag-1)*512:tag*512] == block
            sectors[lba] = block
            for i in range(0, 512, 64):
                dest = tag*512+i if i < 448 else 256
                assert next(windows) == (RAM+dest, block[i:i+64])
                counts.append(64)
                flags.append((0, 4))
        addr, window = next(windows)
        assert addr == RAM+256
        flags.append((0, 4))
        counts.append(0 if out else 13)
        if not out:
            csw = struct.pack("<4sIIB", b"USBS", tag, 512 if tag == 10 else 0, tag == 10)
            assert window[:13] == csw == csws[(tag-1)*16:(tag-1)*16+13]
    assert next(windows, None) is None
    assert reads[2, 22] == counts
    assert reads[2, 20] == [1 if n else 64 for n in counts]
    assert (reads[None, 2], reads[None, 4]) == tuple(map(list, zip(*flags)))
    print(mode, index, variant, "steps", end[1], "irq9", irq, "frames observed", sof.count(8),
          "EP2", len(counts), "READ_OK=10 OOR=FAILED/512 WRITE=STALL/0 recovery=OK",
          "medium", digest(disk))
    wavs(sectors, meta)
    return digest(result)


empty, *sessions = Path(trace).read_text().split("SESSION ")
assert not empty and len(sessions) == 3
results = []
for number, session in enumerate(sessions):
    title, *events = session.splitlines()
    assert title == f"{number} {'ABA'[number]}"
    results.append(check(number, title[-1], events))
assert results[0] == results[2] != results[1]
print("PASS", mode, "A/B/A", *results)
