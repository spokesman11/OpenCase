"""Compare local Windows PnP snapshots; report VID/PID only, not instance serials."""
import argparse
import json
import re
from collections import Counter
from pathlib import Path

def index(path):
    raw = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    if not isinstance(raw, list):
        raise ValueError("expected an array of PnP entries")
    return {d["InstanceId"]: d for d in raw if d.get("InstanceId")}

def label(instance):
    match = re.search(r"VID_([0-9A-F]{4})&PID_([0-9A-F]{4})", instance, re.I)
    bus = instance.split("\\", 1)[0].upper()
    return f"{bus} VID:{match[1].upper()} PID:{match[2].upper()}" if match else f"{bus} (VID/PID unavailable)"

def diff(before, after):
    return {"added": dict(Counter(label(x) for x in after.keys()-before.keys())),
            "removed": dict(Counter(label(x) for x in before.keys()-after.keys()))}

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("before", type=Path); p.add_argument("after", type=Path)
    a = p.parse_args()
    print(json.dumps(diff(index(a.before), index(a.after)), indent=2))
