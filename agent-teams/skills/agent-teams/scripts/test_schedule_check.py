"""Tests for schedule_check.py. Run: python -m unittest discover -s agent-teams/skills/agent-teams/scripts -p "test_*.py" """
import json, subprocess, sys, tempfile, unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
S = HERE / "schedule_check.py"
EX = HERE.parent.parent.parent / "examples"
TPL = HERE.parent / "templates" / "proactive-jobs.csv"


def run(*args):
    return subprocess.run([sys.executable, "-I", str(S), *args], capture_output=True, text=True)


class Lint(unittest.TestCase):
    def test_template_passes(self):
        r = run("lint", "--jobs", str(TPL))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_clean_example_passes(self):
        self.assertEqual(run("lint", "--jobs", str(EX / "jobs.csv")).returncode, 0)

    def test_problems_found(self):
        r = run("lint", "--jobs", str(EX / "jobs-with-problems.csv"))
        self.assertEqual(r.returncode, 1)
        out = r.stdout
        self.assertIn("Auto CRM update: owner must be a named person", out)
        self.assertIn("Auto CRM update: a writes job's output waits for review", out)
        self.assertIn("Auto CRM update: a writes job needs a named approver", out)
        self.assertIn("Paid enrichment: a paid job needs a budget_cap", out)
        self.assertIn("Brain refresh: runs more often than 'Competitor watch'", out)

    def test_loop_and_unknown_kind(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "j.csv"
            p.write_text("name,cadence,kind,owner,output,approver,after\n"
                         "A,daily,read,Ana Ruiz,report,,B\nB,daily,read,Ana Ruiz,report,,A\n"
                         "C,daily,magic,Ana Ruiz,report,,\n")
            r = run("lint", "--jobs", str(p))
            self.assertEqual(r.returncode, 1)
            self.assertIn("hand-offs loop", r.stdout)
            self.assertIn("kind 'magic'", r.stdout)

    def test_missing_columns_is_bad_input(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "j.csv"
            p.write_text("name,cadence\nA,daily\n")
            self.assertEqual(run("lint", "--jobs", str(p)).returncode, 2)


class LogAndReport(unittest.TestCase):
    def test_log_has_no_output_and_report_flags(self):
        with tempfile.TemporaryDirectory() as d:
            log = Path(d) / "runs.jsonl"
            for job, code, ts, extra in [
                ("Competitor watch", "1", "2026-03-02T08:00:00+00:00", []),
                ("Brain refresh", "0", "2026-03-02T09:00:00+00:00", []),
                ("Paid enrichment", "0", "2026-03-03T08:00:00+00:00", ["--cost", "31.5"]),
                ("Morning brief", "0", "2026-03-05T07:00:00+00:00", []),
                ("Reply desk check", "0", "2026-03-05T09:00:00+00:00", []),
            ]:
                self.assertEqual(run("log", "--log", str(log), "--job", job, "--exit", code, "--ts", ts, *extra).returncode, 0)
            rec = json.loads(log.read_text().splitlines()[0])
            self.assertEqual(set(rec), {"ts", "job", "exit", "blocked"})
            r = run("report", "--log", str(log), "--jobs", str(EX / "jobs.csv"), "--today", "2026-03-06")
            self.assertEqual(r.returncode, 1)
            self.assertIn("HAND-OFF Brain refresh ran on 2026-03-02", r.stdout)
            self.assertIn("OVER BUDGET Paid enrichment", r.stdout)
            self.assertNotIn("MISSED", r.stdout)

    def test_stop_after_two_failures(self):
        with tempfile.TemporaryDirectory() as d:
            log = Path(d) / "runs.jsonl"
            for code, ts in [("0", "2026-03-01T07:00:00+00:00"), ("1", "2026-03-02T07:00:00+00:00"), ("1", "2026-03-03T07:00:00+00:00")]:
                run("log", "--log", str(log), "--job", "Reply desk check", "--exit", code, "--ts", ts)
            r = run("report", "--log", str(log))
            self.assertEqual(r.returncode, 1)
            self.assertIn("STOP Reply desk check: failed twice in a row", r.stdout)
            run("log", "--log", str(log), "--job", "Reply desk check", "--exit", "0", "--ts", "2026-03-04T07:00:00+00:00")
            self.assertNotIn("STOP", run("report", "--log", str(log)).stdout)

    def test_missed_job(self):
        with tempfile.TemporaryDirectory() as d:
            log = Path(d) / "runs.jsonl"
            run("log", "--log", str(log), "--job", "Morning brief", "--exit", "0", "--ts", "2026-03-01T07:00:00+00:00")
            r = run("report", "--log", str(log), "--jobs", str(EX / "jobs.csv"), "--today", "2026-03-06")
            self.assertIn("MISSED Morning brief", r.stdout)
            self.assertIn("MISSED Reply desk check: weekdays job, last ran never", r.stdout)

    def test_no_log_is_bad_input(self):
        self.assertEqual(run("report", "--log", "/nonexistent/runs.jsonl").returncode, 2)


if __name__ == "__main__":
    unittest.main()
