"""Tests for ad_decision.py and creator_price.py. Run: python -m unittest discover -s growth-plays/skills/growth-plays/scripts -p "test_*.py" """
import subprocess, sys, unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
D = HERE.parent.parent.parent / "examples" / "data"


def run(script, *args):
    return subprocess.run([sys.executable, "-I", str(HERE / script), *args], capture_output=True, text=True)


class Verdict(unittest.TestCase):
    def setUp(self):
        self.r = run("ad_decision.py", "verdict", "--results", str(D / "ads-results.csv"),
                     "--target-cpa", "40", "--spend-gate", "80")

    def test_each_verdict(self):
        out = self.r.stdout
        self.assertEqual(self.r.returncode, 0)
        for line in ("SCALE     A1", "KILL      A4", "KILL      A5", "ITERATE   A3", "TAG FIRST A7", "WAIT      A2", "WAIT      A6"):
            self.assertIn(line, out)
        self.assertIn("Proposed only", out)


class Stages(unittest.TestCase):
    def test_empty_thin_and_shared_page(self):
        r = run("ad_decision.py", "stages", "--ads", str(D / "ads-stages.csv"))
        self.assertEqual(r.returncode, 0)
        self.assertRegex(r.stdout, r"solution\s+0\s+0%\s+EMPTY")
        self.assertIn("/lp/pain", r.stdout)


class Guard(unittest.TestCase):
    def test_fails_hold_the_push(self):
        r = run("ad_decision.py", "guard", "--mer", "2.6", "--mer-floor", "3.0", "--cac", "61", "--cac-target", "55",
                "--stock", "180", "--stock-min", "250")
        self.assertEqual(r.returncode, 1)
        self.assertEqual(r.stdout.count("FAIL"), 3)

    def test_pass(self):
        r = run("ad_decision.py", "guard", "--mer", "3.4", "--mer-floor", "3.0", "--cac", "48", "--cac-target", "55")
        self.assertEqual(r.returncode, 0, r.stdout)


class CreatorPrice(unittest.TestCase):
    def test_fair_prices(self):
        r = run("creator_price.py", "--paid-cpm", "12", "--creators", str(D / "creators.csv"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("fair 180", r.stdout)
        self.assertIn("asked 600 is over fair", r.stdout)

    def test_single_under_fair(self):
        r = run("creator_price.py", "--paid-cpm", "10", "--views", "40000,40000,40000", "--offer", "100")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_bad_input(self):
        self.assertEqual(run("creator_price.py", "--paid-cpm", "10", "--views", "abc").returncode, 2)


if __name__ == "__main__":
    unittest.main()
