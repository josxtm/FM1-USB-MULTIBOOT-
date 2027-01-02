"""Datos de prueba TDL-009. No usar como observación física o tabla de compatibilidad."""
import struct
import zlib
from pathlib import Path
import sys
import lab
from evidence import digest, encode, require

UID = "1234abcd5678ef90"
PROJECT = dict(mapping={"pad": "b"}, start="a", key="pad",
               scenes={"a": {}, "b": {"0": [[0, 60]]}})


def sample(index):
    meta = lab.fwsc.CATALOG[index]
    return (Path("corpus")/Path(meta["asset"]).name).read_bytes(), meta


def record(chip, uid=UID, body=b"\x31"*lab.parser.SIZE):
    return struct.pack("<II", chip, zlib.crc32(body))+body+uid.encode()


def case(chip=0x856014):
    obs = lab.parser.Observation
    args = "fixture-port", 1, "FM-1", UID, "simulation", chip
    sim = lab.Simulation(obs("NORMAL", *args), obs("DOWNLOAD", *args),
                         lab.parser.SIZE, frozenset([chip]), 60, True, True)
    return sim, (record(chip), record(chip)), *sample(1)


def freeze(inputs):
    return digest(encode(lab.review(*inputs, approved=True)))


if __name__ == "__main__":
    root = Path(sys.argv[1])
    for chip, name in lab.parser.CHIPS.items():
        inputs = case(chip)
        if sys.argv[2] == "publish":
            lab.publish(root, name, PROJECT, *inputs, freeze(inputs), approved=True)
        project, proof, receipt = lab.recover(root, name)
        require(project == PROJECT and proof["profile"] == name, "wrong binding")
        require(proof["write_authorized"] is False, "offline only")
        print(name, proof["mode"], receipt, lab.jam(project))
