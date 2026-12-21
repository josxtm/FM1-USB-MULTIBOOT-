import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import torch
from dettato import Dettato
from dettato.drums import DrumTranscriber

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from msi_probe import fixture, preflight, digest, GIB
from msi_backend import exclusive, run_local
from test_cuda_device import FakeCuda, fake

RAM = (16*GIB, 12*GIB)


def provider(**kw):
    c = FakeCuda(**kw)
    c.get_device_name = lambda _: 'NVIDIA GeForce GTX 1060 6GB'
    c.synchronize = Mock()
    c.is_bf16_supported = Mock(return_value=False)
    t = fake(c)
    t.__version__ = '2.6.0+cu124'
    t.ones = Mock(return_value=torch.ones((16,16)))
    return t


class MSI(unittest.TestCase):
    def test_cpu_operator_real(self):
        self.assertEqual(preflight('cpu', torch, RAM)['device'], 'cpu')

    def test_dettato_routing_real_features_stub_weights(self):
        with tempfile.TemporaryDirectory() as d:
            wav = Path(d)/'fixture.wav'
            fixture(wav)
            self.assertEqual(digest(wav), 'ec2d5c4bf81b07c683e099a7de69b3422c0c667746d6f80462e450b605877143')
            drums = DrumTranscriber.__new__(DrumTranscriber)
            drums.probabilities = Mock(return_value={'router': 0.1})
            drums.decode = Mock(return_value=([], [], [], 'stub'))
            engine = Dettato(None, None, None, drums, 'cpu')
            engine.pitched = Mock(return_value=(None, None, dict(transcribed=0,dropped=0,inserted=0), [], {}))
            with patch.object(drums, 'transcribe', wraps=drums.transcribe) as spy:
                result = engine.transcribe(wav)
                spy.assert_called_once()
                self.assertEqual(len(spy.call_args.args[0]), 88200)
            self.assertEqual(engine.pitched.call_args.args[0].shape, (32000,))
            self.assertEqual(result.info['drums']['model'], 'stub')
            self.assertEqual(drums.probabilities.call_args.args[0].shape[1], 280)

    def test_pascal_no_silent_fallback(self):
        t = provider()
        with self.assertRaisesRegex(RuntimeError, 'BF16'):
            preflight('cuda', t, RAM)
        t.cuda.is_bf16_supported.assert_called_once_with(including_emulation=False)
        t.ones.assert_called_once_with((16,16), device='cuda:0')

    def test_provider_and_memory(self):
        for kw in [dict(total=3*GIB,free=2*GIB), dict(free=7*GIB), dict(free=GIB),
                   dict(cap=(7,5)), dict(arch=['sm_80']), dict(available=False)]:
            with self.subTest(kw=kw), self.assertRaises(RuntimeError):
                preflight('cuda', provider(**kw), RAM)
        for memory in [(8*GIB,6*GIB), (16*GIB,2*GIB)]:
            with self.assertRaises(RuntimeError):
                preflight('cpu', torch, memory)
        with self.assertRaises(RuntimeError):
            preflight('cuda', torch, RAM)

    def test_operator_failure(self):
        t = provider()
        t.ones.side_effect = RuntimeError('operator')
        with self.assertRaisesRegex(RuntimeError, 'operator'):
            preflight('cuda', t, RAM)

    @unittest.skipUnless(sys.platform == 'win32', 'requires Windows')
    def test_windows_lock(self):
        with tempfile.TemporaryDirectory() as d:
            with exclusive(Path(d)):
                with self.assertRaises(OSError), exclusive(Path(d)):
                    self.fail('second lock acquired')
            with exclusive(Path(d)):
                pass

    @unittest.skipIf(sys.platform == 'win32', 'non-Windows rejection')
    def test_backend_platform(self):
        with self.assertRaises(RuntimeError):
            run_local('.', 'cpu', 'absent')

class JobSimulation(unittest.TestCase):
    def simulate(self, timeout=False, denied=False):
        from contextlib import nullcontext
        jobs = Mock(JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE=8192, JOB_OBJECT_LIMIT_JOB_MEMORY=512)
        jobs.QueryInformationJobObject.return_value = {'BasicLimitInformation': {}}
        child, thread = Mock(), Mock()
        proc = Mock()
        proc.CreateProcess.return_value = child, thread, 1, 2
        proc.GetExitCodeProcess.return_value = 0
        event = Mock(WAIT_OBJECT_0=0)
        event.WaitForSingleObject.return_value = 258 if timeout else 0
        api = Mock()
        modules = dict(win32job=jobs, win32api=api, win32process=proc,
                       win32event=event, win32con=Mock(CREATE_SUSPENDED=4))
        order = Mock()
        order.attach_mock(jobs.AssignProcessToJobObject, 'assign')
        order.attach_mock(proc.ResumeThread, 'resume')
        if denied:
            jobs.AssignProcessToJobObject.side_effect = PermissionError
        with tempfile.TemporaryDirectory() as d, patch.dict(sys.modules, modules), \
                patch('sys.platform', 'win32'), patch('msi_backend.exclusive', return_value=nullcontext()):
            if denied:
                with self.assertRaises(PermissionError):
                    run_local(d, 'cpu', 'manifest')
                api.TerminateProcess.assert_called_once_with(child, 1)
                proc.ResumeThread.assert_not_called()
            elif timeout:
                with self.assertRaises(TimeoutError):
                    run_local(d, 'cpu', 'manifest')
                jobs.TerminateJobObject.assert_called_once()
            else:
                run_local(d, 'cpu', 'manifest')
                self.assertEqual([x[0] for x in order.mock_calls], ['assign','resume'])
            self.assertEqual(proc.CreateProcess.call_args.args[5], 4)
            self.assertEqual(jobs.SetInformationJobObject.call_args.args[2]['JobMemoryLimit'], 10*GIB)
            jobs.CreateJobObject.return_value.Close.assert_called_once()
            child.Close.assert_called_once()
            thread.Close.assert_called_once()

    def test_suspended_before_assignment(self):
        self.simulate()

    def test_timeout_tree(self):
        self.simulate(timeout=True)

    def test_assignment_denied(self):
        self.simulate(denied=True)
