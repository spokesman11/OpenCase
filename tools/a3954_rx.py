"""Offline A3954 candidate responses. No transport, raw payload output or media actions."""
import argparse
import hashlib
import json
import re
from collections import Counter
from pathlib import Path


def decode(frame):
    if frame[:5] != bytes.fromhex("09ff000001"):
        raise ValueError("unexpected response header")
    command = frame[5:7]
    expected = {b"\x01\x01": 175, b"\x06\x01": 15}.get(command)
    if len(frame) != expected or int.from_bytes(frame[7:9], "little") != expected:
        raise ValueError("unknown command or incorrect length")
    if sum(frame[:-1]) % 256 != frame[-1]:
        raise ValueError("incorrect checksum")
    start = 9 + (125 if expected == 175 else 0)
    mode, slider = frame[start:start+2]
    return (command.hex(), frame[start:start+5], {0: "anc", 1: "ambient", 2: "normal"}.get(mode, "unknown"),
            slider if 1 <= slider <= 11 else None)


def summarize(data):
    counts = Counter()
    pairs = rejected = 0
    pending = None
    for line in data.splitlines():
        # One complete response per line, or the published probe's raw RX tuple.
        match = re.fullmatch(rb"(?:\('[0-9:.]+', '([0-9a-fA-F]+)'\)|([0-9a-fA-F]+))", line.strip())
        if not match:
            continue
        try:
            cmd, block, mode, slider = decode(bytes.fromhex((match[1] or match[2]).decode()))
        except ValueError:
            rejected += 1
            pending = None
            continue
        counts[f"{cmd}/{mode}/{slider}"] += 1
        if cmd == "0601" and pending == block:
            pairs += 1
        pending = block if cmd == "0101" else None
    return dict(sha256=hashlib.sha256(data).hexdigest(), valid=sum(counts.values()),
                rejected=rejected, equal_adjacent_pairs=pairs, counts=dict(counts))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    print(json.dumps(summarize(parser.parse_args().file.read_bytes()), indent=2))
