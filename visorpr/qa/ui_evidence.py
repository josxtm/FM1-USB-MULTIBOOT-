"""Pure helpers for asserting accessibility evidence in VisorPR milestone QA."""
import re

APP = 'com.josxtm.visorpr'
PNG_ROW = re.compile(r'^Adjunto (\d+) · image/png · (\d+) KiB$')


def app_nodes(nodes):
    return [node for node in nodes if node.get('package') == APP]


def matching_text(nodes, text):
    return [n for n in app_nodes(nodes) if text in n.get('text', '').splitlines()]


def png_rows(nodes):
    """Return visible PNG attachment index and reported size; zero KiB may be rounded."""
    found = []
    for node in app_nodes(nodes):
        for line in node.get('text', '').splitlines():
            match = PNG_ROW.fullmatch(line)
            if match:
                found.append(tuple(map(int, match.groups())))
    return found


def single_png_preview(nodes):
    """A visible preview is UI evidence only, not proof of excluded overlay pixels."""
    rows = png_rows(nodes)
    previews = [n for n in app_nodes(nodes)
                if 'Vista previa de imagen' in n.get('content-desc', '').splitlines()]
    return len(rows) == 1 and rows[0][0] == 1 and len(previews) == 1


def same_bounds(before, after, tolerance=3):
    """Nonempty matching ID sets with complete four-coordinate bounds."""
    if not before or before.keys() != after.keys() or tolerance < 0:
        return False
    return all(len(a) == len(after[key]) == 4 and
               all(abs(x-y) <= tolerance for x,y in zip(a, after[key]))
               for key,a in before.items())
