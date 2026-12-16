"""Tests for jobcrm.py (fictional data). Run: python -m unittest test_jobcrm.py"""
import contextlib
import csv
import io
import os
import tempfile
import unittest

import jobcrm

TODAY = "2026-12-16"


def write(folder, name, rows):
    cols = jobcrm.TABLES[name]
    with open(os.path.join(folder, name + ".csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in rows:
            w.writerow({c: r.get(c, "") for c in cols})


def run(*argv):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = jobcrm.main(list(argv))
    return code, buf.getvalue()


def good_folder(folder):
    write(folder, "companies", [
        {"id": "c1", "name": "Example Analytics", "website": "https://example-analytics.test", "priority": "high"},
        {"id": "c2", "name": "Sample Data Co", "website": "sampledata.test", "priority": "medium"},
    ])
    write(folder, "contacts", [
        {"id": "p1", "company_id": "c1", "name": "Test Recruiter", "role": "Recruiter",
         "email": "recruiter@example-analytics.test", "do_not_contact": "false"},
        {"id": "p2", "company_id": "c2", "name": "Test Friend", "role": "Referral",
         "linkedin_url": "https://www.linkedin.com/in/test-friend/"},
    ])
    write(folder, "applications", [
        {"id": "a1", "company_id": "c1", "job_title": "GTM Engineer", "job_url": "https://jobs.test/1",
         "source": "Cold Apply", "stage": "Applied", "stage_entered_at": "2026-12-12",
         "applied_at": "2026-12-12"},
        {"id": "a2", "company_id": "c2", "job_title": "Founding GTM Engineer", "source": "Referral",
         "stage": "Referral Requested", "stage_entered_at": "2026-12-14"},
        {"id": "a3", "company_id": "c1", "job_title": "RevOps Engineer", "job_url": "https://jobs.test/3",
         "source": "Cold Apply", "stage": "Rejected", "applied_at": "2026-11-20",
         "rejection_reason": "No Response"},
    ])
    write(folder, "tasks", [
        {"id": "t1", "application_id": "a1", "title": "Follow up", "due_at": "2026-12-17", "automated": "true"},
    ])
    write(folder, "activity_log", [])
    write(folder, "application_stage_history", [])


class InitTest(unittest.TestCase):
    def test_init_writes_six_tables_and_keeps_existing(self):
        with tempfile.TemporaryDirectory() as d:
            code, _ = run("init", d)
            self.assertEqual(code, 0)
            self.assertEqual(sorted(os.listdir(d)), sorted(n + ".csv" for n in jobcrm.TABLES))
            with open(os.path.join(d, "companies.csv"), "a") as f:
                f.write("c1,Kept\n")
            run("init", d)
            with open(os.path.join(d, "companies.csv")) as f:
                self.assertIn("Kept", f.read())

    def test_init_output_passes_check(self):
        # Hand-off: an empty sheet made by init is a valid input to check.
        with tempfile.TemporaryDirectory() as d:
            run("init", d)
            code, out = run("check", d, "--today", TODAY)
            self.assertEqual(code, 0, out)


class CheckTest(unittest.TestCase):
    def test_clean_folder(self):
        with tempfile.TemporaryDirectory() as d:
            good_folder(d)
            code, out = run("check", d, "--today", TODAY)
            self.assertEqual(code, 0, out)

    def test_missing_table_and_column(self):
        with tempfile.TemporaryDirectory() as d:
            good_folder(d)
            os.remove(os.path.join(d, "tasks.csv"))
            code, out = run("check", d, "--today", TODAY)
            self.assertEqual(code, 2)
            self.assertIn("missing table: tasks", out)
        with tempfile.TemporaryDirectory() as d:
            good_folder(d)
            with open(os.path.join(d, "companies.csv"), "w") as f:
                f.write("id,website\nc1,x.test\n")
            code, out = run("check", d, "--today", TODAY)
            self.assertEqual(code, 2)
            self.assertIn("missing column(s): name", out)

    def test_optional_tables_may_be_absent(self):
        with tempfile.TemporaryDirectory() as d:
            good_folder(d)
            os.remove(os.path.join(d, "activity_log.csv"))
            os.remove(os.path.join(d, "application_stage_history.csv"))
            code, out = run("check", d, "--today", TODAY)
            self.assertEqual(code, 0, out)

    def test_problems_found(self):
        with tempfile.TemporaryDirectory() as d:
            good_folder(d)
            write(d, "companies", [
                {"id": "c1", "name": "Example Analytics", "website": "https://example-analytics.test"},
                {"id": "c2", "name": "Sample Data Co"},
                {"id": "c3", "name": "example analytics, inc.", "priority": "urgent"},
            ])
            write(d, "contacts", [
                {"id": "p1", "company_id": "c1", "name": "A", "role": "Recruiter", "email": "R@X.test"},
                {"id": "p2", "company_id": "c9", "name": "B", "role": "Recruiter", "email": "r@x.test"},
            ])
            write(d, "applications", [
                {"id": "a1", "company_id": "c1", "job_title": "GTM Engineer", "stage": "Applied",
                 "applied_at": ""},
                {"id": "a2", "company_id": "c1", "job_title": "gtm  engineer", "stage": "Interviewing"},
                {"id": "a3", "company_id": "c2", "job_title": "Ops", "stage": "Rejected"},
                {"id": "a4", "company_id": "c2", "job_title": "Founding GTM", "stage": "Referral Requested",
                 "source": "Referral", "stage_entered_at": "2026-11-01"},
                {"id": "a5", "company_id": "c2", "job_title": "Analyst", "stage": "Final Round",
                 "source": "Network", "last_contacted_at": "16/12/2026"},
            ])
            write(d, "tasks", [
                {"id": "t1", "application_id": "a1", "title": "Old follow-up", "due_at": "2026-12-01"},
            ])
            code, out = run("check", d, "--today", TODAY)
            self.assertEqual(code, 1)
            for expected in [
                "priority 'urgent'", "same company name", "same email", "c9 has no matching row",
                "same company and job title", "stage 'Interviewing'", "has no applied_at",
                "no job posting link and no source", "Rejected with no rejection_reason",
                "no Referral contact", "quiet for 45 days", "'Old follow-up' was due 2026-12-01",
                "is not a date",
            ]:
                self.assertIn(expected, out)

    def test_do_not_contact_with_planned_email(self):
        with tempfile.TemporaryDirectory() as d:
            good_folder(d)
            write(d, "contacts", [
                {"id": "p1", "company_id": "c1", "name": "A", "role": "Recruiter", "do_not_contact": "yes"},
                {"id": "p2", "company_id": "c2", "name": "B", "role": "Referral"},
            ])
            write(d, "activity_log", [
                {"id": "l1", "contact_id": "p1", "activity_type": "email", "body": "planned",
                 "happened_at": "2026-12-20"},
            ])
            code, out = run("check", d, "--today", TODAY)
            self.assertEqual(code, 1)
            self.assertIn("do_not_contact", out)


class PlanTest(unittest.TestCase):
    def test_plan_matches_database_rules(self):
        with tempfile.TemporaryDirectory() as d:
            good_folder(d)
            write(d, "applications", [
                # Has an open task already: nothing planned.
                {"id": "a1", "company_id": "c1", "job_title": "GTM Engineer", "stage": "Applied",
                 "stage_entered_at": "2026-12-12"},
                # Referral asked two days ago: follow-up five days after.
                {"id": "a2", "company_id": "c2", "job_title": "Founding GTM Engineer",
                 "stage": "Referral Requested", "stage_entered_at": "2026-12-14"},
                # Interview yesterday: thank-you due today.
                {"id": "a3", "company_id": "c1", "job_title": "RevOps Engineer", "stage": "Hiring Manager",
                 "stage_entered_at": "2026-12-15"},
                # Quiet for 20 days: decide today.
                {"id": "a4", "company_id": "c1", "job_title": "Ops Engineer", "stage": "Applied",
                 "applied_at": "2026-11-26", "stage_entered_at": "2026-11-26"},
                # Closed and research-only rows: nothing planned.
                {"id": "a5", "company_id": "c1", "job_title": "Old", "stage": "Rejected",
                 "rejection_reason": "Withdrew"},
                {"id": "a6", "company_id": "c1", "job_title": "Maybe", "stage": "Target Company"},
            ])
            out_csv = os.path.join(d, "planned.csv")
            code, out = run("plan", d, "--today", TODAY, "--out", out_csv)
            self.assertEqual(code, 0)
            with open(out_csv, newline="") as f:
                planned = {r["application_id"]: r for r in csv.DictReader(f)}
            self.assertEqual(set(planned), {"a2", "a3", "a4"})
            self.assertEqual(planned["a2"]["due_at"], "2026-12-19")
            self.assertIn("Follow up with Sample Data Co", planned["a2"]["title"])
            self.assertEqual(planned["a3"]["due_at"], "2026-12-16")
            self.assertIn("thank-you", planned["a3"]["title"])
            self.assertEqual(planned["a4"]["due_at"], TODAY)
            self.assertIn("or close it", planned["a4"]["title"])
            self.assertIn("Nothing was written or sent", out)

    def test_planned_rows_pass_check_once_added(self):
        # Hand-off to the next step: pasting the planned rows into tasks gives a clean check.
        with tempfile.TemporaryDirectory() as d:
            good_folder(d)
            out_csv = os.path.join(d, "planned.csv")
            run("plan", d, "--today", TODAY, "--out", out_csv)
            with open(out_csv, newline="") as f:
                planned = list(csv.DictReader(f))
            with open(os.path.join(d, "tasks.csv"), newline="") as f:
                tasks = list(csv.DictReader(f))
            os.remove(out_csv)
            write(d, "tasks", tasks + planned)
            code, out = run("check", d, "--today", TODAY)
            self.assertEqual(code, 0, out)
            code, out = run("plan", d, "--today", TODAY)
            self.assertIn("0 follow-up task(s)", out)


class MetricsTest(unittest.TestCase):
    def test_funnel_uses_furthest_stage_reached(self):
        with tempfile.TemporaryDirectory() as d:
            good_folder(d)
            write(d, "applications", [
                {"id": "a1", "company_id": "c1", "job_title": "A", "source": "Referral", "stage": "Rejected",
                 "applied_at": "2026-12-01", "rejection_reason": "Rejected After Interview"},
                {"id": "a2", "company_id": "c1", "job_title": "B", "source": "Referral", "stage": "Offer",
                 "applied_at": "2026-12-01"},
                {"id": "a3", "company_id": "c2", "job_title": "C", "source": "Cold Apply", "stage": "Applied",
                 "applied_at": "2026-12-02"},
            ])
            write(d, "application_stage_history", [
                {"id": "h1", "application_id": "a1", "from_stage": "Applied", "to_stage": "Recruiter Screen"},
                {"id": "h2", "application_id": "a1", "from_stage": "Recruiter Screen", "to_stage": "Rejected"},
            ])
            write(d, "activity_log", [
                {"id": "l1", "application_id": "a2", "activity_type": "interview", "body": "screen",
                 "happened_at": "2026-12-05"},
                {"id": "l2", "application_id": "a1", "activity_type": "email", "body": "Got a reply",
                 "happened_at": "2026-12-03"},
            ])
            code, out = run("metrics", d)
            self.assertEqual(code, 0)
            referral = next(line for line in out.splitlines() if line.startswith("Referral"))
            self.assertEqual(referral.split()[1:6], ["2", "2", "2", "1", "1"])
            self.assertIn("100%", referral)
            cold = next(line for line in out.splitlines() if line.startswith("Cold Apply"))
            self.assertIn("0%", cold)
            self.assertIn("Median days from applying to first reply: 3", out)
            self.assertIn("still noise", out)


class NormaliseTest(unittest.TestCase):
    def test_keys(self):
        self.assertEqual(jobcrm.norm_company(" Example Analytics, Inc. "), "example analytics")
        self.assertEqual(jobcrm.norm_domain("https://www.Example.test/jobs?x=1"), "example.test")
        self.assertEqual(jobcrm.norm_linkedin("https://www.linkedin.com/in/Test/?utm=1"),
                         "linkedin.com/in/test")
        self.assertEqual(jobcrm.norm_job_url("https://jobs.test/1/?ref=li#apply"), "jobs.test/1")

    def test_postgres_export_booleans(self):
        # Hand-off from the app: psql exports booleans as t and f.
        self.assertTrue(jobcrm.as_bool("t"))
        self.assertFalse(jobcrm.as_bool("f"))


if __name__ == "__main__":
    unittest.main()
