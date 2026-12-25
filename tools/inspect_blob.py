"""Offline inspection for an authorized local firmware file. No writes or transport."""
import argparse
import hashlib
import json
import math
from collections import Counter
from pathlib import Path

def entropy(data):
    n = len(data)
    if not n:
        return 0.0
    return -sum((v/n)*math.log2(v/n) for v in Counter(data).values())

def inspect(path, block_size=4096):
    if block_size < 1:
        raise ValueError("block size must be positive")
    digest = hashlib.sha256()
    size = 0
    blocks = []
    first = b""
    with Path(path).open("rb") as stream:
        while chunk := stream.read(block_size):
            if not first:
                first = chunk[:32]
            digest.update(chunk)
            blocks.append({"offset": size, "length": len(chunk),
                           "entropy": round(entropy(chunk), 4)})
            size += len(chunk)
    return {"size_bytes": size, "sha256": digest.hexdigest(), "prefix_hex": first.hex(),
            "block_size": block_size, "blocks": blocks,
            "note": "Entropy is descriptive; it does not prove encryption or compression."}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--block-size", type=int, default=4096)
    args = parser.parse_args()
    if args.block_size < 32 or args.block_size > 1048576:
        parser.error("block-size must be between 32 and 1048576")
    print(json.dumps(inspect(args.file, args.block_size), indent=2))

if __name__ == "__main__":
    main()
