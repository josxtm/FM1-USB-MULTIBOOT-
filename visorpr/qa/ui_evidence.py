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


def launcher_anr_close_bounds(nodes):
    """Recognize only the observed Android system dialog for Pixel Launcher."""
    titles = [n for n in nodes if n.get('package') == 'android'
              and n.get('resource-id') == 'android:id/alertTitle'
              and n.get('text') == "Pixel Launcher isn't responding"]
    buttons = [n for n in nodes if n.get('package') == 'android'
               and n.get('resource-id') == 'android:id/aerr_close'
               and n.get('clickable') == 'true' and n.get('enabled') == 'true']
    if len(titles) != 1 or len(buttons) != 1:
        return None
    match = re.fullmatch(r'\[(\d+),(\d+)\]\[(\d+),(\d+)\]', buttons[0].get('bounds', ''))
    if not match:
        return None
    x1, y1, x2, y2 = map(int, match.groups())
    return (x1, y1, x2, y2) if x2 > x1 and y2 > y1 else None


def immersive_notice_bounds(nodes):
    """Recognize only the Android first-use fullscreen confirmation observed in CI."""
    titles = [n for n in nodes if n.get('package') == 'android'
              and n.get('resource-id') == 'android:id/immersive_cling_title'
              and n.get('text') == 'Viewing full screen']
    descriptions = [n for n in nodes if n.get('package') == 'android'
                    and n.get('resource-id') == 'android:id/immersive_cling_description'
                    and n.get('text') == 'To exit, swipe down from the top of your screen']
    buttons = [n for n in nodes if n.get('package') == 'android'
               and n.get('resource-id') == 'android:id/ok'
               and n.get('text') == 'Got it'
               and n.get('clickable') == 'true' and n.get('enabled') == 'true']
    if len(titles) != 1 or len(descriptions) != 1 or len(buttons) != 1:
        return None
    match = re.fullmatch(r'\[(\d+),(\d+)\]\[(\d+),(\d+)\]', buttons[0].get('bounds', ''))
    if not match:
        return None
    x1, y1, x2, y2 = map(int, match.groups())
    return (x1, y1, x2, y2) if x2 > x1 and y2 > y1 else None
