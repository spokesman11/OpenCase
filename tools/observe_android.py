"""Short, local ADB observation on the owner's single USB phone. No device writes."""
import argparse
import datetime
from pathlib import Path
import re
import subprocess
import threading
import time

ROOT = Path(__file__).resolve().parents[1] / "private"
ADB = [str(ROOT / "platform-tools/adb.exe"), "-d"]
KEY = re.compile(rb"\[\s*([0-9.]+)\]\s+(/dev/input/event\d+):\s+EV_KEY\s+(KEY_(?:VOLUMEDOWN|VOLUMEUP|CAMERA|PLAYPAUSE|MEDIA|ENTER|NEXTSONG|PREVIOUSSONG))\s+(DOWN|UP|REPEAT)\s*$")


def keys(seconds, out):
    with subprocess.Popen(ADB + ["exec-out", "timeout", str(seconds), "getevent", "-lt"],
                          stdout=subprocess.PIPE) as proc:
        for line in proc.stdout:
            m = KEY.search(line)
            if m:
                print(f"{time.time():.6f}", *(x.decode() for x in m.groups()), file=out, flush=True)
            elif b"Permission denied" in line:
                print("getevent denied", file=out, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seconds", type=int, choices=range(5, 301), metavar="5..300")
    parser.add_argument("--hci", action="store_true", help="Android btsnoop_net when enabled by owner")
    args = parser.parse_args()
    base = ROOT / datetime.datetime.now().strftime("session-%Y%m%d-%H%M%S")
    base.mkdir()
    print(base.name, flush=True)
    with (base / "keys.txt").open("x") as out:
        print("start", time.time(), file=out, flush=True)
        worker = threading.Thread(target=keys, args=(args.seconds, out))
        worker.start()
        if args.hci:
            with (base / "hci.btsnoop").open("xb") as log:
                subprocess.run(ADB + ["exec-out", "timeout", str(args.seconds), "nc",
                                      "127.0.0.1", "8872"], stdout=log)
        worker.join()
        print("end", time.time(), file=out)


if __name__ == "__main__":
    main()
