"""Mandatory validator for the two-file synthetic FAT32 WRITE LAB profile."""
import hashlib
import struct
from dataclasses import dataclass

SECTOR = 512
TOTAL, RESERVED, FAT_SECTORS = 67584, 32, 520
DATA = RESERVED + 2 * FAT_SECTORS
CLUSTERS = TOTAL - DATA
MASK, EOC = 0x0FFFFFFF, 0x0FFFFFF8
WAV_HEADER = struct.Struct('<4sI4s4sIHHIIHH4sI')


@dataclass(frozen=True)
class Approval:
    view_sha256: str
    wav_sha256: tuple[str, str]


def require(condition, reason):
    if not condition:
        raise ValueError(f'FAT32: {reason}')


def validate(image):
    require(type(image) is bytes and len(image) == TOTAL * SECTOR, 'image size/type')
    view = memoryview(image)
    u16 = lambda offset: struct.unpack_from('<H', view, offset)[0]
    u32 = lambda offset: struct.unpack_from('<I', view, offset)[0]
    require(view[510:512] == b'\x55\xaa' and view[:SECTOR] == view[6*SECTOR:7*SECTOR],
            'boot copies')
    require((u16(11), view[13], u16(14), view[16], u16(17), u16(19), view[21],
             u16(22), u32(28), u32(32), u32(36), u16(40), u16(42), u32(44),
             u16(48), u16(50)) ==
            (SECTOR, 1, RESERVED, 2, 0, 0, 0xf8, 0, 0, TOTAL, FAT_SECTORS,
             0, 0, 2, 1, 6), 'BPB')
    fat = view[RESERVED*SECTOR:(RESERVED+FAT_SECTORS)*SECTOR]
    require(fat == view[(RESERVED+FAT_SECTORS)*SECTOR:DATA*SECTOR], 'FAT mirrors')
    require(view[SECTOR:2*SECTOR] == view[7*SECTOR:8*SECTOR], 'FSInfo mirrors')
    require((u32(SECTOR), u32(SECTOR+484), u32(SECTOR+508)) ==
            (0x41615252, 0x61417272, 0xaa550000), 'FSInfo signatures')

    def entry(cluster):
        return struct.unpack_from('<I', fat, 4*cluster)[0] & MASK

    require(entry(0) == 0x0ffffff8 and entry(1) >= EOC and entry(2) >= EOC,
            'reserved/root FAT entries')
    root = view[DATA*SECTOR:(DATA+1)*SECTOR]
    require(root[:12] == b'AUD005 WAV \x08' and not any(root[96:]), 'root layout')
    used, hashes = {2}, []
    for index, (name, channels) in enumerate(((b'TONEA   WAV', 1), (b'TONEB   WAV', 2)), 1):
        row = root[32*index:32*(index+1)]
        require(row[:12] == name + b'\x21', 'directory entry')
        high = struct.unpack_from('<H', row, 20)[0]
        low, size = struct.unpack_from('<HI', row, 26)
        require(44 < size <= 4*SECTOR, 'file size')
        cluster, data = (high << 16) | low, bytearray()
        for _ in range((size + SECTOR - 1) // SECTOR):
            require(3 <= cluster < CLUSTERS+2 and cluster not in used, 'cluster chain')
            used.add(cluster)
            position = (DATA+cluster-2)*SECTOR
            data.extend(view[position:position+SECTOR])
            cluster = entry(cluster)
        require(cluster >= EOC, 'chain termination')
        pcm_size = size - 44
        require(pcm_size > 0 and pcm_size % (2*channels) == 0, 'PCM length')
        require(WAV_HEADER.unpack_from(data) ==
                (b'RIFF', size-8, b'WAVE', b'fmt ', 16, 1, channels, 44100,
                 88200*channels, 2*channels, 16, b'data', pcm_size), 'PCM WAV header')
        hashes.append(hashlib.sha256(memoryview(data)[:size]).hexdigest())

    allocated = {index for index in range(2, CLUSTERS+2) if entry(index)}
    require(allocated == used, 'orphan or missing clusters')
    hint = u32(SECTOR+492)
    require(u32(SECTOR+488) == CLUSTERS-len(used) and
            2 <= hint < CLUSTERS+2 and entry(hint) == 0, 'FSInfo free count/hint')
    return Approval(hashlib.sha256(image).hexdigest(), tuple(hashes))
