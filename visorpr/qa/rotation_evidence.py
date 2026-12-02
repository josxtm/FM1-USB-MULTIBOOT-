"""Read the actual rotation of the default display, not a requested rotation."""
import re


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
