"""Read-only, redacted binding of one Classic HCI connection to its media traffic."""
import argparse
from pathlib import Path
import subprocess

FIELDS = ("frame.number bthci_evt.code bthci_evt.status bthci_evt.connection_handle "
          "bthci_evt.bd_addr bthci_evt.remote_name bthci_acl.chandle hci_h4.direction "
          "bthci_acl.src.bd_addr bthci_acl.dst.bd_addr frame.protocols btl2cap.psm "
          "btavctp.cr btavrcp.passthrough.operation btavrcp.passthrough.state "
          "btavrcp.pdu_id btavrcp.volume btsdp.service.hid.descriptor_list.descriptor "
          "bthci_evt.link_type").split()


def inspect(rows):
    peer = handle = None
    counts = {}
    for row in rows:
        (n, event, status, eh, addr, name, acl, direction, src, dst, protocols, psm,
         cr, op, state, pdu, volume, descriptor, link) = row
        if handle is None:
            if (event, status, link) != ("0x03", "0x00", "0x01") or not addr or not eh:
                raise ValueError("Start on successful Classic ACL Connection Complete")
            handle, peer = eh, addr
            print(n, "Classic ACL connection", handle)
        elif eh == handle and event in ("0x03", "0x05", "0x3e") and status == "0x00":
            print(n, "end of handle lifetime")
            break
        if event == "0x07" and addr == peer and status == "0x00":
            print(n, "same address: Liberty 4 Pro", name.casefold() == "soundcore liberty 4 pro")
        if acl != handle:
            continue
        incoming = direction == "0x01"
        endpoint = src if incoming else dst
        relation = "handle-only" if not endpoint else ("match" if endpoint == peer else "mismatch")
        counts[relation] = counts.get(relation, 0) + 1
        if relation == "mismatch":
            raise ValueError("Inconsistent remote address")
        label = "RX" if incoming else "TX"
        if descriptor:
            print(n, "SDP HID", relation, descriptor)
        if "bthid" in protocols.split(":"):
            print(n, label, relation, "HID", psm)
        if op or volume:
            print(n, label, relation, "AVRCP", cr, op, state, pdu, volume)
    if not handle:
        raise ValueError("No matching frames")
    print(counts)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("capture", type=Path)
    parser.add_argument("first", type=int)
    args = parser.parse_args()
    exe = Path(__file__).resolve().parents[1] / "private/ws/App/Wireshark/tshark.exe"
    cmd = [str(exe), "-n", "-r", str(args.capture), "-Y",
           f"frame.number >= {args.first} && (bthci_evt || bthci_acl)",
           "-T", "fields", "-E", "occurrence=f", *[x for f in FIELDS for x in ("-e", f)]]
    result = subprocess.check_output(cmd).decode(errors="replace")
    inspect(line.split("\t") for line in result.splitlines())
