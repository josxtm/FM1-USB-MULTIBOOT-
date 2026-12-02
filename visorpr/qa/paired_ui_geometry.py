"""Read explicit, same-snapshot QA bounds; do not infer covered panel geometry."""
import re
from paired_feedback import valid_rect, same_rect

APP = 'com.josxtm.visorpr'
VIEWPORT_ID = 'visorpr_graph_viewport'
PANEL_ID = 'visorpr_feedback_panel'
NODE_PREFIX = 'Nodo FM1 '
BOUNDS = re.compile(r'\[(\d+),(\d+)\]\[(\d+),(\d+)\]')


def rect(node):
    m = BOUNDS.fullmatch(node.get('bounds', ''))
    if not m:
        raise ValueError('Missing physical bounds')
    r = tuple(map(int, m.groups()))
    if not valid_rect(r):
        raise ValueError('Invalid physical bounds')
    return r


def inside(a, b):
    return a[0] >= b[0] and a[1] >= b[1] and a[2] <= b[2] and a[3] <= b[3]


def separated(a, b, margin=4):
    return (a[2]+margin <= b[0] or b[2]+margin <= a[0]
            or a[3]+margin <= b[1] or b[3]+margin <= a[1])


def graph_geometry(hierarchy, feedback, expected_nodes, *, allow_occluded=False):
    if feedback not in ('closed', 'open') or type(expected_nodes) is not int or expected_nodes < 1:
        raise ValueError('Invalid requested scene')
    nodes = [n for n in hierarchy if n.get('package') == APP]
    viewports = [n for n in nodes if n.get('resource-id') == VIEWPORT_ID]
    panels = [n for n in nodes if n.get('resource-id') == PANEL_ID]
    if len(viewports) != 1 or len(panels) != (feedback == 'open'):
        raise ValueError('Unexpected viewport or panel visibility')
    viewport = rect(viewports[0])
    panel = rect(panels[0]) if panels else None
    if feedback == 'open' and not any('Cerrar Feedback' in n.get('content-desc','').splitlines() for n in nodes):
        raise ValueError('Feedback not expanded')
    found = {}
    for node in nodes:
        names = [s for s in node.get('content-desc','').splitlines() if s.startswith(NODE_PREFIX)]
        if not names:
            continue
        if len(names) != 1 or names[0] in found:
            raise ValueError('Ambiguous node identity')
        bounds = rect(node)
        if not inside(bounds, viewport):
            raise ValueError('Node outside viewport')
        found[names[0]] = bounds
    partial = allow_occluded and feedback == 'open'
    if (not partial and len(found) != expected_nodes) or (partial and not 0 < len(found) <= expected_nodes):
        raise ValueError('Incomplete graph visibility')
    return {'viewport': viewport, 'panel': panel, 'nodes': found}



def reconcile_occlusion(full, opened, tolerance=3):
    """Use a complete closed scene to account for nodes fully covered by Feedback.
    Never accept an absent exposed node, new identity or shifted exposed bounds.
    Before and after the open gesture, obtain independent complete closed scenes.
    """
    if full['panel'] is not None or opened['panel'] is None or full['viewport'] != opened['viewport']:
        raise ValueError('Noncomparable viewport or panel state')
    all_nodes, visible = full['nodes'], opened['nodes']
    if not visible or not visible.keys() <= all_nodes.keys():
        raise ValueError('Unexpected open graph identity')
    for key, bounds in visible.items():
        if not same_rect(all_nodes[key], bounds, tolerance):
            raise ValueError('Visible node geometry changed')
    missing = sorted(all_nodes.keys() - visible.keys())
    if any(not inside(all_nodes[key], opened['panel']) for key in missing):
        raise ValueError('Missing node not fully covered by Feedback')
    return {'viewport': opened['viewport'], 'panel': opened['panel'],
            'nodes': dict(all_nodes), 'accessible_nodes': sorted(visible),
            'occluded_nodes': missing}


def verify_path(scene, target, delta, margin=4):
    if target not in scene['nodes'] or len(delta) != 2 or any(type(x) is not int for x in delta):
        raise ValueError('Invalid gesture')
    dx,dy = delta
    if (dx == dy == 0) or (dx and dy) or margin < 0:
        raise ValueError('Invalid gesture')
    a,b,c,d = scene['nodes'][target]
    swept = (min(a,a+dx), min(b,b+dy), max(c,c+dx), max(d,d+dy))
    obstacles = [r for key,r in scene['nodes'].items() if key != target]
    if scene['panel'] is not None:
        obstacles.append(scene['panel'])
    if not inside(swept, scene['viewport']) or not all(separated(swept,r,margin) for r in obstacles):
        raise ValueError('Path obstructed or outside viewport')
    return swept
