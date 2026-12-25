"""Synthetic ACL lifetimes. No real device identifiers."""
from contextlib import redirect_stdout
from io import StringIO
import unittest
from tools.acl_media import inspect


def row(n, event="", eh="", addr="", name="", acl="", src="", dst="", direction="0x01"):
    return [str(n), event, "0x00", eh, addr, name, acl, direction, src, dst,
            "bthid" if acl else "", "", "", "", "", "", "", "", "0x01"]


class Lifetime(unittest.TestCase):
    def test_disconnect_and_redaction(self):
        rows = [row(1, "0x03", "11", "PRIVATE"), row(2, "0x07", addr="PRIVATE", name="soundcore Liberty 4 Pro"),
                row(3, acl="11", src="PRIVATE"), row(4, acl="11"), row(5, acl="12", src="OTHER"),
                row(6, "0x05", "11"), row(7, acl="11", src="OTHER")]
        with redirect_stdout(StringIO()) as out:
            inspect(rows)
        report = out.getvalue()
        self.assertIn("Liberty 4 Pro True", report)
        self.assertIn("'match': 1, 'handle-only': 1", report)
        self.assertNotIn("PRIVATE", report)
        self.assertNotIn("OTHER", report)

    def test_address_conflict(self):
        with redirect_stdout(StringIO()), self.assertRaises(ValueError):
            inspect([row(1, "0x03", "11", "PEER"), row(2, acl="11", src="OTHER")])
