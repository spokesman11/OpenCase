"""Dry run only. Count complete press/release cycles of one owner-selected key."""
import argparse
import re
import sys

KEYS = ("KEY_CAMERA", "KEY_VOLUMEUP", "KEY_VOLUMEDOWN", "KEY_PLAYPAUSE", "KEY_ENTER")


def preview(lines, key):
    if key not in KEYS:
        raise ValueError("unsupported candidate")
    pattern = re.compile(r"(?:^|\s)(/dev/input/event\d+):\s+EV_KEY\s+" + key +
                         r"\s+(DOWN|UP|REPEAT)\s*$")
    down = set()
    for line in lines:
        match = pattern.search(line)
        if not match:
            continue
        source, action = match.groups()
        if action == "DOWN":
            down.add(source)
        elif action == "UP" and source in down:
            down.remove(source)
            yield "DRY RUN: play/pause"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("key", choices=KEYS)
    for result in preview(sys.stdin, parser.parse_args().key):
        print(result, flush=True)
