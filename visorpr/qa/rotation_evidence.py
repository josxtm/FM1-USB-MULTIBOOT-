"""Read the actual rotation of the default display, not a requested rotation."""
import re
import struct


def display_rotation(dump):
    # A default-display header and DisplayRotation block are required.
    displays = re.split(r"(?m)^\s*Display: mDisplayId=(\d+)\b", dump)
    for i in range(1, len(displays)-1, 2):
        if displays[i] != "0":
            continue
        block = displays[i+1]
        rotation = re.search(r"(?m)^\s*mRotation=([0-3])(?:\s|$)", block)
        return int(rotation.group(1)) if rotation else None
    return None


def screenshot_orientation(png):
    """Check the actual captured display dimensions, independently of WM rotation."""
    if len(png) < 33 or png[:8] != b'\x89PNG\r\n\x1a\n' or png[8:16] != b'\x00\x00\x00\rIHDR':
        raise ValueError('Missing PNG IHDR')
    width,height=struct.unpack('>II',png[16:24])
    if not width or not height or width == height:
        raise ValueError('Invalid or ambiguous screenshot dimensions')
    return 'portrait' if height > width else 'landscape'
