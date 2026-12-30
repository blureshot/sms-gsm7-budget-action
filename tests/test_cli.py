import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Tests(unittest.TestCase):
    def run_file(self, data, expected, ext="csv", options=()):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / ("sample input." + ext)
            path.write_text(data, encoding="utf8")
            out = Path(tmp) / "outputs"
            result = subprocess.run(
                [sys.executable, str(ROOT / "check.py"), *options, str(path)],
                capture_output=True,
                text=True,
                env={**os.environ, "GITHUB_OUTPUT": str(out)},
            )
            self.assertEqual(
                result.returncode, int(bool(expected)), result.stdout + result.stderr
            )
            if data == (ROOT / "tests/sample.csv").read_text():
                self.assertIn("GSM-7 units=17 segments=1", result.stdout)
            self.assertEqual(out.read_text().strip(), f"errors={expected}")

    def test_valid(self):
        self.run_file((ROOT / "tests/sample.csv").read_text(), 0)

    def test_empty(self):
        self.run_file("", 1)

    def test_unicode(self):
        self.run_file("text\nHi’", 1)

    def test_boundary(self):
        self.run_file(
            "text\naaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
            0,
        )

    def test_extra(self):
        self.run_file(
            "text\naaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
            1,
        )

    def test_escape(self):
        self.run_file(
            "text\n^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^",
            1,
        )

    def test_emoji(self):
        self.run_file(
            "text,max_segments,encoding\n😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀,1,auto",
            1,
        )

    def test_pair(self):
        self.run_file(
            "text,max_segments,encoding\n😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀,1,auto",
            0,
        )

    def test_multipart(self):
        self.run_file(
            "text,max_segments,encoding\n€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€€,2,gsm7",
            1,
        )
