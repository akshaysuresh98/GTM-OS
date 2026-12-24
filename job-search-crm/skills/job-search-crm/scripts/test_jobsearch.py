"""Tests for jobsearch.py (made-up data, no network). Run: python -m unittest test_jobsearch.py"""
import contextlib
import datetime as dt
import io
import json
import pathlib
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.request

import jobcrm
import jobsearch as js

EX = pathlib.Path(js.HERE).parents[1] / "examples" / "practice"
APP = js.HERE.parents[3] / "app" / "dist"


def run(*argv):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        try:
            js.main(list(argv))
        except SystemExit as e:
            out.write(str(e))
    return out.getvalue()


class Case(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup)
        self.d = str(pathlib.Path(t.name) / "s"); self.first = run("practice", self.d)

    def crm(self): return js.Crm(self.d)

    def test_find_adds_once_and_reads_the_ad(self):
        self.assertIn("6 new", self.first)
        self.assertIn("0 new, 6 already", run("find", self.d, "--offline", str(EX / "feeds")))
        c = self.crm()
        self.assertEqual((len(c.rows["companies"]), len(c.rows["applications"])), (3, 6))
        self.assertEqual((c.role("A3")["form_only"], c.role("A3")["visa_status"], c.role("A4")["visa_status"]), ("true", "Available", "Not available"))
        self.assertEqual(c.role("A5")["work_mode"], "")  # not stated stays not stated

    def test_a_closed_ad_closes_the_role_but_an_empty_feed_does_not(self):
        with tempfile.TemporaryDirectory() as f:
            for p in (EX / "feeds").iterdir(): (pathlib.Path(f) / p.name).write_text(p.read_text())
            q = pathlib.Path(f) / "ashby-brightloom.json"; data = json.loads(q.read_text())
            q.write_text(json.dumps({"jobs": []})); run("find", self.d, "--offline", f)
            self.assertEqual(self.crm().role("A1")["stage"], "Target Company")
            data["jobs"] = data["jobs"][1:]; q.write_text(json.dumps(data)); run("find", self.d, "--offline", f)
        self.assertEqual((self.crm().role("A1")["stage"], self.crm().role("A1")["rejection_reason"]), ("Rejected", "Role Closed"))

    def test_score_order_and_reasons(self):
        c = self.crm(); s = {a["id"]: int(a["fit_score"]) for a in c.rows["applications"]}
        self.assertEqual(s, {"A1": 100, "A2": 0, "A3": 80, "A4": 0, "A5": 65, "A6": 0})
        self.assertIn("asks for 5 years", c.role("A5")["fit_reason"])

    def test_draft_check_and_approval_need_a_person(self):
        bad = run("draft", self.d, "A1", "--file", str(EX / "draft-bad.txt"))
        for x in ("340", "Salesforce", "[company]", "passionate"): self.assertIn(x, bad)
        self.assertIn("Ready for you", run("draft", self.d, "A1", "--file", str(EX / "draft-good.txt")))
        self.assertIn("A person approves", run("approve", self.d, "A1"))
        self.assertEqual(self.crm().role("A1")["draft_status"], "Draft")

    def test_stage_rules_match_the_database(self):
        self.assertIn("--source", run("move", self.d, "A1", "Applied"))
        run("move", self.d, "A1", "Applied", "--source", "Cold Apply"); run("move", self.d, "A1", "Applied")
        run("move", self.d, "A3", "Applied", "--source", "Cold Apply")  # the ad says form only
        c = self.crm(); t = c.rows["tasks"]
        self.assertEqual([(x["application_id"], x["due_at"]) for x in t], [("A1", (dt.date.today() + dt.timedelta(days=5)).isoformat())])
        self.assertEqual(sum(h["application_id"] == "A1" for h in c.rows["application_stage_history"]), 2)
        self.assertIn("why it closed", run("move", self.d, "A1", "Rejected"))
        run("move", self.d, "A1", "Rejected", "--reason", "No Response")
        self.assertTrue(self.crm().rows["tasks"][0]["completed_at"])
        with contextlib.redirect_stdout(io.StringIO()): self.assertEqual(jobcrm.check(self.d, dt.date.today()), 0)

    def test_old_v1_1_files_still_open(self):
        p = pathlib.Path(self.d) / "applications.csv"
        p.write_text("id,company_id,job_title,visa_sponsorship,stage\nA1,C1,GTM Engineer,true,Applied\nA2,C1,Growth,false,Applied\n")
        c = self.crm(); self.assertEqual([a["visa_status"] for a in c.rows["applications"]], ["Available", "Not stated"])
        c.save(); self.assertIn("fit_score", p.read_text().splitlines()[0])

    def test_hubspot_export_has_no_people(self):
        c = self.crm(); js.api(c, "contact", {"company_id": "C1", "name": "Private Person", "role": "Recruiter"}); c.save(); run("hubspot", self.d)
        for f in ("hubspot-companies.csv", "hubspot-deals.csv"): self.assertNotIn("Private", (pathlib.Path(self.d) / f).read_text())

    @unittest.skipUnless((APP / "index.html").exists() or (js.HERE.parent / "app").exists(), "the browser app isn't built")
    def test_board_writes_through_the_same_rules_and_only_locally(self):
        port = 8931
        with contextlib.redirect_stdout(io.StringIO()):
            threading.Thread(target=js.serve, args=(self.d, port, False), daemon=True).start(); time.sleep(.4)

        def call(path, body=None, **head):
            req = urllib.request.Request(f"http://localhost:{port}{path}", json.dumps(body).encode() if body is not None else None, {"Content-Type": "application/json", **head})
            try:
                with urllib.request.urlopen(req) as r: return r.status, r.read()
            except urllib.error.HTTPError as e: return e.code, e.read()

        self.assertEqual(call("/")[0], 200)
        self.assertEqual(call("/api/all", Origin="https://other.example")[0], 403)
        self.assertEqual(call("/api/role", {"id": "A1", "stage": "Rejected"}, Origin="https://other.example")[0], 403)
        self.assertNotIn(b"PRIVATE", call("/../../../README.md")[1])
        code, data = call("/api/role", {"id": "A1", "stage": "Applied", "source": "Cold Apply"}); self.assertEqual((code, len(json.loads(data)["tasks"])), (200, 1))
        self.assertEqual(call("/api/activity", {"id": "A1", "activity_type": "email", "body": "Asked a question"})[0], 200)
        self.assertEqual(self.crm().role("A1")["last_contacted_at"], dt.date.today().isoformat())
        self.assertEqual(call("/api/role", {"id": "A2", "draft": "I grew sales by 340%"})[0], 200)
        self.assertIn(b"340", call("/api/draft", {"id": "A2"})[1])
        self.assertIn(b"already on your board", call("/api/role", {"company": "Brightloom", "job_title": "gtm engineer"})[1])


if __name__ == "__main__":
    unittest.main()
