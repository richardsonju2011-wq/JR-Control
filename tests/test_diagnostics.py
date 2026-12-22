import pathlib
import tempfile
import unittest
from unittest.mock import patch
from jr_diagnostics import input_inventory, run

class DiagnosticsTests(unittest.TestCase):
    def test_input_inventory(self):
        with tempfile.TemporaryDirectory() as directory:
            base=pathlib.Path(directory)
            (base/"event0/device").mkdir(parents=True)
            (base/"event0/device/name").write_text("Built-in keyboard\n")
            (base/"event1").mkdir()
            self.assertEqual(input_inventory(base),[{"event":"event0","name":"Built-in keyboard"}])
    def test_missing_command(self):
        with patch("jr_diagnostics.shutil.which",return_value=None):
            self.assertEqual(run("missing")["status"],"unavailable")
    def test_existing_command(self):
        self.assertEqual(run("printf","abc")["output"],"abc")
