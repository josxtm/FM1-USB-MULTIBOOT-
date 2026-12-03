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
from paired_feedback import compare_pair, compare_counterbalanced
from paired_ui_geometry import graph_geometry, verify_path, reconcile_occlusion
from scale_drag import comparable_drag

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



def exercise_feedback_pair(data):
    """Paired measurement with full closed evidence before and after the open drag.
    Accessibility may omit fully covered nodes, never exposed nodes.
    Existing smoke gates stay strict; incomparable measurements are reported.
    """
    report = {'status': 'not_comparable', 'trials': [], 'physical_fps': 'not_measured'}
    data['feedback_pair'] = report
    repeat = {'status': 'not_comparable', 'trials': [], 'physical_fps': 'not_measured'}
    data['feedback_counterbalanced'] = repeat
    is_open = False

    def snapshot(mode, label):
        nodes = hierarchy()
        (OUT / f'pair-{label}-ui.json').write_text(json.dumps([n.attrib for n in nodes], indent=2))
        return graph_geometry(nodes, mode, data['nodes'], allow_occluded=(mode == 'open'))

    def open_feedback():
        nonlocal is_open
        tap('Feedback')
        is_open = True
        find('Guardado local')
        find(description='Cerrar Feedback')

    def close_feedback():
        nonlocal is_open
        tap(description='Cerrar Feedback')
        is_open = False

    def measure(mode, initial, plan, label):
        verify_path(initial, plan.node, plan.delta)
        if mode == 'open' and plan.node not in initial['accessible_nodes']:
            raise ValueError('Drag target is not accessible with Feedback open')
        x,y = center(initial['nodes'][plan.node])
        dx,dy = plan.delta
        shell('dumpsys','gfxinfo',APP,'reset')
        shell('input','swipe',x,y,x+dx,y+dy,850)
        time.sleep(.35)
        raw = shell('dumpsys','gfxinfo',APP,'framestats')
        (OUT / f'pair-{label}-frames.txt').write_text(raw+'\n')
        observed = snapshot(mode, f'{label}-after')
        if mode == 'open':
            # Capture timings before closing. Recheck all nodes independently,
            # including nodes unavailable to accessibility behind the panel.
            close_feedback()
            full_after = snapshot('closed',f'{label}-after-uncovered')
            if full_after['nodes'].keys() != initial['nodes'].keys():
                raise AssertionError('Topology changed after uncovering Feedback')
            if any(not close_enough(initial['nodes'][k], full_after['nodes'][k])
                   for k in initial['nodes'] if k != plan.node):
                raise AssertionError('Another node moved during open paired drag')
            after = reconcile_occlusion(full_after, observed)
            if plan.node not in after['accessible_nodes']:
                raise ValueError('Drag target disappeared behind Feedback')
        else:
            after = observed
        trial = {'feedback':mode, 'source_commit':data['source_commit'],
                 'run_id':data['run_id'],'build':data['build'],
                 'viewport':initial['viewport'],'node':plan.node,
                 'delta':plan.delta,'duration_ms':850,'path_verified':True,
                 'before':initial['nodes'],'after':after['nodes']}
        if mode == 'open':
            trial['occluded_before'] = initial['occluded_nodes']
            trial['occluded_after'] = after['occluded_nodes']
            trial['full_after_uncovered'] = True
        repeat['trials'].append(trial)
        if len(repeat['trials']) <= 2:
            report['trials'].append(trial)
        if after['viewport'] != initial['viewport'] or after['panel'] != initial['panel']:
            raise ValueError('Viewport or panel moved during gesture')
        if after['nodes'].keys() != initial['nodes'].keys():
            raise AssertionError('Topology changed during paired drag')
        if any(not close_enough(initial['nodes'][k],after['nodes'][k]) for k in initial['nodes'] if k != plan.node):
            raise AssertionError('Another node moved during paired drag')
        a,b = initial['nodes'][plan.node],after['nodes'][plan.node]
        ax,ay=center(a); bx,by=center(b)
        if close_enough(a,b) or (bx-ax)*dx+(by-ay)*dy <= 0:
            raise AssertionError('Paired drag did not move its intended node')
        trial['stats']=summarize_frames(raw)
        return trial,after

    try:
        initial = snapshot('closed','closed-initial')
        open_feedback()
        opened = reconcile_occlusion(initial, snapshot('open','open-initial'))
        report['initial_occluded_nodes'] = opened['occluded_nodes']
        plan = comparable_drag(initial['nodes'],opened['nodes'],initial['viewport'],[opened['panel']])
        if plan is None or plan.node not in opened['accessible_nodes']:
            raise ValueError('No common safe path to accessible node')
        report['plan'] = {'node':plan.node,'delta':plan.delta,'swept':plan.swept,'panel':opened['panel']}
        screenshot('12-paired-feedback-open')
        close_feedback()
        current = snapshot('closed','closed-before')
        if current != initial:
            raise ValueError('Initial layout changed after panel close')
        # ABBA balances first/second position without changing the app build or
        # gesture. Every trial starts at the same measured layout, not merely
        # the previous trial's approximate endpoint.
        for index, mode in enumerate(('closed','open','open','closed'), 1):
            label = f'{index}-{mode}'
            if current['viewport'] != initial['viewport'] or not same_bounds(initial['nodes'],current['nodes']):
                raise ValueError('Trial did not start at the common layout')
            observed = current
            if mode == 'open':
                open_feedback()
                observed = reconcile_occlusion(current, snapshot('open',f'{label}-before'))
                if observed['panel'] != opened['panel']:
                    raise ValueError('Open trial does not match panel geometry')
            else:
                observed = snapshot('closed',f'{label}-before')
                if observed != current:
                    raise ValueError('Closed trial layout changed before gesture')
            trial, after = measure(mode,observed,plan,label)
            if index == 2:
                report.update(compare_pair(*report['trials']))
            if index < 4:
                # measure(open) has closed the panel; reverse on the full graph.
                full_after = snapshot('closed',f'{label}-reset-start')
                if full_after['viewport'] != initial['viewport'] or not same_bounds(after['nodes'],full_after['nodes']):
                    raise ValueError('Layout changed before restoration')
                reverse = (-plan.delta[0],-plan.delta[1])
                verify_path(full_after,plan.node,reverse)
                x,y = center(full_after['nodes'][plan.node])
                shell('input','swipe',x,y,x+reverse[0],y+reverse[1],850)
                current = snapshot('closed',f'{label}-reset')
                if current['viewport'] != initial['viewport'] or not same_bounds(initial['nodes'],current['nodes']):
                    raise ValueError('Reverse gesture did not restore starting layout')
        repeat.update(compare_counterbalanced(repeat['trials']))
    except ValueError as exc:
        if report['status'] != 'comparable':
            report['reason'] = str(exc)
        repeat['reason'] = str(exc)
    finally:
        if is_open:
            close_feedback()
        (OUT / 'feedback-pair.json').write_text(json.dumps(report,indent=2)+'\n')
        (OUT / 'feedback-counterbalanced.json').write_text(json.dumps(repeat,indent=2)+'\n')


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
        exercise_feedback_pair(data)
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
