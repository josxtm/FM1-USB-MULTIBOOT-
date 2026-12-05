"""Transfer contract for Dot's empty-mask fix; not integrated in private FM1."""
from math import isfinite

def selected_stereo_max(weights, positions):
    """Return None for no selected evidence; otherwise the maximum absolute position."""
    weights, positions = list(weights), list(positions)
    if len(weights) != len(positions) or not all(isfinite(x) for x in weights+positions):
        raise ValueError('incompatible or nonfinite evidence')
    selected = [abs(p) for w,p in zip(weights,positions) if w > 0.05]
    return max(selected) if selected else None
