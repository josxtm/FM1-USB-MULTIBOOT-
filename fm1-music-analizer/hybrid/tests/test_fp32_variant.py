import ast
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import fp32_variant as fp


class Variant(unittest.TestCase):
    def test_exact_delta(self):
        with tempfile.TemporaryDirectory() as root:
            audit = fp.prepare(root)
            modified = {n for n, v in audit.items() if v['stock'] != v['variant']}
            self.assertEqual(modified, fp.CONTEXTS | {fp.GRU})
            for name in fp.CONTEXTS:
                tree = ast.parse((Path(root)/'dettato'/name).read_text())
                helper = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)
                              and n.name == '_autocast')
                # Exercise the CUDA selector without initializing a CUDA runtime.
                from unittest.mock import Mock
                torch = Mock()
                namespace = {'torch': torch}
                exec(compile(ast.Module(body=[helper],type_ignores=[]),name,'exec'),namespace)
                namespace['_autocast'](Mock(device=Mock(type='cuda')) if name.startswith('drums') else 'cuda')
                torch.autocast.assert_called_once_with('cuda', enabled=False)
            gru = (Path(root)/'dettato'/fp.GRU).read_text()
            self.assertNotIn('torch._VF.gru', gru)
            self.assertIn('self.gru(self.ln(s).float())', gru)
        self.assertFalse(Path(root).exists())
        base = Path(fp.metadata.distribution('dettato').locate_file('dettato'))
        for name, pin in json.loads(fp.PINS.read_text()).items():
            self.assertEqual(fp.sha((base/name).read_bytes()), pin)

    def test_reject_drift(self):
        with tempfile.TemporaryDirectory() as root:
            pins = json.loads(fp.PINS.read_text())
            pins[fp.GRU] = '0'*64
            path = Path(root)/'invalid.json'
            path.write_text(json.dumps(pins))
            with patch.object(fp, 'PINS', path), self.assertRaisesRegex(ValueError,'source mismatch'):
                fp.prepare(root)

    def test_reject_other_autocast_or_bf16(self):
        for source in ['torch.autocast("cuda")','torch.autocast("cuda",enabled=True)',
                       'x.to(torch.bfloat16)']:
            with self.assertRaises(ValueError):
                fp.transform('new.py',source)

    def test_no_overwrite(self):
        with tempfile.TemporaryDirectory() as root:
            fp.prepare(root)
            with self.assertRaises(FileExistsError):
                fp.prepare(root)
