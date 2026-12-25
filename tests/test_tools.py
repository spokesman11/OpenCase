import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from tools.inspect_blob import inspect, entropy
from tools.usb_diff import diff, index

class ToolsTest(unittest.TestCase):
    def test_entropy(self):
        self.assertEqual(entropy(b''), 0.0)
        self.assertEqual(entropy(b'A'*32), 0.0)
        self.assertEqual(entropy(bytes(range(256))), 8.0)
    def test_firmware_synthetic(self):
        data = bytes(range(256))*2+b'A'
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/'synthetic.bin'; p.write_bytes(data)
            r = inspect(p, 256)
            self.assertEqual(r['sha256'], hashlib.sha256(data).hexdigest())
            self.assertEqual(r['size_bytes'], len(data))
            self.assertEqual([x['length'] for x in r['blocks']], [256,256,1])
            self.assertEqual(p.read_bytes(), data)
    def test_usb_synthetic_and_redaction(self):
        with tempfile.TemporaryDirectory() as d:
            a = Path(d)/'a.json'; b = Path(d)/'b.json'
            a.write_text('[]', encoding='utf-8-sig')
            b.write_text(json.dumps([{'InstanceId':r'USB\VID_1234&PID_ABCD\SECRET'}]), encoding='utf-8-sig')
            r=diff(index(a),index(b))
            self.assertEqual(r['added'], {'USB VID:1234 PID:ABCD':1})
            self.assertNotIn('SECRET', str(r))
