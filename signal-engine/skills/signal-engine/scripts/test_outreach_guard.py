"""Tests for outreach_guard.py. Run: python -m unittest discover -s signal-engine/skills/signal-engine/scripts -p "test_*.py" """
import contextlib
import csv
import io
import pathlib
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import outreach_guard as g  # noqa: E402

GOOD = "Subject: renewal dates\n\nHi Maren,\n\nYou opened two sites this year. Are the contracts on one list?\n\n"
SENDER = ["--name", "Sam Reed", "--company", "Tallowmere", "--address", "12 Mill Lane, Leeds"]
FOOTER = "Sam Reed, Tallowmere Ltd\n12 Mill Lane\nLeeds\nTell me to stop and I won't write again.\n"


class Guard(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = pathlib.Path(tmp.name)

    def file(self, name, text, encoding="utf-8"):
        p = self.dir / name
        p.write_text(text, encoding=encoding)
        return str(p)

    def run_it(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            try:
                code = g.main([str(a) for a in args])
            except SystemExit as e:
                code = e.code
        return code, out.getvalue()

    def contacts(self, people, never, encoding="utf-8"):
        out = self.dir / "clear.csv"
        code, text = self.run_it("contacts", self.file("p.csv", people), "--never", self.file("n.csv", never, encoding), "--out", out)
        kept = list(csv.DictReader(io.StringIO(out.read_text(encoding="utf-8")))) if out.exists() else None
        return code, text, kept

    def test_there_is_no_way_to_run_without_the_list(self):
        people = self.file("p.csv", "email\na@one.example\n")
        self.assertEqual(self.run_it("contacts", people)[0], 2)
        self.assertEqual(self.run_it("contacts", people, "--never", self.dir / "gone.csv", "--out", self.dir / "o.csv")[0], 2)
        self.assertFalse((self.dir / "o.csv").exists())

    def test_an_empty_list_needs_a_person_to_say_so(self):
        for text in ("", "email,reason\n", "none\n"):
            code, _, kept = self.contacts("email\na@one.example\n", text)
            self.assertEqual((code, kept), (2, None), text)
        code, text, kept = self.contacts("email\na@one.example\n", "none,Sam,2026-12-28\n")
        self.assertEqual((code, len(kept)), (0, 1))
        self.assertIn("Sam, 2026-12-28", text)

    def test_every_kind_of_address_is_matched(self):
        never = "who,reason\nada@one.example,asked to stop\ntwo.example,customer\nhttps://www.linkedin.com/in/Joe-Park/?x=1,asked to stop\n"
        people = ("name,email,company_domain,linkedin_url\n"
                  "Ada,ADA@one.example,,\nBo,bo@mail.two.example,,\nCy,,https://www.two.example/team,\n"
                  "Joe,,,linkedin.com/in/joe-park\nDee,dee@three.example,three.example,linkedin.com/in/dee\n")
        code, text, kept = self.contacts(people, never)
        self.assertEqual(code, 1)
        self.assertEqual([r["name"] for r in kept], ["Dee"])
        self.assertIn("customer", text)

    def test_a_list_saved_by_excel_still_counts(self):
        _, _, kept = self.contacts("name,Work Email\nAda,ada@one.example\nBo,bo@two.example\n", "Domain,Reason\none.example,customer\n", "utf-8-sig")
        self.assertEqual([r["name"] for r in kept], ["Bo"])

    def test_a_list_saved_with_semicolons_still_counts(self):
        """Excel does this in much of Europe. Read as one column, the list would look fine and match nobody."""
        _, _, kept = self.contacts("name;email\nAda;ada@one.example\nBo;bo@two.example\n", "domain;reason\none.example;customer, since May\n")
        self.assertEqual([r["name"] for r in kept], ["Bo"])

    def test_the_example_in_the_rules_works(self):
        page = pathlib.Path(__file__).resolve().parents[1] / "references" / "compliance-and-safety.md"
        never = page.read_text(encoding="utf-8").split("```\n")[1].split("```")[0]
        _, _, kept = self.contacts("name,email,linkedin\nA,ada@one.example,\nB,bo@two.example,\nC,,https://linkedin.com/in/Joe-Park\nD,dee@one.example,\n", never)
        self.assertEqual([r["name"] for r in kept], ["D"])

    def test_a_social_page_is_not_the_company(self):
        self.assertEqual(g.describe({"Facebook Url": "https://facebook.com/acme", "Website": "http://www.acme.example/"}), [("domain", "acme.example")])

    def test_list_without_a_header(self):
        _, _, kept = self.contacts("name,company,profile\nKai,X,li/old-contact\nAnn,Corvane Foods Ltd,li/ann\nBea,Other,li/bea\n",
                                   "li/old-contact\nCorvane Foods\n")
        self.assertEqual([r["name"] for r in kept], ["Bea"])

    def test_one_person_saying_stop_does_not_close_the_company(self):
        _, _, kept = self.contacts("name,company,email\nA,Acme,a@acme.example\nB,Acme,b@acme.example\n", "company,email,reason\nAcme,a@acme.example,asked to stop\n")
        self.assertEqual([r["name"] for r in kept], ["B"])

    def test_a_row_that_protects_nobody_stops_the_run(self):
        code, text, kept = self.contacts("email\na@one.example\n", "name,reason\nJohn Smith,asked to stop\n")
        self.assertEqual((code, kept), (2, None))
        self.assertIn("line 2", text)

    def test_people_who_cannot_be_compared_are_held(self):
        code, text, kept = self.contacts("name,linkedin_url,email\nAda,linkedin.com/in/ada,\nBo,,bo@two.example\nCy,,\n", "email\nx@one.example\n")
        self.assertEqual((code, [r["name"] for r in kept]), (1, ["Bo"]))
        self.assertEqual(text.count("can't be checked"), 2)

    def test_the_files_own_marks_count(self):
        _, _, kept = self.contacts("name,email,status,excluded\nA,a@x.example,Do not contact,\nB,b@y.example,,yes\nC,c@z.example,sent,n\n",
                                   "none,Sam,2026-12-28\n")
        self.assertEqual([r["name"] for r in kept], ["C"])

    def test_a_link_to_the_news_is_not_the_company(self):
        self.assertEqual(g.describe({"signal_link": "https://news.example/a", "source_url": "https://two.example", "website": "one.example"}),
                         [("domain", "one.example")])

    def test_email_is_complete(self):
        code, text = self.run_it("email", self.file("e.txt", GOOD), *SENDER, "--footer", self.file("f.txt", FOOTER))
        self.assertEqual(code, 0, text)

    def test_email_missing_parts(self):
        code, text = self.run_it("email", self.file("e.txt", GOOD.replace("renewal", "Re: renewal")), *SENDER)
        self.assertEqual(code, 1)
        for part in ("pretends to be a reply", "sender's name", "company", "postal address", "no way to say no"):
            self.assertIn(part, text)

    def test_ways_to_say_no(self):
        for yes in ("Unsubscribe here", "{{unsubscribe_url}}", "If it's not a fit, just say and I won't follow up.", "Reply no thanks and that's it", "You can opt out any time"):
            self.assertTrue(g.OPT_OUT.search(yes), yes)
        for no in ("Do you already have those on one list?", "Should I leave this until spring?"):
            self.assertFalse(g.OPT_OUT.search(no), no)


if __name__ == "__main__":
    unittest.main()
