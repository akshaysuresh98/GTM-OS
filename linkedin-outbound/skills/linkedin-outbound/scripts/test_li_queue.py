"""Tests for li_queue.py. Run: python -m unittest discover -s linkedin-outbound/skills/linkedin-outbound/scripts -p "test_*.py" """
import csv
import io
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().with_name("li_queue.py")
HEAD = "person_id,name,title,company,company_domain,profile_url,tier,signal,signal_source,signal_date,connection,excluded,last_contacted,owner\n"
NONE = "none,Sam,2026-12-28\n"


class Queue(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)

    def file(self, name, text):
        (self.dir / name).write_text(text, encoding="utf-8")
        return str(self.dir / name)

    def person(self, pid, excluded="n", last="", handle=None):
        return f"{pid},Ann {pid},CFO,Co {pid},{pid}.example,https://linkedin.com/in/{handle or pid},1,Hiring,Careers page,2026-12-10,none,{excluded},{last},rep\n"

    def run_it(self, *args):
        return subprocess.run([sys.executable, "-I", str(SCRIPT), *args], capture_output=True, text=True)

    def queue(self, people, never=NONE):
        out = self.dir / "q.csv"
        args = ["queue", self.file("p.csv", people), "--today", "2026-12-12", "--out", str(out)]
        r = self.run_it(*args, *([] if never is None else ["--never", self.file("n.csv", never)]))
        return r, ([x["person_id"] for x in csv.DictReader(io.StringIO(out.read_text()))] if out.exists() else None)

    def test_no_never_contact_list_writes_nothing(self):
        r, rows = self.queue(HEAD + self.person("a"), never=None)
        self.assertEqual((r.returncode, rows), (2, None))
        r, rows = self.queue(HEAD + self.person("a"), never="")
        self.assertEqual((r.returncode, rows), (2, None))

    def test_a_file_without_the_excluded_column_writes_nothing(self):
        r, rows = self.queue("person_id,name,company,profile_url,tier\na,Ann,Co,linkedin.com/in/a,1\n")
        self.assertEqual((r.returncode, rows), (2, None))
        self.assertIn("excluded", r.stderr)

    def test_only_a_clear_n_counts_as_checked(self):
        r, rows = self.queue(HEAD + self.person("a") + self.person("b", "y") + self.person("c", "opted out") + self.person("d", ""))
        self.assertEqual(rows, ["a"], r.stderr)

    def test_a_date_that_cannot_be_read_is_not_never_contacted(self):
        r, rows = self.queue(HEAD + self.person("a", last="12/01/2026") + self.person("b", last="2026-12-01") + self.person("c", last="2026-01-01"))
        self.assertEqual(rows, ["c"], r.stderr)

    def test_the_never_contact_list_wins_over_the_export(self):
        _, rows = self.queue(HEAD + self.person("a") + self.person("b"), never="https://www.linkedin.com/in/A/\n")
        self.assertEqual(rows, ["b"])

    def test_the_hand_off_checks_again(self):
        q = self.file("queue.csv", "rank,person_id,name,title,company,score,action,why_now,source,profile_url,owner\n"
                      "1,a,Ann A,CFO,Co A,80,invite with a note,Hiring,Careers page,https://linkedin.com/in/a,rep\n"
                      "2,b,Ann B,CFO,Co B,80,invite with a note,Hiring,Careers page,https://linkedin.com/in/b,rep\n")
        d = self.file("d.csv", "person_id,kind,text,source_used\na,note,Hello there,x\nb,note,Hi you,x\n")
        self.assertEqual(self.run_it("handoff", q, d).returncode, 2)
        r = self.run_it("handoff", q, d, "--never", self.file("n.csv", "linkedin.com/in/a\n"))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("Hello there", r.stdout)
        self.assertIn("Hi you", r.stdout)
        self.assertIn("1 held back", r.stdout)


if __name__ == "__main__":
    unittest.main()
