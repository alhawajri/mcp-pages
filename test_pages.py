import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent


class Pages(unittest.TestCase):
    def check(self, data, status, message):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder, 'secret.json')
            path.write_bytes(data if isinstance(data, bytes) else json.dumps(data).encode())
            run = subprocess.run([sys.executable, HERE/'pages.py', path], capture_output=True)
            self.assertEqual(run.returncode, status)
            self.assertIn(message.encode(), run.stdout + run.stderr)
            self.assertNotIn(b'secret', run.stdout + run.stderr)

    def test_examples(self):
        self.check((HERE/'complete.json').read_bytes(), 0, '"tools": 3')
        self.check((HERE/'short.json').read_bytes(), 1, 'missing continuation')

    def test_opaque(self):
        self.check([dict(tools=[], nextCursor=''), dict(cursor='', tools=['secret'])], 0, '"pages": 2')

    def test_stop(self):
        first = dict(tools=['secret'], nextCursor='x')
        for second, reason in [
            (dict(tools=[], cursor='X'), 'unexpected'),
            (dict(tools=['secret'], cursor='x'), 'repeated tool'),
            (dict(tools=[], cursor='x', nextCursor='x'), 'repeated continuation')
        ]:
            self.check([first, second], 1, 'page 2: '+reason)
        self.check([dict(tools=[])]*2, 1, 'extra page')
        self.check([dict(tools=[], cursor='secret')], 1, 'unexpected')

    def test_invalid(self):
        for data in [[], {}, [dict(tools=[{}])], [dict(tools=[], nextCursor=None)],
                     [dict(tools=[], token='secret')], b'[{"tools":[],"tools":[]}]',
                     b'secret', b'\xff', b' '*1048577]:
            self.check(data, 2, 'Expected')


if __name__ == '__main__':
    unittest.main()
