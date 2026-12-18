#!/usr/bin/env python3
"""AUD-008: read pinned AUD-005 images; write only synthetic vectors to stdout.
Not a journal, writer, BOT implementation, or driver. Never takes device paths.
"""
import base64
import hashlib
import json
import struct
import sys
from pathlib import Path

S = 512
BASES = ("830a69797ca8929187e444267821e115ba38144e046a0a70321789c7759ce707",
         "6e36b9fe6f0759881f3448840a54e3bbba9abf31a10cbc3d9a9ed5ed2cbd8e23")
OLD = (103, 47, 211)
NEW = (129, 258, 387)
OTHER = (19, 20)
EOC = 0x0FFFFFFF


def sha(b):
    return hashlib.sha256(b).hexdigest()


def require(ok, label):
    if not ok:
        raise ValueError(label)


def raw(path, pin):
    require(path.is_file() and not path.is_symlink() and path.stat().st_size == 34603008, "fixture only")
    d = path.read_bytes()
    require(len(d) == 34603008 and sha(d) == pin, "AUD-005 SHA")
    return d


def u32(b, off):
    return struct.unpack_from("<I", b, off)[0]


def put(b, off, v):
    struct.pack_into("<I", b, off, v)


def build(a, b):
    # These are fixed properties of the SHA-pinned media, not a generic FAT parser.
    fat, mirror, root, infos = 32, 552, 1072, (1, 7)
    def data(c):
        return (root + c - 2) * S
    def wave(d, chain, count):
        return b"".join(d[data(c):data(c)+S] for c in chain)[:count]
    expected_wav = wave(b, OLD, 1072)
    require(expected_wav[:4] == b"RIFF" and expected_wav[8:12] == b"WAVE", "fixture WAV")
    final = bytearray(a)
    for i, c in enumerate(NEW):
        require(all(u32(a, f*S+c*4) == 0 for f in (fat, mirror)), "new chain occupied")
        off = data(c)
        final[off:off+S] = expected_wav[i*S:(i+1)*S].ljust(S, b"\0")
    for f in (fat, mirror):
        for c in OLD:
            put(final, f*S+c*4, 0)
        for i, c in enumerate(NEW):
            put(final, f*S+c*4, NEW[i+1] if i+1 < len(NEW) else EOC)
    require(a[root*S+64:root*S+75] == b"TONEB   WAV", "root entry")
    struct.pack_into("<H", final, root*S+64+26, NEW[0])
    for lba in infos:
        put(final, lba*S+492, 4)
    changed = [i for i in range(len(a)//S) if final[i*S:(i+1)*S] != a[i*S:(i+1)*S]]
    require(final[fat*S:mirror*S] == final[mirror*S:root*S], "FAT mirrors")
    require(final[S:2*S] == final[7*S:8*S], "FSInfo mirrors")
    allocated = sum(u32(final, fat*S+c*4) != 0 for c in range(2, 2+67584-root))
    require(u32(final, S+488) == 67584-root-allocated and u32(final, fat*S+4*4) == 0, "FSInfo count/hint")
    require(wave(final, NEW, 1072) == expected_wav and wave(final, OTHER, 558) == wave(a, OTHER, 558), "WAV contents")
    require(len(changed) == 14, "patch set")
    # Truncate the control by omitting one affected sector from FAT2 or backup FSInfo.
    variants = []
    for name, lba in (("FAT2_OMITTED", 555), ("BACKUP_FSINFO_OMITTED", 7)):
        require(lba in changed, "negative must remove real data")
        c = bytearray(final)
        c[lba*S:(lba+1)*S] = a[lba*S:(lba+1)*S]
        variants.append({"id": name, "omit_lba": lba, "rejected_view_sha256": sha(c)})
    return {"schema": "fm1.aud008-fixture.v1", "sector_bytes": S, "base_sha256": sha(a),
            "donor_sha256": sha(b), "expected_committed_view_sha256": sha(final),
            "expected_toneb_wav_sha256": sha(expected_wav), "expected_toneb_pcm_sha256": sha(expected_wav[44:]),
            "old_chain": OLD, "new_chain": NEW, "negative_overlays": variants,
            "commands": [{"lba": l, "before_sha256": sha(a[l*S:(l+1)*S]),
                          "after_sha256": sha(final[l*S:(l+1)*S]),
                          "after_base64": base64.b64encode(final[l*S:(l+1)*S]).decode("ascii")}
                         for l in changed]}


def main():
    directory = Path(sys.argv[1])
    print(json.dumps(build(*(raw(directory / ("AUD005-"+v+".img"), pin)
                             for v, pin in zip("AB", BASES))), indent=2))


if __name__ == "__main__":
    main()
