"""Fail-closed classification of a completed WAV-to-CSV engine invocation.

The caller must obtain completion and event count from an authoritative engine
completion record. File existence, a header, and exit status alone are insufficient.
"""
import csv
import io
from pathlib import Path


def classify_csv_run(exit_code, csv_path, *, inference_complete=None, expected_events=None,
                     expected_header=None, export_error=False):
    if exit_code is None:
        return {'status': 'inference_incomplete', 'reason': 'process has not exited'}
    if not isinstance(exit_code, int) or isinstance(exit_code, bool):
        raise ValueError('exit code must be an integer or None')
    if exit_code != 0:
        return {'status': 'engine_error', 'reason': 'nonzero process exit', 'exit_code': exit_code}
    if export_error:
        return {'status': 'export_error', 'reason': 'reported export failure'}
    if inference_complete is not True or not isinstance(expected_events, int) or isinstance(expected_events, bool) or expected_events < 0:
        return {'status': 'inference_incomplete', 'reason': 'completion or authoritative event count not verified'}
    if not expected_header:
        return {'status': 'inference_incomplete', 'reason': 'expected CSV schema not verified'}
    path = Path(csv_path)
    if not path.is_file():
        return {'status': 'export_error', 'reason': 'CSV missing'}
    try:
        data = path.read_bytes()
        if not data or not data.endswith(b'\n'):
            return {'status': 'partial_file', 'reason': 'empty or unterminated CSV'}
        rows = list(csv.reader(io.StringIO(data.decode('utf-8-sig'), newline=''), strict=True))
    except (UnicodeError, csv.Error, OSError):
        return {'status': 'partial_file', 'reason': 'CSV unreadable or malformed'}
    if not rows or not rows[0] or any(not name for name in rows[0]) or len(set(rows[0])) != len(rows[0]):
        return {'status': 'partial_file', 'reason': 'missing or malformed header'}
    if list(expected_header) != rows[0]:
        return {'status': 'export_error', 'reason': 'unexpected CSV header'}
    if any(len(row) != len(rows[0]) for row in rows[1:]):
        return {'status': 'partial_file', 'reason': 'incomplete CSV row'}
    count = len(rows)-1
    if count != expected_events:
        return {'status': 'partial_file', 'reason': 'CSV count differs from completed inference', 'observed_events': count}
    return {'status': 'valid_with_notes' if count else 'valid_empty', 'events': count}
