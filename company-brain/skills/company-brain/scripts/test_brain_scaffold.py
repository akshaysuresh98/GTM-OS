"""Tests for brain_scaffold.py. Run: python -m unittest discover -s company-brain/skills/company-brain/scripts -p "test_*.py" """
import subprocess, sys, tempfile, unittest
from pathlib import Path

S = Path(__file__).resolve().parent / "brain_scaffold.py"
KINDS = ["abm", "sales", "gtm", "paid-ads", "sale-season", "brand", "product-visuals", "team-os"]


def run(*args):
    return subprocess.run([sys.executable, "-I", str(S), *args], capture_output=True, text=True)


class Scaffold(unittest.TestCase):
    def test_make_and_check_every_kind(self):
        with tempfile.TemporaryDirectory() as d:
            for k in KINDS:
                self.assertEqual(run("make", "--kind", k, "--out", f"{d}/{k}").returncode, 0, k)
                r = run("check", "--kind", k, "--dir", f"{d}/{k}")
                self.assertEqual(r.returncode, 1, k)
                self.assertNotIn("MISSING", r.stdout)
            self.assertEqual(run("make", "--kind", "abm", "--out", f"{d}/abm").returncode, 2)


if __name__ == "__main__":
    unittest.main()
