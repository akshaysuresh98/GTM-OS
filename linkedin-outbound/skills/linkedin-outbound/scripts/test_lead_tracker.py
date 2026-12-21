"""Tests for lead_tracker.py. Run: python -m unittest discover -s linkedin-outbound/skills/linkedin-outbound/scripts -p "test_*.py" """
import subprocess, sys, tempfile, unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
EX = HERE.parent.parent.parent / "examples"


def run(*args):
    return subprocess.run([sys.executable, "-I", str(HERE / "lead_tracker.py"), *args], capture_output=True, text=True)


class LeadTable(unittest.TestCase):
    def setUp(self):
        self.r = run("check", "--tracker", str(EX / "lead-tracker.csv"), "--never", str(EX / "never-contact.csv"), "--today", "2026-12-21")

    def test_due_list(self):
        out = self.r.stdout
        self.assertRegex(out, r"Priya Nair .*follow-up 1 due")
        self.assertRegex(out, r"Tom Hale .*follow-up 2 due")
        self.assertRegex(out, r"Ana Silva .*park")
        self.assertNotRegex(out, r"Joe Park .*due")      # replied: follow-ups stop
        self.assertNotRegex(out, r"Kai Moss .*due")      # never-contact

    def test_problems(self):
        self.assertEqual(self.r.returncode, 1)
        for s in ("score 64 is under 70", "angle 'process question' used twice", "booked but fit",
                  "on the never-contact list", "same profile as row 2", "no signal link or date"):
            self.assertIn(s, self.r.stdout)

    def test_bad_input(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "x.csv"
            f.write_text("name,profile\nx,y\n")
            self.assertEqual(run("check", "--tracker", str(f)).returncode, 2)


if __name__ == "__main__":
    unittest.main()
