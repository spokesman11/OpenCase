"""Synthetic Android input events only."""
import unittest
from tools.liberty_keys import events, node_for
from tools.observe_android import KEY


class InputTests(unittest.TestCase):
    def test_device(self):
        listing = 'add device 1: /dev/input/event23\n  name:     "soundcore Liberty 4 Pro"\n'
        self.assertEqual(node_for(listing), "/dev/input/event23")
        for bad in ("", listing * 2, listing.replace("Pro", "NC")):
            with self.assertRaises(ValueError):
                node_for(bad)

    def test_usage_required(self):
        pair = ["[ 1.0] EV_MSC MSC_SCAN 000c00ea", "[ 1.0] EV_KEY KEY_VOLUMEDOWN DOWN",
                "[ 1.1] EV_MSC MSC_SCAN 000c00ea", "[ 1.1] EV_KEY KEY_VOLUMEDOWN UP"]
        self.assertEqual(len(list(events(pair))), 1)
        self.assertFalse(list(events(pair[1:])))
        self.assertFalse(list(events([s.replace("00ea", "00e9") for s in pair])))
        self.assertFalse(list(events(pair[:2] + ["[ 1.01] EV_SYN SYN_DROPPED 0"] + pair[2:])))

    def test_media_filter(self):
        self.assertIsNone(KEY.search(b"[ 1.0] /dev/input/event0: EV_KEY KEY_A DOWN"))
        self.assertIsNotNone(KEY.search(b"[ 1.0] /dev/input/event0: EV_KEY KEY_VOLUMEDOWN DOWN"))
