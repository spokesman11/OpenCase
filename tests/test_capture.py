"""Synthetic btsnoop/RFCOMM fixtures only."""
import struct
import unittest
from contextlib import redirect_stderr
from io import StringIO
from unittest.mock import patch

from tools.anc_timeline import frames
from tools.hci_summary import HEADER, complete_records
from tools.liberty_keys import show


class CaptureTests(unittest.TestCase):
    def test_truncated_last_record(self):
        record = struct.pack(">IIIIQ", 4, 4, 1, 0, 0) + b"test"
        with redirect_stderr(StringIO()):
            self.assertEqual(complete_records(HEADER + record + record[:-2]), HEADER + record)
        with self.assertRaises(ValueError):
            complete_records(HEADER + bytes(24))

    def test_combined_and_corrupt(self):
        f = bytes.fromhex("09ff00000106010f000009000000")
        packet = f + bytes([sum(f) % 256])
        self.assertEqual(list(frames(packet * 2, True)), ["0601 len=15 anc slider=9"] * 2)
        self.assertEqual(list(frames(packet[:-1], True)), ["invalid"])
        self.assertEqual(list(frames(packet, False)), ["unsupported"])

    def test_one_observation_only(self):
        pair = ["[ 1.0] EV_MSC MSC_SCAN 000c00ea", "[ 1.0] EV_KEY KEY_VOLUMEDOWN DOWN",
                "[ 1.1] EV_MSC MSC_SCAN 000c00ea", "[ 1.1] EV_KEY KEY_VOLUMEDOWN UP"]
        with patch("tools.liberty_keys.volume", return_value=(30, 0, 150)) as volume, \
             patch("tools.liberty_keys.time.sleep"), patch("builtins.print") as output, \
             patch("tools.liberty_keys.subprocess.Popen") as adb:
            show(pair * 2, (40, 0, 150))
            volume.assert_called_once()
            adb.assert_not_called()
            self.assertIn("40 -> 30", output.call_args.args[0])
