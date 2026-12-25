"""Read-only Liberty 4 Pro HID monitor. No volume injection."""
import argparse
import re
import subprocess
import time
from pathlib import Path

ADB = [str(Path(__file__).resolve().parents[1] / "private/platform-tools/adb.exe"), "-d"]


def node_for(listing):
    matches = re.findall(r'add device \d+: (/dev/input/event\d+)\s+name:\s*"soundcore Liberty 4 Pro"', listing)
    if len(matches) != 1:
        raise ValueError("Expected exactly one connected Liberty 4 Pro input node")
    return matches[0]


def events(lines):
    scan = down = None
    for line in lines:
        match = re.match(r"\[\s*([0-9.]+)\]\s+EV_(MSC|KEY|SYN)\s+(\S+)\s+(\S+)", line)
        if not match:
            continue
        stamp, kind, code, value = match.groups()
        if kind == "MSC" and code == "MSC_SCAN":
            scan = value.lower()
        elif kind == "KEY":
            if code == "KEY_VOLUMEDOWN" and scan == "000c00ea":
                if value == "DOWN" and down is None:
                    down = float(stamp)
                elif value == "UP" and down is not None:
                    if 0 <= float(stamp) - down < 1:
                        yield down, (float(stamp) - down) * 1000
                    down = None
            else:
                down = None
            scan = None
        elif kind == "SYN":
            scan = None
            if code == "SYN_DROPPED":
                down = None


def volume():
    output = subprocess.check_output(ADB + ["shell", "cmd", "media_session", "volume",
                                            "--stream", "3", "--get"], text=True, timeout=8)
    match = re.search(r"volume is (\d+) in range \[(\d+)\.\.(\d+)\]", output)
    if not match:
        raise ValueError("No media volume reading")
    return tuple(map(int, match.groups()))


def show(lines, baseline=None):
    for t, duration in events(lines):
        print(f"{t:.6f}  Liberty HID 0C:EA  VOLUME_DOWN  {duration:.3f} ms  (observed only)", flush=True)
        if baseline is not None:
            time.sleep(0.5)
            current = volume()
            if baseline[1:] == current[1:]:
                print(f"Android media {baseline[0]} -> {current[0]} / {current[2]}. No adjustment sent.")
            else:
                print("Range changed. No adjustment sent.")
            return


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay", type=Path, help="Local getevent -lt single-node text")
    parser.add_argument("--measure-volume", action="store_true", help="Compare media volume around one native press")
    parser.add_argument("--seconds", type=int, default=60, choices=range(1, 301), metavar="1..300")
    args = parser.parse_args()
    if args.replay:
        if args.measure_volume:
            parser.error("Cannot measure volume on a replay")
        with args.replay.open(encoding="utf-8-sig") as stream:
            show(stream)
    else:
        listing = subprocess.check_output(ADB + ["shell", "getevent", "-pl"], text=True, errors="replace")
        node = node_for(listing)
        baseline = volume() if args.measure_volume else None
        print(f"Watching {node} for {args.seconds}s. No media commands.", flush=True)
        with subprocess.Popen(ADB + ["exec-out", "timeout", str(args.seconds), "getevent", "-lt", node],
                              stdout=subprocess.PIPE, text=True, errors="replace") as proc:
            try:
                show(proc.stdout, baseline)
            except KeyboardInterrupt:
                pass
            finally:
                proc.terminate()
