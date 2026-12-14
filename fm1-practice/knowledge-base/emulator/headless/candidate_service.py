"""Private PCM24 candidate composition. No listener, auto-admission or deployment."""
from pathlib import Path
import re

import execution_queue
import execution_admission
import execution_worker
import lab_contract
from e05_verify_install import verify

CANDIDATES = frozenset(('candidate-pcm24-v15', 'candidate-pcm24-felucca-184'))
ENGINE = '48acffcc085ca2bb32108a188ba9de29f519484d81422a6539d9162222794453'
ORIGINAL = '2abda55046f1eccc5d514b6123e9f5aed99fad9425213a96e98e6525dcf7e283'
HISTORICAL = frozenset(('native-felucca-184', 'native-v15', 'native-tether-12',
    'native-pcm24-v15', 'native-pcm24-felucca-184', 'workbench-v14',
    'sloop-wasm', 'felucca-wasm', 'pocket-v15'))


def plan_candidate(request):
    if (type(request) is not dict or type(request.get('profile')) is not str
            or request['profile'] not in CANDIDATES):
        raise ValueError('candidate-only private queue')
    return lab_contract.plan(request)


class CandidateRelease:
    """Trusted operator supplies independent manifest/release pins, private roots
    and admission/host policy. This is not a deployed host or remote identity."""
    def __init__(self, lab, manifest, manifest_sha, source_commit):
        if (type(source_commit) is not str or not re.fullmatch(r'[0-9a-f]{40}', source_commit)
                or source_commit in ('0'*40, execution_queue.PIN)):
            raise ValueError('separate candidate release required')
        self.lab = Path(lab).resolve()
        self.manifest = Path(manifest)
        self.manifest_sha = manifest_sha
        self.source_commit = source_commit
        self.verify_install()

    def verify_install(self):
        result = verify(self.lab, self.manifest, self.manifest_sha)
        if result['source_commit'] != self.source_commit:
            raise ValueError('release manifest identity mismatch')
        for module in (execution_queue, execution_admission, execution_worker, lab_contract):
            if Path(module.__file__).resolve().parent != self.lab:
                raise ValueError('runtime module outside verified root')
        if Path(__file__).resolve().parent != self.lab:
            raise ValueError('candidate composition outside verified root')
        if (set(lab_contract.PROFILES) != HISTORICAL | CANDIDATES
                or lab_contract.PCM24 != ORIGINAL or lab_contract.PCM24_CANDIDATE != ENGINE
                or any(lab_contract.PROFILES[n]['engine_sha256'] != ENGINE for n in CANDIDATES)):
            raise ValueError('candidate profile identity mismatch')
        # The operator must also provision an immutable trusted checkout; mode
        # checks are a useful guard, not a boundary against the host owner.
        if self.lab.stat().st_mode & 0o222 or any(p.stat().st_mode & 0o222 for p in self.lab.iterdir()):
            raise ValueError('runtime root must be read-only')
        return result

    def open_queue(self, path, consumers):
        self.verify_install()
        return execution_queue.Queue(path, plan_candidate, consumers, lab_pin=self.source_commit)

    def runtime(self, objects, runs, host_preflight, *, runtime_class=execution_worker.LocalRuntime):
        if not callable(host_preflight):
            raise ValueError('trusted host preflight required')
        def preflight(lab, pin, request):
            if Path(lab) != self.lab or pin != self.source_commit:
                return False
            try:
                self.verify_install()
                plan_candidate(request)
            except (OSError, ValueError, TypeError, KeyError):
                return False
            return host_preflight(lab, pin, request) is True
        return runtime_class(self.lab, objects, runs, self.source_commit, lab_contract.KIT_SHA256, preflight)
