"""Tests for lead_sources.py. Run: python -m unittest discover -s signal-engine/skills/signal-engine/scripts -p "test_*.py" """
import subprocess, sys, tempfile, unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
HEAD = "source,link,kind,shows,last_updated,looked_at,fit,access,may_use\n"
GOOD = "Register A,https://a.example,register,holds the permit,2026-10-01,20,14,open,yes\n"


def rate(rows, *args, head=HEAD):
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp) / "sources.csv"
        p.write_text(head + rows, encoding="utf-8")
        return subprocess.run([sys.executable, "-I", str(HERE / "lead_sources.py"), "rate", str(p), "--today", "2026-12-28", *args],
                              capture_output=True, text=True)


class LeadSources(unittest.TestCase):
    def test_good_source_is_used(self):
        r = rate(GOOD)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("USE    Register A", r.stdout)
        self.assertIn("70%", r.stdout)

    def test_a_blank_is_never_guessed(self):
        r = rate("Awards B,https://b.example,awards,won it,,,,open,\n")
        self.assertEqual(r.returncode, 1)
        self.assertIn("CHECK  Awards B", r.stdout)
        for missing in ("last_updated", "looked_at", "may_use"):
            self.assertIn(missing, r.stdout)

    def test_stale_low_fit_and_not_allowed_are_dropped(self):
        r = rate("Old,https://o.example,register,x,2025-11-01,20,15,open,yes\n"
                 "Low,https://l.example,members,x,2026-11-01,20,9,open,yes\n"
                 "Shut,https://s.example,members,x,2026-11-01,20,15,signup,no\n")
        self.assertEqual(r.returncode, 1)
        self.assertRegex(r.stdout, r"DROP   Old: .*422 days")
        self.assertRegex(r.stdout, r"DROP   Low: .*45%")
        self.assertRegex(r.stdout, r"DROP   Shut: .*terms")

    def test_too_small_a_sample_is_not_a_rate(self):
        r = rate("Tiny,https://t.example,register,x,2026-11-01,5,5,open,yes\n")
        self.assertIn("CHECK  Tiny", r.stdout)
        self.assertIn("20", r.stdout)

    def test_same_kind_twice_is_said(self):
        r = rate(GOOD + GOOD.replace("Register A", "Register C"))
        self.assertIn("same kind", r.stdout)

    def test_bad_input_stops(self):
        for rows, head in ((GOOD.replace(",14,", ",24,"), HEAD), (GOOD.replace("2026-10-01", "October"), HEAD),
                           (GOOD.replace("2026-10-01", "2027-02-01"), HEAD), (GOOD, "name,link\n"), ("", HEAD),
                           (GOOD.replace(",yes", ",maybe"), HEAD)):
            self.assertEqual(rate(rows, head=head).returncode, 2)


if __name__ == "__main__":
    unittest.main()
