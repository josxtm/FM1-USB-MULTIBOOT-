"""QEMU board-only probe. No firmware, no audio, no physical USB."""
import hashlib
import json
import os
import pathlib
import subprocess
import sys

PIN = 'ca707edfc3b6c4a47eb241530561a3023241cc53cb94a1b5c83dd64978c1ce0f'

def require(condition, reason):
    if not condition:
        raise RuntimeError(reason)

qemu = pathlib.Path(sys.argv[1]).resolve(strict=True)
lib = pathlib.Path(sys.argv[2]).resolve(strict=True)
require(hashlib.sha256(qemu.read_bytes()).hexdigest() == PIN, 'QEMU hash mismatch')
env = dict(os.environ, LD_LIBRARY_PATH=str(lib))
commands = [dict(execute='qmp_capabilities'), dict(execute='query-status'),
            dict(execute='query-cpus-fast'),
            dict(execute='human-monitor-command', arguments={'command-line':'info mtree'}),
            dict(execute='quit')]
args = ['-S','-display','none','-serial','null','-monitor','none','-qmp','stdio','-nodefaults']
# A fresh temporary working directory prevents reuse of local state.
import tempfile
with tempfile.TemporaryDirectory() as work:
    def run(model):
        return subprocess.run([str(qemu),'-M',model,*args], cwd=work, env=env,
            input=''.join(json.dumps(c)+'\n' for c in commands), text=True,
            capture_output=True, timeout=10)
    panel = run('l6max-panel')
    require(panel.returncode == 0, panel.stderr)
    replies = [json.loads(line) for line in panel.stdout.splitlines() if line.strip()]
    require(not any('error' in x for x in replies), 'QMP error')
    vals = [x['return'] for x in replies if 'return' in x]
    require(len(vals) == 5, 'unexpected QMP reply count')
    require(vals[1] == {'status':'prelaunch','running':False}, 'panel not paused')
    require(len(vals[2]) == 1 and vals[2][0]['qom-type'] == 'cortex-m0-arm-cpu','CPU mismatch')
    for token in ['0000000008000000-0000000008003fff','0000000020000000-0000000020001fff','stm32l4x5-usart-base']:
        require(token in vals[3], 'missing mapping: '+token)
    require(any(x.get('event')=='SHUTDOWN' and x['data']['reason']=='host-qmp-quit' for x in replies), 'shutdown missing')
    main = run('l6max-main')
    require(main.returncode != 0 and 'cannot identify L6 MAIN firmware image' in main.stderr, 'MAIN missing firmware not rejected')
print(json.dumps({'qemu_sha256':PIN,'panel_prelaunch':'PASS','panel_cpu':'PASS','panel_mappings':'PASS','panel_shutdown':'PASS','main_no_firmware_rejected':'PASS','firmware_boot':'NOT_EXECUTED'},sort_keys=True))
