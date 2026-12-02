"""Collect a reference trace from the bundled FM1 graph on a disposable emulator."""
import json
import os
import re
import time
from pathlib import Path

from device_smoke import APP, adb, shell, rotate, find, tap, center, close_enough, hierarchy, screenshot
from frame_stats import summarize_frames

OUT = Path('app/build/reports/device/performance')


def run():
    if '1' not in (shell('getprop', 'ro.kernel.qemu'), shell('getprop', 'ro.boot.qemu')):
        raise RuntimeError('Only a disposable Android emulator is supported')
    OUT.mkdir(parents=True, exist_ok=True)
    shell('wm', 'size', '1200x1920')
    shell('wm', 'density', '160')
    shell('settings', 'put', 'system', 'accelerometer_rotation', '0')
    rotate(1)
    shell('am', 'force-stop', APP)
    start = shell('am', 'start', '-W', '-n', APP + '/.MainActivity')
    (OUT / 'cold-start.txt').write_text(start + '\n')
    total = re.search(r'^TotalTime:\s*(\d+)', start, re.M)
    if not total or int(total[1]) <= 0:
        raise AssertionError('No valid Android launch timing')
    tap('Relaciones')
    tap('FM1 histórico')
    find('FM1 · Topología histórica')
    find('Sin conexión · 01/12/2026 04:14 UTC · 16 nodos / 23 aristas declaradas')
    nodes = {n.get('content-desc') for n in hierarchy()
             if n.get('package') == APP and n.get('content-desc', '').startswith('Nodo FM1 ')}
    if len(nodes) != 16:
        raise AssertionError(f'Expected 16 visible historical nodes, got {len(nodes)}')
    node = 'Nodo FM1 analyzer'
    data = {'environment': 'disposable emulator', 'model': shell('getprop', 'ro.product.model'),
            'api': shell('getprop', 'ro.build.version.sdk'), 'size': shell('wm', 'size'),
            'density': shell('wm', 'density'), 'source_commit': os.getenv('GITHUB_SHA'),
            'run_id': os.getenv('GITHUB_RUN_ID'), 'build': os.getenv('VISORPR_TEST_VARIANT', 'unknown'),
            'graph': 'bundled historical FM1', 'nodes': len(nodes), 'edges': 23,
            'cold_launch_am_total_ms': int(total[1]), 'trials': [], 'completed': False}
    try:
        # Measure a known actual drag; hierarchy inspection stays outside the interval.
        for i in range(4):
            rect = find(description=node)
            x, y = center(rect)
            dx = 80 if i % 2 == 0 else -80
            shell('dumpsys', 'gfxinfo', APP, 'reset')
            shell('input', 'swipe', x, y, x + dx, y, 850)
            time.sleep(0.35)
            raw = shell('dumpsys', 'gfxinfo', APP, 'framestats')
            (OUT / f'trial-{i+1}.txt').write_text(raw + '\n')
            stats = summarize_frames(raw)
            stats['drag_moved_node'] = not close_enough(rect, find(description=node))
            if not stats['drag_moved_node']:
                raise AssertionError('The test gesture did not move the node')
            data['trials'].append(stats)
        screenshot('06-performance-tablet')
        tap('Agenda')
        find('Agenda de PR')
        data['completed'] = True
    except Exception as exc:
        data['error'] = str(exc)
        screenshot('performance-failure')
        raise
    finally:
        (OUT / 'summary.json').write_text(json.dumps(data, indent=2) + '\n')
        print(json.dumps(data))


if __name__ == '__main__':
    run()
