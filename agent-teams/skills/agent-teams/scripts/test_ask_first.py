import json
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

SCRIPT = pathlib.Path(__file__).with_name("ask_first.py")
SKILL = """---
name: demo-skill
---
# Demo

## Start by asking
**Ask first, then stop.** Some text.

1. Who do you sell to,
   and why them?
2. Who approves messages?
3. What may never be said?

- A rule about answers.

## Next
1. Not a question.
"""


class AskFirst(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = pathlib.Path(self.tmp.name)
        self.skill = root / "skills" / "demo-skill"
        (self.skill / "scripts").mkdir(parents=True)
        shutil.copy(SCRIPT, self.skill / "scripts" / "ask_first.py")
        (self.skill / "SKILL.md").write_text(SKILL, encoding="utf-8")
        self.project = root / "project"
        self.project.mkdir()
        self.file = self.project / "gtm-answers" / "demo-skill.json"

    def tearDown(self):
        self.tmp.cleanup()

    def run_it(self, *args):
        return subprocess.run([sys.executable, str(self.skill / "scripts" / "ask_first.py"), *args],
                              cwd=self.project, capture_output=True, text=True)

    def fill(self, **change):
        self.run_it()
        d = json.loads(self.file.read_text())
        for i, a in enumerate(d["answers"], 1):
            a["answer"], a["from"] = change.get(f"q{i}", (f"answer {i}", "user"))
        self.file.write_text(json.dumps(d))

    def test_first_run_lists_every_question_and_stops(self):
        r = self.run_it()
        self.assertEqual(r.returncode, 4)
        self.assertIn("1. Who do you sell to, and why them?", r.stdout)
        self.assertIn("3. What may never be said?", r.stdout)
        self.assertNotIn("Not a question", r.stdout)
        self.assertEqual(len(json.loads(self.file.read_text())["answers"]), 3)

    def test_all_answered_goes_on_and_shows_the_answers(self):
        self.fill()
        r = self.run_it()
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("answer 2", r.stdout)

    def test_one_blank_answer_stops_and_names_only_that_one(self):
        self.fill(q2=("", "user"))
        r = self.run_it()
        self.assertEqual(r.returncode, 4)
        self.assertIn("2. Who approves messages?", r.stdout)
        self.assertNotIn("1. Who do you sell to", r.stdout)

    def test_answers_the_agent_filled_in_do_not_count(self):
        for how in ("", "assumed", "memory", "website", "agent"):
            self.fill(q1=("Manufacturers", how))
            self.assertEqual(self.run_it().returncode, 4, how)

    def test_placeholders_do_not_count_but_not_sure_and_none_do(self):
        for text in ("TBD", "todo", "?", "<fill in>", "assumed: the founder", "to be confirmed"):
            self.fill(q3=(text, "user"))
            self.assertEqual(self.run_it().returncode, 4, text)
        for text in ("none", "Not sure", "pick for me: weekly"):
            self.fill(q3=(text, "user"))
            self.assertEqual(self.run_it().returncode, 0, text)

    def test_confirmed_and_pick_for_me_count(self):
        self.fill(q1=("Manufacturers", "confirmed"), q2=("Priya", "pick-for-me"))
        r = self.run_it()
        self.assertEqual(r.returncode, 0)
        self.assertIn("they asked you to choose", r.stdout)

    def test_a_new_question_in_the_skill_is_asked_and_old_answers_stay(self):
        self.fill()
        p = self.skill / "SKILL.md"
        p.write_text(SKILL.replace("3. What may never be said?", "3. What may never be said?\n4. Which countries?"))
        r = self.run_it()
        self.assertEqual(r.returncode, 4)
        self.assertIn("4. Which countries?", r.stdout)
        kept = json.loads(self.file.read_text())["answers"]
        self.assertEqual(kept[0]["answer"], "answer 1")
        self.assertEqual(len(kept), 4)

    def test_scheduled_run_with_an_open_question_reports_and_writes_nothing(self):
        r = self.run_it("--scheduled")
        self.assertEqual(r.returncode, 4)
        self.assertIn("Nobody is here to answer", r.stdout)
        self.assertFalse(self.file.exists())
        self.fill()
        self.assertEqual(self.run_it("--scheduled").returncode, 0)

    def test_other_folder_and_broken_file(self):
        self.assertEqual(self.run_it("--answers", "setup/a.json").returncode, 4)
        self.assertTrue((self.project / "setup" / "a.json").exists())
        (self.project / "setup" / "a.json").write_text("{not json")
        r = self.run_it("--answers", "setup/a.json")
        self.assertEqual(r.returncode, 2)
        self.assertEqual((self.project / "setup" / "a.json").read_text(), "{not json")

    def test_a_skill_with_no_questions_is_an_error(self):
        (self.skill / "SKILL.md").write_text("# Demo\n\n## Next\n1. No.\n")
        self.assertEqual(self.run_it().returncode, 2)


if __name__ == "__main__":
    unittest.main()
