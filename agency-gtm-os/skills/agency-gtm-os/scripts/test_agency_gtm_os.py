"""Tests for the agency-gtm-os scripts (made-up data, no network).
Run: python -m unittest discover -s agency-gtm-os/skills/agency-gtm-os/scripts -p "test_*.py" """
import contextlib
import csv
import http.server
import io
import json
import os
import pathlib
import re
import subprocess
import tempfile
import threading
import unittest
import urllib.error
import urllib.parse
from unittest import mock

import campaign_numbers
import fields
import gtm_db
import gtm_load
import list_clean
import score_companies
import store
import workspace

SKILL = pathlib.Path(__file__).resolve().parents[1]
EX = SKILL / "examples"


def run(main, *argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = main([str(x) for x in argv])
        except SystemExit as e:
            code = e.code if isinstance(e.code, int) else 2
            err.write("" if isinstance(e.code, int) else str(e.code))
    return code, out.getvalue() + err.getvalue()


def rows(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


class Folder(unittest.TestCase):
    """Each test works in an empty folder, with no store or keys set."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.here = pathlib.Path(tmp.name)
        old = os.getcwd()
        self.addCleanup(os.chdir, old)
        os.chdir(self.here)
        clean = {k: v for k, v in os.environ.items() if not re.match(r"GTM_|SUPABASE_|INSTANTLY_|LEMLIST_|SMARTLEAD_", k)}
        env = mock.patch.dict(os.environ, clean, clear=True)
        env.start()
        self.addCleanup(env.stop)

    def file(self, name, text):
        p = self.here / name
        p.write_text(text, encoding="utf-8")
        return p

    def yes(self, main, *argv):
        """Preview, take the code, write."""
        code, text = run(main, *argv)
        self.assertEqual(code, 1, text)
        return run(main, *argv, "--yes", re.search(r"--yes (\w{8})", text).group(1))


class Fields(unittest.TestCase):
    def test_one_profile_however_it_is_written(self):
        for u in ("https://www.linkedin.com/in/JaneSmith", "linkedin.com/in/janesmith/", "http://uk.linkedin.com/in/janesmith/?locale=en_US"):
            self.assertEqual(fields.linkedin(u), "linkedin.com/in/janesmith")

    def test_domains_and_numbers(self):
        self.assertEqual(fields.domain("https://www.Acme.example/about?x=1"), "acme.example")
        for text, n in (("1,200+", 1200), ("51-200", 51), ("$25M-$50M", 25e6), ("$2.1B", 2.1e9), ("10 million", 1e7), ("1,200 employees", 1200), ("n/a", None), ("", None)):
            self.assertEqual(fields.number(text), n, text)

    def test_a_plain_status_column_is_not_read_as_an_email_status(self):
        mapping, left = fields.map_headers(["Name", "Email", "Status"], "contacts")
        self.assertNotIn("email_status", mapping)
        self.assertEqual(left, ["Status"])


class Lists(Folder):
    def combined(self):
        code, text = run(list_clean.main, "combine", EX / "contacts-apollo.csv", EX / "contacts-clay.csv", "--out", "people.csv")
        self.assertEqual(code, 0, text)
        return {r["full_name"]: r for r in rows("people.csv")}

    def test_combine_makes_one_row_per_person_and_keeps_email_and_status_together(self):
        people = self.combined()
        self.assertEqual(len(people), 9)
        tobias = people["Tobias Renwick"]
        self.assertEqual((tobias["email"], tobias["email_status"]), ("t.renwick@pellworth-foods.example", "valid"))
        self.assertEqual(tobias["location"], "Columbus")
        self.assertEqual(tobias["linkedin_url"], "https://www.linkedin.com/in/tobias-renwick-demo")

    def test_two_profiles_on_a_shared_inbox_stay_two_people(self):
        self.file("a.csv", "Name,LinkedIn URL,Email\nA One,linkedin.com/in/a-one,info@x.example\nB Two,linkedin.com/in/b-two,info@x.example\n")
        run(list_clean.main, "combine", "a.csv", "--out", "o.csv")
        self.assertEqual(len(rows("o.csv")), 2)

    def test_ready_drops_everyone_who_should_not_be_written_to(self):
        self.combined()
        run(score_companies.main, EX / "companies.csv", "--model", EX / "scoring-model.json", "--out", "scored.csv")
        run(list_clean.main, "match", "people.csv", "--companies", "scored.csv", "--tiers", "T1,T2", "--out", "matched.csv")
        self.assertNotIn("Rosalind Mbeki-Lunde", [r["full_name"] for r in rows("matched.csv")])
        code, text = run(list_clean.main, "ready", "matched.csv", "--never-contact", EX / "never-contact.csv", "--cap", "2",
                         "--out", "ready.csv", "--dropped", "dropped.csv")
        self.assertEqual(code, 0, text)
        self.assertEqual({r["full_name"] for r in rows("ready.csv")}, {"Maren Oduya", "Tobias Renwick", "Emeka Strand"})
        why = {r["full_name"]: r["reason"] for r in rows("dropped.csv")}
        self.assertIn("never-contact", why["Piotr Haldane"])
        self.assertIn("never-contact", why["Callum Dreyfus"])
        self.assertIn("cap", why["Ines Calloway"])
        self.assertIn("isn't verified", why["Sunniva Achterberg"])
        self.assertIn("catch-all", why["Yusra Finch"])

    def test_an_opt_out_from_an_address_we_no_longer_use_still_counts(self):
        head = "Name,LinkedIn URL,Email,Email Status,Company,Domain\n"
        self.file("a.csv", head + "Ada Lunde,linkedin.com/in/ada-l,ada@old.example,unknown,New Co,new.example\n")
        self.file("b.csv", head + "Ada Lunde,linkedin.com/in/ada-l,ada@new.example,valid,New Co,new.example\n")
        run(list_clean.main, "combine", "a.csv", "b.csv", "--out", "o.csv")
        self.assertEqual((rows("o.csv")[0]["email"], rows("o.csv")[0]["Other emails"]), ("ada@new.example", "ada@old.example"))
        code, text = run(list_clean.main, "ready", "o.csv", "--never-contact", self.file("n.csv", "who\nada@old.example\n"), "--out", "r.csv")
        self.assertEqual(code, 1)
        self.assertIn("on the never-contact list", text)

    def test_a_never_contact_row_nobody_can_match_stops_the_run(self):
        self.combined()
        bad = self.file("never.csv", "who\nthaxmoor-dairy.example\nPiotr from Grennick\n")
        code, text = run(list_clean.main, "ready", "people.csv", "--never-contact", bad, "--out", "ready.csv")
        self.assertEqual(code, 2)
        self.assertIn("1 of 2 rows", text)
        self.assertFalse(pathlib.Path("ready.csv").exists())

    def test_no_never_contact_list_writes_nothing(self):
        self.combined()
        for args in ([], ["--never-contact", self.file("n.csv", "")], ["--never-contact", self.file("h.csv", "email,reason\n")],
                     ["--never-contact", self.file("x.csv", "none\n")]):
            code, text = run(list_clean.main, "ready", "people.csv", *args, "--out", "r.csv")
            self.assertEqual(code, 2, text)
            self.assertFalse(pathlib.Path("r.csv").exists(), text)

    def test_a_person_can_say_nobody_is_on_the_list(self):
        self.combined()
        code, text = run(list_clean.main, "ready", "people.csv", "--never-contact", self.file("n.csv", "none,Sam,2026-12-28\n"), "--out", "r.csv")
        self.assertEqual(code, 0, text)
        self.assertIn("confirmed by Sam, 2026-12-28", text)

    def test_the_finished_examples_are_what_the_scripts_make(self):
        self.combined()
        run(score_companies.main, EX / "companies.csv", "--model", EX / "scoring-model.json", "--out", "scored.csv")
        for name in ("people.csv", "scored.csv"):
            self.assertEqual(rows(name), rows(EX / name), name)


class Scoring(Folder):
    def scored(self, model=EX / "scoring-model.json"):
        code, text = run(score_companies.main, EX / "companies.csv", "--model", model, "--out", "scored.csv")
        self.assertEqual(code, 0, text)
        return {r["company_name"]: r for r in rows("scored.csv")}, text

    def test_tiers_reasons_and_repeats(self):
        got, _ = self.scored()
        self.assertEqual(len(got), 13)
        self.assertEqual((got["Pellworth Foods"]["score"], got["Pellworth Foods"]["tier"]), ("94", "T1"))
        self.assertEqual(got["Marrowby Staffing"]["tier"], "DQ")
        self.assertIn("doesn't write to", got["Vasterholm Papier"]["score_reason"])

    def test_a_company_with_no_data_is_checked_not_ranked(self):
        self.assertEqual(self.scored()[0]["Dunmarrow Mills"]["tier"], "Check")

    def test_a_model_that_does_not_add_up_is_refused(self):
        m = json.loads((EX / "scoring-model.json").read_text())
        m["max"] = 90
        code, text = run(score_companies.main, EX / "companies.csv", "--model", self.file("m.json", json.dumps(m)), "--out", "s.csv")
        self.assertEqual(code, 2)
        self.assertIn("add up to 100", text)

    def test_a_field_nobody_has_is_named(self):
        m = json.loads((EX / "scoring-model.json").read_text())
        m["groups"][0]["field"] = "Site count"
        self.assertIn("Site count", self.scored(self.file("m.json", json.dumps(m)))[1])


class Records(Folder):
    def client(self):
        code, text = self.yes(gtm_db.main, "add-client", "Tallowmere", "--approver", "Sam")
        self.assertEqual(code, 0, text)

    def test_a_preview_leaves_nothing_behind(self):
        code, text = run(gtm_db.main, "add-client", "Tallowmere")
        self.assertEqual(code, 1)
        self.assertEqual(list(self.here.iterdir()), [])

    def test_a_code_fits_only_the_change_it_was_printed_for(self):
        _, text = run(gtm_db.main, "add-client", "Tallowmere")
        code = re.search(r"--yes (\w{8})", text).group(1)
        self.assertEqual(run(gtm_db.main, "add-client", "Tallowmere", "--notes", "changed", "--yes", code)[0], 1)
        self.assertEqual(run(gtm_db.main, "add-client", "Tallowmere", "--yes", code)[0], 0)

    def test_load_twice_adds_nothing_the_second_time(self):
        self.client()
        run(score_companies.main, EX / "companies.csv", "--model", EX / "scoring-model.json", "--out", "scored.csv")
        load = ("companies", "scored.csv", "--client", "Tallowmere", "--list", "January")
        code, text = self.yes(gtm_load.main, *load)
        self.assertEqual(code, 0, text)
        self.assertIn("Loaded 13", text)
        code, text = run(gtm_load.main, *load)
        self.assertEqual(code, 0)
        self.assertIn("Nothing new", text)
        code, text = run(gtm_db.main, "client", "tallowmere")
        self.assertIn("companies: 13 · Check 1 · DQ 3 · T1 3", text)
        top = store.connect().select("gtm_companies", [("domain", "eq", "pellworth-foods.example")])[0]
        self.assertEqual((top["score_reason"][:8], top["scoring_model"], top["extra"]), ("Sites 35", "tallowmere-sites-v2", {"Locations": "22"}))
        text = run(gtm_db.main, "companies", "--client", "tallowmere", "--tier", "T1")[1]
        self.assertIn("3 of 3", text)
        self.assertLess(text.index("Pellworth"), text.index("Grennick"))

    def test_the_wrong_file_is_refused(self):
        self.client()
        self.assertEqual(run(gtm_load.main, "contacts", self.file("x.csv", "colour\nred\n"), "--client", "Tallowmere", "--list", "x")[0], 2)

    def test_a_near_name_is_offered_never_used(self):
        self.client()
        code, text = run(gtm_db.main, "companies", "--client", "Tallow")
        self.assertEqual(code, 2)
        self.assertIn("Did you mean tallowmere", text)

    def test_a_lesson_needs_numbers_behind_its_status(self):
        self.client()
        lesson = ("log-lesson", "--client", "tallowmere", "--category", "angle", "--label", "Bakeries", "--lesson", "Works", "--replies", "21")
        self.assertIn("Not enough", run(gtm_db.main, *lesson, "--contacted", "320", "--status", "proven")[1])
        self.assertEqual(self.yes(gtm_db.main, *lesson, "--contacted", "620", "--status", "validated")[0], 0)
        self.assertIn("3.4% replied of 620", run(gtm_db.main, "lessons", "--client", "tallowmere")[1])

    def test_a_live_campaign_names_who_approved_it(self):
        self.client()
        self.assertEqual(self.yes(gtm_db.main, "add-campaign", "Bakeries", "--client", "tallowmere")[0], 0)
        self.assertEqual(run(gtm_db.main, "set-campaign", "Bakeries", "--client", "tallowmere", "--status", "live")[0], 2)
        self.assertEqual(self.yes(gtm_db.main, "set-campaign", "Bakeries", "--client", "tallowmere", "--status", "live", "--approved-by", "Sam")[0], 0)


class FakeSupabase(http.server.BaseHTTPRequestHandler):
    """Just enough of the REST API: eq and ilike filters, order, limit, offset, exact counts, insert, update."""
    data, calls = {}, []

    def log_message(self, *a):
        pass

    def answer(self, code, body, **headers):
        raw = json.dumps(body).encode()
        self.send_response(code)
        for k, v in {"Content-Length": len(raw), **headers}.items():
            self.send_header(k.replace("_", "-"), str(v))
        self.end_headers()
        self.wfile.write(raw)

    def parts(self):
        url = urllib.parse.urlsplit(self.path)
        q = dict(urllib.parse.parse_qsl(url.query))
        self.calls.append((self.command, url.path, dict(self.headers)))
        got = self.data.setdefault(url.path.rsplit("/", 1)[1], [])
        for k, v in q.items():
            if k not in ("select", "order", "limit", "offset", "columns"):
                op, want = v.split(".", 1)
                got = [r for r in got if (str(r.get(k)) == want if op == "eq" else want.strip("*").lower() in str(r.get(k)).lower())]
        return url.path.rsplit("/", 1)[1], q, got

    def do_GET(self):
        _, q, got = self.parts()
        page = got[int(q.get("offset", 0)):][:min(1000, int(q.get("limit", 1000)))]
        blank = {c: None for c in store.types(self.path.split("?")[0].rsplit("/", 1)[1])}
        self.answer(200, [{**blank, **r} for r in page], Content_Range=f"0-{len(page)}/{len(got)}")

    def do_POST(self):
        table, _, _ = self.parts()
        new = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        for r in new:
            r.update(id=f"id-{len(self.data[table])}", created_at="2027-01-05T09:00:00+00:00")
            self.data[table].append(r)
        self.answer(201, [{"id": r["id"]} for r in new])

    def do_PATCH(self):
        _, _, got = self.parts()
        for r in got:
            r.update(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
        self.answer(200, [])


class OnSupabase(Folder):
    def setUp(self):
        super().setUp()
        FakeSupabase.data, FakeSupabase.calls = {}, []
        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), FakeSupabase)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        os.environ.update(GTM_STORE="supabase", SUPABASE_URL=f"http://127.0.0.1:{server.server_port}", SUPABASE_KEY="sb_secret_made_up", no_proxy="*")

    def test_the_same_commands_work_and_more_than_1000_rows_are_counted(self):
        self.assertEqual(self.yes(gtm_db.main, "add-client", "Tallowmere & Sons")[0], 0)
        self.file("many.csv", "Name,Domain,Tier\n" + "".join(f"Co {i},co{i}.example,T{i % 2 + 1}\n" for i in range(1203)))
        load = ("companies", "many.csv", "--client", "Tallowmere & Sons", "--list", "Big")
        code, text = self.yes(gtm_load.main, *load)
        self.assertIn("Loaded 1,203", text)
        self.assertIn("companies: 1,203 · T1 602 · T2 601", run(gtm_db.main, "client", "tallowmere-and-sons")[1])
        self.assertIn("20 of 602", run(gtm_db.main, "companies", "--client", "tallowmere-and-sons", "--tier", "T1")[1])
        self.assertIn("Nothing new", run(gtm_load.main, *load)[1])
        self.assertEqual(self.yes(gtm_db.main, "set-client", "tallowmere-and-sons", "--status", "paused")[0], 0)
        self.assertIn("(paused)", run(gtm_db.main, "clients")[1])

    def test_a_preview_only_reads(self):
        run(gtm_db.main, "add-client", "Tallowmere")
        self.assertEqual({c[0] for c in FakeSupabase.calls}, {"GET"})

    def test_a_new_key_goes_in_one_header_only(self):
        run(gtm_db.main, "clients")
        head = {k.lower() for k in FakeSupabase.calls[0][2]}
        self.assertIn("apikey", head)
        self.assertNotIn("authorization", head)

    def test_the_public_key_is_refused(self):
        os.environ["SUPABASE_KEY"] = "sb_publishable_made_up"
        self.assertIn("public key", run(gtm_db.main, "clients")[1])


class Schema(unittest.TestCase):
    SQL = (SKILL / "templates" / "schema.sql").read_text(encoding="utf-8")

    def test_the_file_is_what_the_script_prints(self):
        self.assertEqual(self.SQL, store.postgres_schema())

    def test_every_table_is_closed_to_the_public_key(self):
        made = set(re.findall(r"^create table (\w+)", self.SQL, re.M))
        self.assertEqual(made, set(re.findall(r"^alter table (\w+) enable row level security;", self.SQL, re.M)))
        self.assertEqual(made, set(re.findall(r"^revoke all on (\w+) from anon, authenticated;", self.SQL, re.M)))
        self.assertNotIn("create policy", self.SQL.lower())
        self.assertNotRegex(self.SQL, r"api_key|secret_value|password")


class Numbers(Folder):
    def test_two_weeks_from_exports(self):
        for week, day in (("1", "2027-01-11"), ("2", "2027-01-18")):
            code, text = run(campaign_numbers.main, "add", EX / f"numbers-week-{week}.csv", "--client", "tallowmere", "--platform", "emailbison", "--date", day)
            self.assertEqual(code, 0, text)
        code, text = run(campaign_numbers.main, "trend", "--client", "tallowmere")
        self.assertEqual(code, 1)
        self.assertRegex(text, r"Plants that.*\n.*Scale: 5\.3% positive")
        self.assertRegex(text, r"Renewals nobody.*\n.*Stop: 0\.6% positive")
        self.assertRegex(text, r"New CFO.*\n.*Look now: 4\.6% bounced")
        self.assertIn("replies +22", text)

    def test_too_few_people_is_too_early(self):
        run(campaign_numbers.main, "add", EX / "numbers-week-1.csv", "--client", "tallowmere", "--platform", "emailbison")
        self.assertIn("Too early: 140 contacted", run(campaign_numbers.main, "trend", "--client", "tallowmere")[1])

    def test_a_low_start_is_not_a_stop_and_a_missing_count_is_said(self):
        self.file("n.csv", "Campaign,Contacted,Interested\nA,240,1\nB,,1\n")
        run(campaign_numbers.main, "add", "n.csv", "--client", "tallowmere", "--platform", "other")
        text = run(campaign_numbers.main, "trend", "--client", "tallowmere")[1]
        self.assertIn("Keep: 0.4% positive so far, which is low; decide at 500", text)
        self.assertIn("doesn't say how many people", text)

    def test_a_key_does_not_follow_a_redirect(self):
        self.assertIsNone(campaign_numbers.Stay().redirect_request(None, None, 302, "", {}, "https://elsewhere.example"))

    def test_pull_reads_with_the_clients_own_key_and_shows_it_nowhere(self):
        self.file(".env", "INSTANTLY_API_KEY_TALLOWMERE='made-up-key-1'   # read only\n")
        answer = [{"campaign_id": "c1", "campaign_name": "Bakeries", "campaign_status": 1, "contacted_count": 320, "emails_sent_count": 610,
                   "reply_count_unique": 21, "total_opportunities": 9, "bounced_count": 5, "unsubscribed_count": 2}]
        with mock.patch.object(campaign_numbers, "get", return_value=answer) as got:
            code, text = run(campaign_numbers.main, "pull", "--client", "tallowmere", "--platform", "instantly", "--date", "2027-01-18")
        self.assertEqual(code, 0, text)
        self.assertEqual(got.call_args.args[1], {"Authorization": "Bearer made-up-key-1"})
        self.assertNotIn("made-up-key-1", text)
        self.assertIn("active", (self.here / "clients/tallowmere/reports/numbers/2027-01-18-instantly.csv").read_text())

    def test_lemlist_and_smartlead_answers_become_the_same_columns(self):
        os.environ.update(LEMLIST_API_KEY="k", SMARTLEAD_API_KEY="k")
        lemlist = [[{"_id": "cam_1", "name": "Bakeries", "status": "running"}],
                   {"nbLeadsReached": 320, "messagesSent": 610, "nbLeadsAnswered": 31, "nbLeadsInterested": 17, "messagesBounced": 5, "nbLeadsUnsubscribed": 2}]
        smartlead = [[{"id": 7, "name": "Bakeries", "status": "ACTIVE"}],
                     {"unique_sent_count": "320", "sent_count": "610", "reply_count": "31", "bounce_count": "5", "unsubscribed_count": "2",
                      "campaign_lead_stats": {"total": 400, "interested": 17}}]
        for tool, answers, path in (("lemlist", lemlist, "/api/v2/campaigns/cam_1/stats?startDate="), ("smartlead", smartlead, "/campaigns/7/analytics?")):
            with mock.patch.object(campaign_numbers, "get", side_effect=answers) as got:
                code, text = run(campaign_numbers.main, "pull", "--client", "tallowmere", "--platform", tool, "--date", "2027-01-18")
            self.assertEqual(code, 0, text)
            self.assertIn(path, got.call_args.args[0])
            r = rows(f"clients/tallowmere/reports/numbers/2027-01-18-{tool}.csv")[0]
            self.assertEqual([r[c] for c in campaign_numbers.COUNTS], ["320", "610", "31", "17", "5", "2"], tool)

    def test_an_error_never_repeats_an_address_with_a_key_in_it(self):
        os.environ["SMARTLEAD_API_KEY"] = "made-up-key-2"
        error = urllib.error.HTTPError("https://server.smartlead.ai/?api_key=made-up-key-2", 401, "no", {}, io.BytesIO(b""))
        with mock.patch("urllib.request.OpenerDirector.open", side_effect=error):
            code, text = run(campaign_numbers.main, "pull", "--client", "tallowmere", "--platform", "smartlead")
        self.assertEqual(code, 2)
        self.assertIn("server.smartlead.ai answered 401", text)
        self.assertNotIn("made-up-key-2", text)

    def test_it_never_writes_to_a_sending_tool(self):
        text = pathlib.Path(campaign_numbers.__file__).read_text(encoding="utf-8")
        self.assertNotRegex(text, r"method\s*=|data\s*=")


class Workspace(Folder):
    def git(self, *a):
        subprocess.run(["git", "-C", str(self.here), "-c", "user.name=t", "-c", "user.email=t@t.example", *a], check=True, capture_output=True)

    def test_start_keeps_what_is_there_and_client_files_stay_out_of_git(self):
        self.file("AGENTS.md", "mine")
        self.assertEqual(run(workspace.main, "start", ".")[0], 0)
        self.assertEqual((self.here / "AGENTS.md").read_text(), "mine")
        self.assertEqual(run(workspace.main, "client", ".", "Tallowmere & Co")[0], 0)
        context = self.here / "clients" / "tallowmere-and-co" / "context.md"
        self.assertTrue(context.read_text().startswith("# Tallowmere & Co\n"))
        context.write_text("filled in")
        run(workspace.main, "client", ".", "Tallowmere & Co")
        self.assertEqual(context.read_text(), "filled in")
        self.git("init", "-q")
        self.file(".env", "INSTANTLY_API_KEY_X=1")
        code, text = run(workspace.main, "check", ".")
        self.assertEqual(code, 0, text)
        self.git("add", "-A")
        listed = subprocess.run(["git", "ls-files"], capture_output=True, text=True).stdout
        self.assertNotIn("tallowmere", listed)
        self.assertIn("clients/_template/context.md", listed)

    def test_check_finds_a_forced_client_file_and_a_key(self):
        run(workspace.main, "start", ".")
        run(workspace.main, "client", ".", "Tallowmere")
        self.git("init", "-q")
        self.git("add", "-f", "clients/tallowmere/context.md")
        self.file("notes.md", "The header is Bearer 7|" + "aB3" * 14)
        code, text = run(workspace.main, "check", ".")
        self.assertEqual(code, 1)
        self.assertIn("clients/tallowmere/context.md: client data", text)
        self.assertIn("notes.md, line 1: looks like a key", text)
        self.assertNotIn("aB3aB3", text)


if __name__ == "__main__":
    unittest.main()
