"""One-to-one scientific scoring outside the stock engine."""

from collections import defaultdict

import networkx as nx

from references import TONAL


def solve(edges, forced=(), absent=()):
    """Maximize flow and minimize weighted cost after fixing the supplied edges."""
    graph = nx.DiGraph()
    source, sink = ('source',), ('sink',)
    graph.add_nodes_from((source, sink))
    occupied = {node for pair in forced for node in pair} | set(absent)
    for (left, right), cost in edges.items():
        if left in occupied or right in occupied:
            continue
        graph.add_edge(source, left, capacity=1, weight=0)
        graph.add_edge(left, right, capacity=1, weight=cost)
        graph.add_edge(right, sink, capacity=1, weight=0)
    flow = nx.max_flow_min_cost(graph, source, sink)
    pairs = tuple(forced) + tuple(pair for pair in edges if flow.get(pair[0], {}).get(pair[1]))
    return len(pairs), sum(edges[pair] for pair in pairs)


def match(reference, predictions, *, tolerance=50000, full=False):
    """Match one pitch and one view, using integer microseconds for every edge."""
    def indexed(rows, partition):
        result = {}
        for identifier, start, end in rows:
            node = (partition, identifier)
            if (not isinstance(identifier, str) or not identifier or node in result
                    or type(start) is not int or start < 0
                    or (end is not None and (type(end) is not int or end < start))):
                raise ValueError('invalid note identity or time')
            result[node] = (start, end)
        return result

    if type(tolerance) is not int or tolerance < 0:
        raise ValueError('invalid integer attack tolerance')
    refs, preds = indexed(reference, 'ref'), indexed(predictions, 'pred')
    errors = {}
    for (left, (rs, re)) in sorted(refs.items()):
        for (right, (ps, pe)) in sorted(preds.items()):
            attack = abs(rs - ps)
            if attack > tolerance:
                continue
            finish = 0
            if full:
                if re is None or pe is None:
                    continue
                finish = abs(re - pe)
                if finish * 5 > max(250000, re - rs):
                    continue
            errors[left, right] = (attack, finish)

    # Every feasible sum of finish errors is less than scale, so attack wins exactly.
    scale = 1 + min(len(refs), len(preds)) * max((error[1] for error in errors.values()), default=0)
    costs = {pair: attack * scale + finish for pair, (attack, finish) in errors.items()}
    neighbors = nx.Graph(costs.keys())
    selected = []
    ambiguous = set()
    for component in nx.connected_components(neighbors):
        edges = {pair: value for pair, value in costs.items() if pair[0] in component}
        # A complete bipartite component with one cost has a closed-form optimum.
        # Every matching of maximum cardinality has the same cost, so sorted
        # pairing preserves the existing canonical tie break exactly.
        left_nodes = sorted({pair[0] for pair in edges})
        right_nodes = sorted({pair[1] for pair in edges})
        if (len(edges) == len(left_nodes) * len(right_nodes)
                and len(set(edges.values())) == 1):
            selected.extend(zip(left_nodes, right_nodes))
            if len(left_nodes) > 1 or len(right_nodes) > 1:
                ambiguous.update(component)
            continue
        optimum = solve(edges)
        possibilities = [(left, right) for left, right in edges if solve(edges, ((left, right),)) == optimum]
        choices = defaultdict(int)
        for left, right in possibilities:
            choices[left] += 1
            choices[right] += 1
        for node, count in choices.items():
            if count > 1 or solve(edges, absent=(node,)) == optimum:
                ambiguous.add(node)

        forced, used = [], set()
        for pair in possibilities:
            if not used.intersection(pair) and solve(edges, (*forced, pair)) == optimum:
                forced.append(pair)
                used.update(pair)
                if len(forced) == optimum[0]:
                    break
        selected.extend(forced)

    pairs = [{'reference_id': left[1], 'prediction_id': right[1],
              'attack_error_us': errors[left, right][0], 'end_error_us': errors[left, right][1] if full else None}
             for left, right in sorted(selected)]
    return {'tp': len(pairs), 'fp': len(preds) - len(pairs), 'fn': len(refs) - len(pairs), 'pairs': pairs,
            'ambiguous_reference_ids': sorted(node[1] for node in ambiguous if node[0] == 'ref'),
            'ambiguous_prediction_ids': sorted(node[1] for node in ambiguous if node[0] == 'pred')}


def score_view(case_id, policy, notes, predictions, *, role, coverage, view, abstained=0, device_role_labels=True):
    """Emit the HANDOFF metrics row and explicit identity evidence for one view."""
    views = {'attack': (50000, False), 'attack20': (20000, False), 'complete': (50000, True),
             'drums_attack': (50000, False)}
    if (view not in views or coverage not in ('exhaustive', 'partial', 'none')
            or type(abstained) is not int or abstained < 0):
        raise ValueError('invalid scoring view')
    if role == 'aggregate':
        if view == 'drums_attack' or coverage not in ('exhaustive', 'none'):
            raise ValueError('aggregate scoring requires exhaustive tonal coverage')
        selected_roles = TONAL
    elif role not in TONAL | {'drums'} or (role == 'drums') != (view == 'drums_attack'):
        raise ValueError('invalid role for scoring view')
    elif not device_role_labels:
        raise ValueError('per-role scoring requires independently resolved roles')
    else:
        selected_roles = {role}

    tolerance, full = views[view]
    grouped = defaultdict(lambda: ([], []))
    row_ids = (set(), set())
    for side, rows in enumerate((notes, predictions)):
        for row in rows:
            row_role = row['role']
            allowed_unlabeled = side == 1 and role == 'aggregate' and row_role is None
            if row_role not in selected_roles and not allowed_unlabeled:
                continue
            identity = row['note_id'] if side == 0 else row['prediction_id']
            if identity in row_ids[side] or type(row['pitch']) is not int or not 0 <= row['pitch'] <= 127:
                raise ValueError('invalid or duplicate scoring identity')
            row_ids[side].add(identity)
            # Unpaired commands retain attack truth. Unknown ends cannot define a
            # false-positive denominator for a complete-note view.
            if full and row['end_us'] is None:
                if side == 0:
                    coverage = 'partial'
                    continue
            grouped[row['pitch']][side].append((identity, row['start_us'], row['end_us']))

    measured = [match(left, right, tolerance=tolerance, full=full)
                for left, right in grouped.values()] if coverage != 'none' else []
    tp, fp, fn = (sum(row[key] for row in measured) for key in ('tp', 'fp', 'fn'))
    identities = {key: sorted({identity for row in measured for identity in row[key]})
                  for key in ('ambiguous_reference_ids', 'ambiguous_prediction_ids')}
    metrics = {'case_id': case_id, 'policy_id': policy, 'view': view, 'role': role, 'coverage': coverage,
               'tp': tp if coverage != 'none' else None,
               'fp': fp if coverage == 'exhaustive' else None,
               'fn': fn if coverage != 'none' else None,
               'ambiguous': sum(map(len, identities.values())) if measured or coverage != 'none' else None,
               'abstained': abstained, 'precision': tp / (tp + fp) if coverage == 'exhaustive' and tp + fp else None,
               'recall': tp / (tp + fn) if coverage != 'none' and tp + fn else None,
               'f1': 2 * tp / (2 * tp + fp + fn) if coverage == 'exhaustive' and 2 * tp + fp + fn else None}
    return {'metrics': metrics, **identities,
            'pairs': sorted((pair for row in measured for pair in row['pairs']),
                            key=lambda pair: pair['reference_id'])}
