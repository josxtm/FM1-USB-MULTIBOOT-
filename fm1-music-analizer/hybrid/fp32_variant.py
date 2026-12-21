"""Build a disposable Dettato 2.0.1 overlay. Never write into site-packages."""
import ast
import hashlib
from importlib import metadata
import json
from pathlib import Path
import re

PINS = Path(__file__).with_name('fp32-source.json')
CONTEXTS = {'transcriber/core.py', 'grouper/core.py', 'drums/infer.py'}
GRU = 'transcriber/model.py'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def transform(name, source):
    if name in CONTEXTS:
        old = ('dtype=torch.bfloat16, enabled=self.device.type == "cuda"' if name == 'drums/infer.py'
               else 'dtype=torch.bfloat16, enabled=str(device).startswith("cuda")')
        if source.count(old) != 1:
            raise ValueError(name)
        source = source.replace(old, 'enabled=False')
    elif name == GRU:
        # Keep the existing nn.GRU path, including the disabled AMP region.
        start = source.index('        if self.bf16 and x.is_cuda:')
        end = source.index('        o = self.out(h.to(s.dtype))', start)
        fallback = source[start:end].split('        else:\n')[1]
        source = source[:start] + ''.join(line[4:] for line in fallback.splitlines(True)) + source[end:]
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Attribute) and node.attr == 'bfloat16':
            raise ValueError('residual BF16 in ' + name)
        if isinstance(node, ast.Call) and getattr(node.func, 'attr', None) == 'autocast':
            if not any(k.arg == 'enabled' and isinstance(k.value, ast.Constant)
                       and k.value.value is False for k in node.keywords):
                raise ValueError('active autocast in ' + name)
    return source


def prepare(root):
    dist = metadata.distribution('dettato')
    if dist.version != '2.0.1':
        raise ValueError('requires Dettato 2.0.1')
    original = Path(dist.locate_file('dettato')).resolve()
    pins = json.loads(PINS.read_text())
    if {p.relative_to(original).as_posix() for p in original.rglob('*.py')} != set(pins):
        raise ValueError('unexpected source tree')
    target = Path(root).resolve() / 'dettato'
    if target.is_relative_to(original):
        raise ValueError('refuse stock path')
    target.mkdir()
    audit = {}
    for name, pin in pins.items():
        data = (original/name).read_bytes()
        if sha(data) != pin:
            raise ValueError('source mismatch: ' + name)
        source = data.decode()
        result = transform(name, source).encode()
        out = target/name
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(result)
        hits = [f'{i} {line.strip()}' for i,line in enumerate(source.splitlines(),1)
                if re.search(r'bf16|float16|autocast|\.half\(|tf32|float8', line, re.I)]
        if hits:
            audit[name] = dict(stock=pin, variant=sha(result), sites=hits)
    changed = {n for n,v in audit.items() if v['stock'] != v['variant']}
    if changed != CONTEXTS | {GRU}:
        raise ValueError('unexpected delta')
    return audit
