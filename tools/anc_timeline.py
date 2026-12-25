"""Read-only timeline for complete Soundcore frames from a selected RFCOMM stream."""
import argparse
import subprocess
from pathlib import Path
if __package__:
    from .a3954_rx import decode
    from .hci_summary import read_log, complete_records
else:
    from a3954_rx import decode
    from hci_summary import read_log, complete_records


def frames(payload, incoming):
    prefix = bytes.fromhex("09ff000001" if incoming else "08ee000000")
    while payload:
        if len(payload) < 10 or not payload.startswith(prefix):
            yield "unsupported"
            return
        size = int.from_bytes(payload[7:9], "little")
        if not 10 <= size <= len(payload) or sum(payload[:size-1]) % 256 != payload[size-1]:
            yield "invalid"
            return
        packet, payload = payload[:size], payload[size:]
        command = packet[5:7].hex()
        label = f"{command} len={size}"
        if incoming and command in ("0101", "0601"):
            try:
                _, _, mode, slider = decode(packet)
                label += f" {mode} slider={slider}"
            except ValueError:
                label += " unsupported layout"
        yield label


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("zip", type=Path)
    parser.add_argument("member")
    parser.add_argument("--handle", required=True, type=int)
    parser.add_argument("--dlci", required=True, type=int)
    parser.add_argument("--first", required=True, type=int)
    args = parser.parse_args()
    exe = Path(__file__).resolve().parents[1] / "private/ws/App/Wireshark/tshark.exe"
    filt = (f"frame.number >= {args.first} && bthci_acl.chandle == {args.handle} "
            f"&& btrfcomm.dlci == {args.dlci}")
    fields = ["frame.number", "frame.time_epoch", "hci_h4.direction", "btspp.data", "data.data"]
    cmd = [str(exe), "-n", "-r", "-", "-Y", filt, "-T", "fields",
           *[arg for f in fields for arg in ("-e", f)]]
    result = subprocess.run(cmd, input=complete_records(read_log(args.zip, args.member)),
                            stdout=subprocess.PIPE, check=True)
    for row in result.stdout.decode().splitlines():
        number, stamp, direction, spp, raw = row.split("\t")
        if not (spp or raw):
            continue
        incoming = int(direction, 0) == 1
        for line in frames(bytes.fromhex((spp or raw).replace(":", "")), incoming):
            print(number, stamp, "RX" if incoming else "TX", line)


if __name__ == "__main__":
    main()
