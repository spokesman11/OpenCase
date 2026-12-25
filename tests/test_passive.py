"""All inputs here are synthetic."""
from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile

from tools.a3954_rx import decode, summarize
from tools.hci_summary import HEADER, read_log


def synthetic(state):
    block = bytes([0, 8, 0, 0, 255])
    body = b"SECRET" + bytes(119) + block + bytes(35) if state else block
    frame = bytes.fromhex("09ff000001") + bytes([1 if state else 6, 1, len(body)+10, 0]) + body
    return frame + bytes([sum(frame) % 256])


class PassiveTest(unittest.TestCase):
    def test_offsets_and_privacy(self):
        a, b = synthetic(True), synthetic(False)
        report = summarize(f"('12:00:00.001', '{a.hex()}')\n{b.hex()}".encode())
        self.assertEqual(report["equal_adjacent_pairs"], 1)
        self.assertEqual(report["counts"], {"0101/anc/8": 1, "0601/anc/8": 1})
        self.assertNotIn(b"SECRET".hex(), str(report))

    def test_reject_bad_frames(self):
        f = synthetic(False)
        for data in (b"", f[:-1], f + f, f[:-1] + bytes([f[-1] ^ 1]),
                     f[:7] + b"\x00" + f[8:], f[:5] + b"\x07" + f[6:]):
            with self.assertRaises(ValueError):
                decode(data)

    def test_zip_selection(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "synthetic.zip"
            for logs in ([], [b"invalid"], [HEADER, HEADER], [HEADER]):
                with ZipFile(p, "w") as archive:
                    archive.writestr("other.log", "PRIVATE")
                    for i, log in enumerate(logs):
                        archive.writestr(f"FS/{i}/btsnoop_hci.log", log)
                if logs == [HEADER]:
                    self.assertEqual(read_log(p), HEADER)
                else:
                    with self.assertRaises(ValueError):
                        read_log(p)

    def test_synthetic_preview(self):
        from tools.media_preview import preview
        lines = [f"[ 12.000] /dev/input/event{i}: EV_KEY KEY_CAMERA {action}"
                 for i, action in [(1, "DOWN"), (1, "REPEAT"), (2, "UP"), (1, "UP"), (1, "UP")]]
        self.assertEqual(list(preview(lines, "KEY_CAMERA")), ["DRY RUN: play/pause"])
        self.assertEqual(list(preview(lines, "KEY_VOLUMEUP")), [])
