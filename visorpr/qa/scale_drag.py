"""Plan comparable, collision-free QA gestures from observed UI bounds only."""
from dataclasses import dataclass


@dataclass(frozen=True)
class DragPlan:
    node: str
    delta: tuple[int, int]
    swept: tuple[int, int, int, int]


def valid_rect(rect):
    return (len(rect) == 4 and all(type(v) is int for v in rect)
            and rect[0] < rect[2] and rect[1] < rect[3])


def inside(a, b):
    return a[0] >= b[0] and a[1] >= b[1] and a[2] <= b[2] and a[3] <= b[3]


def separated(a, b, margin):
    return (a[2] + margin <= b[0] or b[2] + margin <= a[0]
            or a[3] + margin <= b[1] or b[3] + margin <= a[1])


def comparable_drag(closed, opened, viewport, overlays=(), *, min_distance=40,
                    max_distance=100, margin=4):
    """Return the longest identical gesture clear in both views, or None.

    All inputs are observed physical pixels. A layout change is an explicit error,
    not a paired benchmark. An unavailable path is not a successful drag.
    Caller must still confirm movement and isolation from the observed UI.
    """
    if (not closed or closed != opened or not valid_rect(viewport)
            or any(not valid_rect(r) or not inside(r, viewport) for r in closed.values())
            or any(not valid_rect(r) for r in overlays)
            or not all(type(v) is int for v in (min_distance, max_distance, margin))
            or not 1 <= min_distance <= max_distance <= 10000 or margin < 0):
        raise ValueError('Invalid or noncomparable graph bounds')
    # Sort IDs to eliminate dependence on accessibility traversal order.
    for distance in range(max_distance, min_distance - 1, -1):
        for node in sorted(closed):
            x1, y1, x2, y2 = closed[node]
            others = [r for key, r in closed.items() if key != node]
            for dx, dy in ((0, distance), (0, -distance), (distance, 0), (-distance, 0)):
                swept = (min(x1, x1+dx), min(y1, y1+dy), max(x2, x2+dx), max(y2, y2+dy))
                if inside(swept, viewport) and all(separated(swept, r, margin) for r in (*others, *overlays)):
                    return DragPlan(node, (dx, dy), swept)
    return None
