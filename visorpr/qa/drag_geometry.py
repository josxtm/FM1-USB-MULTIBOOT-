"""Find a collision-free gesture inside the observed graph envelope."""
def intersects(a, b, margin=4):
    return not (a[2] + margin <= b[0] or b[2] + margin <= a[0]
                or a[3] + margin <= b[1] or b[3] + margin <= a[1])


def safe_drag_delta(nodes, target, preferred_sign=1):
    if target not in nodes or preferred_sign not in (-1, 1):
        raise ValueError('Invalid drag target or direction')
    x1, y1, x2, y2 = nodes[target]
    envelope = (min(r[0] for r in nodes.values()), min(r[1] for r in nodes.values()),
                max(r[2] for r in nodes.values()), max(r[3] for r in nodes.values()))
    others = [r for key, r in nodes.items() if key != target]
    for vertical in (True, False):
        for sign in (preferred_sign, -preferred_sign):
            for distance in (100, 80, 60, 40):
                dx, dy = (0, sign * distance) if vertical else (sign * distance, 0)
                swept = (min(x1, x1+dx), min(y1, y1+dy), max(x2, x2+dx), max(y2, y2+dy))
                if (swept[0] < envelope[0] or swept[1] < envelope[1]
                        or swept[2] > envelope[2] or swept[3] > envelope[3]):
                    continue
                if not any(intersects(swept, other) for other in others):
                    return dx, dy
    raise ValueError('No collision-free drag path in observed graph')
