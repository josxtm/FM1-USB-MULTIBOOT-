"""Orquestador local. Los cuatro prototipos se cargan sin modificarlos."""
import sys
from pathlib import Path
from dataclasses import asdict, dataclass
from tempfile import TemporaryFile
import os

from evidence import Journal, require, digest, encode

if not __debug__:
    raise RuntimeError("TDL-003 precisa las comprobaciones de Python activas")
for suite in ("003", "004", "007", "008"):
    sys.path.insert(0, str(Path("history", "TDL-"+suite).resolve()))
import prototype as projects
import transport as link
import preflight as policy
import inspect_offline as parser
import fwsc


def firmware(raw, meta, allow_trim=False):
    """Compare the historical parser to the GPL reference on fixed catalogue entries."""
    parsed = parser.inspect_fwsc(raw, allow_trimmed_padding=allow_trim)
    proof = fwsc.inspect(raw, meta, allow_trim=allow_trim)
    lengths = {entry.kind: entry.length for entry in parsed.entries}
    require(parsed.digest == proof['sha256'] and parsed.product == proof['product']
            and not parsed.encrypted_unchecked and parsed.padding_omitted == bool(proof['trimmed'])
            and lengths == {0: proof['flash_bytes'], 100: proof['ota_bytes']}, "parser disagreement")
    if parsed.padding_omitted:
        require(proof['trimmed'] == 26 and allow_trim, "unexpected padding")
    return proof


@dataclass(frozen=True)
class Simulation:
    normal: parser.Observation
    download: parser.Observation
    capacity: int
    allowed_chips: frozenset
    host: int
    powered: bool
    transition: bool


def review(sim, reads, raw, meta, *, approved=False, prior=None):
    """Real file, synthetic observations. No compatibility or live device assertion."""
    proof = firmware(raw, meta)
    require(len(reads) == 2, "read count")
    a, b = map(parser.inspect_reader_record, reads)
    require(a == b, "divergence")
    n, d = sim.normal, sim.download
    require(all(type(x.count) is int and x.count == 1 for x in (n, d)), "count")
    require(n.jedec == a.jedec and type(sim.capacity) is int, "incomplete identity")
    continuity = parser.continuity(n, d, a)
    dev = policy.Device(n.model, a.jedec, sim.capacity, a.uid, n.session, n.mode, n.count, True, True)
    pkg = policy.Package(meta['sha256'], frozenset({'FM-1'}), sim.allowed_chips,
                         True, proof['strict_pass'], sim.transition is True)
    first, second = [record[8:-16] for record in reads]
    with TemporaryFile() as tmp:
        tmp.write(first)
        tmp.flush()
        os.fsync(tmp.fileno())
        tmp.seek(0)
        backup = policy.Backup(dev, first, second, tmp.read(), a.crc, a.digest)
    inputs = dev, pkg, raw, backup, sim.host, sim.powered
    initial, errors = policy.review(*inputs)
    require(not errors, ','.join(errors))
    result, errors = policy.recheck(initial, *inputs, approved=approved)
    require(result == "MOCK_READY" and not errors, ','.join(errors))
    evidence = dict(mode="SIMULATED_READER_ONLY", profile=a.revision,
                    binding=digest(encode([asdict(n), asdict(d), sorted(sim.allowed_chips),
                                           sim.capacity, sim.host, sim.powered, sim.transition])),
                    backup_sha256=a.digest, fwsc=proof, continuity=continuity, verdict=result,
                    write_authorized=False)
    if prior is not None:
        require(digest(encode(evidence)) == prior, "stale review")
    return evidence


def transfer(tx, project, *, cut=False):
    data = projects.pack(project)
    rx = link.Receiver()
    rx.begin(tx, len(data), digest(data))
    for pos in range(0, len(data), 64):
        rx.chunk(tx, pos, data[pos:pos+64])
        if cut:
            rx.disconnect()
            raise ConnectionError("simulated disconnect")
    rx.finish(tx)  # Simulate lost ACK. Confirm via status.
    require(rx.status(tx) == digest(data), "commit")
    return projects.unpack(rx.committed[tx])


def publish(root, tx, project, sim, reads, raw, meta, prior, *, approved=False,
            cut=False, interrupt=False):
    """Persist only project + sanitized proofs. The journal defines committed IDs."""
    require(isinstance(prior, str) and len(prior) == 64, "review required")
    evidence = review(sim, reads, raw, meta, approved=approved, prior=prior)
    copy = transfer(tx, project, cut=cut)
    require(encode(project) == encode(copy), "round trip")
    key = digest(encode(copy))
    # Content addressing: a crash can leave an unreferenced project, never a false ACK.
    db = Journal(root)
    store = projects.Store(db.root / key)
    if not store.paths():
        store.save(copy)
    require(digest(encode(store.load())) == key, "project readback")
    fd = os.open(db.root, os.O_DIRECTORY | os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)
    return db.commit(tx, dict(evidence, project_sha256=key), interrupt=interrupt)


def recover(root, tx):
    for row in Journal(root).read():
        if row["payload"]["id"] == tx:
            proof = row["payload"]["evidence"]
            key = proof["project_sha256"]
            require(len(key) == 64 and not set(key)-set("0123456789abcdef"), "project key")
            project = projects.Store(Path(root) / key).load()
            require(digest(encode(project)) == key, "project hash")
            return project, proof, row["hash"]
    raise KeyError(tx)


def jam(project):
    controls = link.Controls(project["mapping"])
    scenes = projects.Scenes({k: {int(t): [tuple(note) for note in values] for t, values in steps.items()}
                               for k, steps in project["scenes"].items()})
    scenes.start(project["start"])
    scene = controls.press(project["key"])[0][1]
    scenes.request(scene)
    events = scenes.tick(16)
    return scenes.current, events + scenes.stop(), controls.disconnect()
