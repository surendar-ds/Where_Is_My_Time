import csv
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

MAIN = Path(__file__).resolve().with_name("main.py")


class TerminalTests(unittest.TestCase):
    def invoke(self, *args):
        return subprocess.run([sys.executable, str(MAIN), *args], capture_output=True, text=True)

    def test_baseline(self):
        self.assertIn("4.67%", self.invoke().stdout)
        self.assertIn("0.00%", self.invoke("--participation", "0").stdout)

    def test_invalid(self):
        self.assertEqual(self.invoke("--cars", "2601").returncode, 2)

    def test_export(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "trips.csv"
            result = self.invoke("--cars", "2600", "--csv", str(path))
            self.assertIn("16.20%", result.stdout)
            with path.open() as data:
                self.assertEqual(sum(int(r["cars"]) for r in csv.DictReader(data)), 2600)
            self.assertNotEqual(self.invoke("--csv", str(path)).returncode, 0)
