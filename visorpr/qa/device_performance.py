"""Collect a reference trace from the bundled FM1 graph on a disposable emulator."""
import json
import os
import re
import time
from pathlib import Path

from device_smoke import APP, shell, rotate, find, tap, center, close_enough, hierarchy, screenshot, bounds_pattern, until
from ui_evidence import app_nodes, matching_text, png_rows, single_png_preview, same_bounds
from drag_geometry import safe_drag_delta
from frame_stats import summarize_frames

OUT = Path('app/build/reports/device/performance')


def visible_nodes():
    result = {}
    for n in hierarchy():
        label = n.get('content-desc', '')
        if n.get('package') != APP or not label.startswith('Nodo FM1 '):
            continue
        match = bounds_pattern.fullmatch(n.get('bounds', ''))
        if match:
            rect = tuple(map(int, match.groups()))
            if rect[2] > rect[0] and rect[3] > rect[1]:
                result[label] = rect
    return result


def exercise_packet_and_capture(data, node):
    before = visible_nodes()
    tap('Paquetes registrados (7)')
    tap('GOD-TEST-001:analyzer')
    find('Recorrido observado · 1 aristas')
    find('2026-11-30T03:36:20.438Z · RECEIVED · orders:analyzer:order')
    find('2026-11-30T03:36:44.480Z · COMPLETED · orders:analyzer:order')
    screenshot('08-historical-packet')
    tap('Limpiar selección')
    find('Selecciona un nodo o paquete. Los avisos representan registros observados.')
    tap(description=node)
    if not same_bounds(before, visible_nodes()):
        raise AssertionError('Packet selection changed saved graph layout')
    data['historical_packet_selection'] = True

    # Fresh historical note: the earlier smoke note has a different origin.
    tap('Feedback')
    tap('Nueva nota')
    find('Relaciones · FM1 histórico / node:analyzer')
    find('Guardado local')
    if png_rows(hierarchy()):
        raise AssertionError('Fresh note unexpectedly has PNG attachments')
    tap(kind='android.widget.EditText')
    note = 'FM1 capture regression'
    shell('input', 'text', note.replace(' ', '%s'))
    find(note, kind='android.widget.EditText')
    shell('input', 'keyevent', 'KEYCODE_BACK')
    find('Guardado local')
    screenshot('09-feedback-before-capture')
    tap('📷 Captura')
    until('one PNG attachment and preview', lambda: single_png_preview(hierarchy()))
    screenshot('10-feedback-capture-preview')
    tap(description='Cerrar Feedback')
    # A true process restart, rather than only reopening the same UI.
    old_pid = shell('pidof', APP)
    shell('am', 'force-stop', APP)
    shell('am', 'start', '-W', '-n', APP + '/.MainActivity')
    new_pid = shell('pidof', APP)
    if not old_pid or not new_pid or old_pid == new_pid:
        raise AssertionError('Process restart not established')
    find('FM1 · Topología histórica')
    tap('Feedback')
    find(note, kind='android.widget.EditText')
    until('PNG restored after restart', lambda: single_png_preview(hierarchy()))
    screenshot('11-feedback-restored-capture')
    tap('Quitar')

    def attachment_removed():
        nodes = app_nodes(hierarchy())
        return (bool(matching_text(nodes, 'Nueva nota')) and not png_rows(nodes)
                and not any('Vista previa de imagen' in n.get('content-desc','').splitlines() for n in nodes))

    until('PNG removed from note', attachment_removed)
    tap(description='Cerrar Feedback')
    find(description=node)
    if not same_bounds(before, visible_nodes()):
        raise AssertionError('Capture/restart changed FM1 layout')
    data['capture_preview_restart_and_removal'] = True
    # Release is non-debuggable; UI preview does not establish exact PNG pixels.
    data['capture_excludes_overlay_pixels'] = 'not_verified'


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
    node = 'Nodo FM1 analyzer'
    tap(description=node)
    find(description=node)
    nodes = visible_nodes()
    if len(nodes) != 16:
        raise AssertionError(f'Expected 16 visible historical nodes, got {len(nodes)}')
    data = {'environment': 'disposable emulator', 'model': shell('getprop', 'ro.product.model'),
            'api': shell('getprop', 'ro.build.version.sdk'), 'size': shell('wm', 'size'),
            'density': shell('wm', 'density'), 'source_commit': os.getenv('GITHUB_SHA'),
            'run_id': os.getenv('GITHUB_RUN_ID'), 'build': os.getenv('VISORPR_TEST_VARIANT', 'unknown'),
            'graph': 'bundled historical FM1', 'nodes': len(nodes), 'edges': 23,
            'cold_launch_am_total_ms': int(total[1]), 'trials': [], 'completed': False}
    try:
        # Measure a known actual drag; hierarchy inspection stays outside the interval.
        for i in range(4):
            before = visible_nodes()
            if set(before) != set(nodes):
                raise AssertionError('Visible topology changed before drag')
            rect = before[node]
            x, y = center(rect)
            # Choose a swept rectangle free of other nodes, preferring vertical
            # travel. Horizontal spacing is tight in the default FM1 grid.
            dx, dy = safe_drag_delta(before, node, preferred_sign=1 if i % 2 == 0 else -1)
            shell('dumpsys', 'gfxinfo', APP, 'reset')
            shell('input', 'swipe', x, y, x + dx, y + dy, 850)
            time.sleep(0.35)
            raw = shell('dumpsys', 'gfxinfo', APP, 'framestats')
            (OUT / f'trial-{i+1}.txt').write_text(raw + '\n')
            after = visible_nodes()
            stats = summarize_frames(raw)
            stats['gesture_delta_px'] = [dx, dy]
            stats['before_bounds'] = before
            stats['after_bounds'] = after
            stats['drag_moved_node'] = node in after and not close_enough(rect, after[node])
            stats['other_nodes_unchanged'] = set(before) == set(after) and all(
                close_enough(before[key], after[key]) for key in before if key != node)
            data['trials'].append(stats)
            if not stats['drag_moved_node'] or not stats['other_nodes_unchanged']:
                raise AssertionError('Drag did not move only the intended node')
            moved_x, moved_y = center(after[node])
            if (moved_x-x)*dx + (moved_y-y)*dy <= 0:
                raise AssertionError('Drag moved in the wrong direction')
        screenshot('06-performance-tablet')
        # Inspect the new source dialog outside the measured frame intervals.
        before_sources = visible_nodes()
        tap('Fuentes')
        find('Cobertura de telemetría FM1')
        find('Mapa: FM1 AUTO-RESOLVE GOD MODE v1.0')
        screenshot('07-fm1-source-coverage')
        tap('Cerrar')
        find(description=node)
        after_sources = visible_nodes()
        if set(before_sources) != set(after_sources) or not all(
                close_enough(before_sources[key], after_sources[key]) for key in before_sources):
            raise AssertionError('Opening source coverage changed graph positions')
        data['source_dialog_preserved_layout'] = True
        exercise_packet_and_capture(data, node)
        tap('Agenda')
        find('Agenda de PR')
        data['completed'] = True
    except Exception as exc:
        data['error'] = str(exc)
        screenshot('performance-failure')
        (OUT / 'last-ui.json').write_text(json.dumps(visible_nodes(), indent=2) + '\n')
        raise
    finally:
        (OUT / 'summary.json').write_text(json.dumps(data, indent=2) + '\n')
        print(json.dumps(data))


if __name__ == '__main__':
    run()
