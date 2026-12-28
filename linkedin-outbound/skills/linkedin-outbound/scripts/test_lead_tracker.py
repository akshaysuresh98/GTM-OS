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
            self.assertEqual(run("check", "--tracker", str(f), "--never", str(EX / "never-contact.csv")).returncode, 2)

    def test_no_never_contact_list_stops_the_check(self):
        r = run("check", "--tracker", str(EX / "lead-tracker.csv"), "--today", "2026-12-21")
        self.assertEqual(r.returncode, 2)
        self.assertNotIn("due", r.stdout)

    def test_the_same_profile_written_another_way_is_still_barred(self):
        head = "name,company,profile,signal,signal_link,signal_date,score,status,last_message_date,follow_ups,angles_used\n"
        row = "Kai Moss,Oldmoor,https://www.linkedin.com/in/Kai-Moss/?locale=en,commented,https://example.com/p,2026-12-01,80,sent,2026-12-10,0,\n"
        with tempfile.TemporaryDirectory() as tmp:
            f, n = Path(tmp) / "leads.csv", Path(tmp) / "never.csv"
            f.write_text(head + row)
            for listed in ("linkedin.com/in/kai-moss", "profile,reason\nhttps://linkedin.com/in/kai-moss/,asked to stop", "Oldmoor Ltd"):
                n.write_text(listed + "\n")
                r = run("check", "--tracker", str(f), "--never", str(n), "--today", "2026-12-21")
                self.assertEqual(r.returncode, 1, listed)
                self.assertIn("on the never-contact list", r.stdout)
                self.assertNotIn("follow-up 1 due", r.stdout)

    def test_a_list_that_cannot_match_these_leads_is_a_problem(self):
        with tempfile.TemporaryDirectory() as tmp:
            n = Path(tmp) / "never.csv"
            n.write_text("email\nkai@oldmoor.example\n")
            r = run("check", "--tracker", str(EX / "lead-tracker.csv"), "--never", str(n), "--today", "2026-12-21")
        self.assertIn("can't be compared with the never-contact list", r.stdout)

    def test_own_waits(self):
        """--waits 3,4,7 is a day 3, 7 and 14 cadence: three follow-ups, each with its own gap."""
        head = "name,company,profile,signal,signal_link,signal_date,score,status,last_message_date,follow_ups,angles_used\n"
        rows = [f"Lead {n},Co {n},li/{n},commented,https://example.com/p,2026-12-01,80,sent,{d},{n},\n"
                for n, d in ((0, "2026-12-18"), (1, "2026-12-18"), (2, "2026-12-14"), (3, "2026-12-14"))]
        with tempfile.TemporaryDirectory() as tmp:
            f = Path(tmp) / "leads.csv"
            f.write_text(head + "".join(rows))
            r = run("check", "--tracker", str(f), "--never", str(EX / "never-contact.csv"), "--today", "2026-12-21", "--waits", "3,4,7")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertRegex(r.stdout, r"Lead 0 .*follow-up 1 due")
        self.assertNotRegex(r.stdout, r"Lead 1 .*due")          # 3 days quiet, the second wait is 4
        self.assertRegex(r.stdout, r"Lead 2 .*follow-up 3 due")
        self.assertRegex(r.stdout, r"Lead 3 .*park")


if __name__ == "__main__":
    unittest.main()
