"""Read only Android H4 btsnoop in a local bugreport. Output selected metadata only."""
import argparse
import hashlib
from pathlib import Path
import shutil
import struct
import sys
import subprocess
from zipfile import ZipFile

HEADER = b"btsnoop\0" + bytes.fromhex("00000001 000003ea")
LIMIT = 128 * 1024 * 1024
FIELDS = ("frame.number", "frame.time_relative", "bthci_acl.chandle", "hci_h4.direction",
          "frame.protocols", "btatt.opcode", "btavrcp.passthrough.operation")


def complete_records(data):
    """Some Android builds snapshot a live log in the middle of its last record."""
    if not data.startswith(HEADER):
        raise ValueError("expected btsnoop v1 H4")
    offset = len(HEADER)
    while offset + 24 <= len(data):
        original, size = struct.unpack_from(">II", data, offset)
        if not 0 < size <= original <= 1048576:
            raise ValueError("invalid HCI record length")
        end = offset + 24 + size
        if end > len(data):
            break
        offset = end
    if offset < len(data):
        print(f"Ignored incomplete tail: {len(data)-offset} bytes", file=sys.stderr)
    return data[:offset]


def read_log(path, member=None):
    with ZipFile(path) as archive:
        name = member or "btsnoop_hci.log"
        logs = [f for f in archive.infolist() if f.filename.split("/")[-1] == name]
        if len(logs) != 1:
            raise ValueError(f"expected one {name}, found {len(logs)}")
        if logs[0].file_size > LIMIT:
            raise ValueError("log exceeds 128 MiB")
        data = archive.read(logs[0])
        if not data.startswith(HEADER):
            raise ValueError("expected btsnoop v1 H4")
        return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("zip", type=Path)
    parser.add_argument("--member", help="Exact log basename, including .cfa on iQOO")
    parser.add_argument("--first", type=int, default=1, help="First frame to include")
    args = parser.parse_args()
    local = Path(__file__).resolve().parents[1] / "private/ws/App/Wireshark/tshark.exe"
    exe = str(local) if local.is_file() else shutil.which("tshark")
    if not exe:
        parser.error("TShark unavailable")
    try:
        data = read_log(args.zip, args.member)
    except ValueError as exc:
        parser.error(str(exc))
    with args.zip.open("rb") as stream:
        print("zip_sha256", hashlib.file_digest(stream, "sha256").hexdigest())
    print("log_sha256", hashlib.sha256(data).hexdigest())
    print("\t".join(FIELDS), flush=True)
    subprocess.run([exe, "-n", "-r", "-", "-Y", f"frame.number >= {args.first} && (btrfcomm || btatt || btavrcp || bthid)",
                    "-T", "fields", *[arg for f in FIELDS for arg in ("-e", f)]],
                   input=complete_records(data), check=True)


if __name__ == "__main__":
    main()
