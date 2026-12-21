"""Tests for account_engagement.py. Run: python -m unittest discover -s deal-desk/skills/deal-desk/scripts -p "test_*.py" """
import subprocess, sys, unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
D = HERE.parent.parent.parent / "examples" / "data"


def run(*args):
    return subprocess.run([sys.executable, "-I", str(HERE / "account_engagement.py"), *args], capture_output=True, text=True)


class Engagement(unittest.TestCase):
    def test_heat(self):
        r = run("heat", "--events", str(D / "abm-events.csv"), "--today", "2026-12-21")
        self.assertIn("1. Northwind", r.stdout)
        self.assertIn("Gone cold (back to signal watching): Quarrystone", r.stdout)

    def test_forwards(self):
        self.assertIn("FORWARDED Northwind: 2 new visitor", run("forwards", "--sent", str(D / "abm-sent.csv"), "--visits", str(D / "abm-visits.csv")).stdout)

    def test_signals(self):
        r = run("signals", "--acted", str(D / "abm-acted.csv"))
        self.assertEqual(r.returncode, 1)
        self.assertRegex(r.stdout, r"website redesign .*stop acting on it")


if __name__ == "__main__":
    unittest.main()
