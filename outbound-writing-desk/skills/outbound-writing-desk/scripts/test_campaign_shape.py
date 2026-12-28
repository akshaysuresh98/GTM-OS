"""Tests for campaign_shape.py. Run: python -m unittest discover -s outbound-writing-desk/skills/outbound-writing-desk/scripts -p "test_*.py" """
import subprocess, sys, tempfile, unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
EX = HERE.parent / "examples"
HEAD = "step,day,channel,action,only_if,purpose\n"


def check(plan, *args):
    return subprocess.run([sys.executable, "-I", str(HERE / "campaign_shape.py"), "check", str(plan), *args], capture_output=True, text=True)


def rows(text, *args):
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp) / "plan.csv"
        p.write_text(HEAD + text, encoding="utf-8")
        return check(p, *args)


class CampaignShape(unittest.TestCase):
    def test_sound_plan_passes(self):
        r = check(EX / "campaign-plan.csv", "--people", "140")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("2 weeks", r.stdout)                       # 140 invites at the weekly ceiling of 80

    def test_weak_plan_names_each_problem(self):
        r = check(EX / "campaign-plan-weak.csv", "--people", "260")
        self.assertEqual(r.returncode, 1)
        for part in ("1 day after the email before", "same purpose as step 1", "no invite before it", "same day as step 3",
                     "\"no reply\"", "no purpose", "ends on day 30", "4 emails", "260 people", "calls"):
            self.assertIn(part, r.stdout)

    def test_accepted_has_to_be_said(self):
        r = rows("1,0,linkedin,invite,,be seen\n2,4,linkedin,message,no reply,ask\n", "--people", "40")
        self.assertIn("accepted", r.stdout)
        self.assertEqual(r.returncode, 1)
        self.assertEqual(rows("1,0,linkedin,message,,ask\n", "--people", "40", "--connected").returncode, 0)

    def test_not_accepted_is_not_accepted(self):
        r = rows("1,0,linkedin,invite,,be seen\n2,7,linkedin,message,invite not accepted and no reply,ask\n", "--people", "40")
        self.assertEqual(r.returncode, 1)

    def test_email_the_same_day_as_an_unanswered_call(self):
        ok = rows("1,0,email,send,,the event\n2,4,call,call,no reply,ask\n3,4,email,send,no reply and no answer,say you rang\n", "--people", "30")
        self.assertEqual(ok.returncode, 0, ok.stdout)

    def test_the_shapes_in_the_guide_hold(self):
        cold = "1,0,linkedin,invite,,a\n2,2,email,send,no reply,b\n3,5,linkedin,message,accepted and no reply,c\n4,9,email,send,no reply,d\n"
        few = "1,0,email,send,,a\n2,3,call,call,no reply,b\n3,3,email,send,no reply,c\n4,7,linkedin,invite,no reply,d\n5,12,email,send,no reply,e\n"
        for text, args in (("1,0,email,send,,a\n2,3,email,send,no reply,b\n3,8,email,send,no reply,c\n", ("--people", "200")),
                           (cold, ("--people", "200")), (few, ("--people", "50")),
                           ("1,0,linkedin,message,,a\n2,5,linkedin,message,no reply,b\n", ("--people", "80", "--connected"))):
            r = rows(text, *args)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_bad_input_stops(self):
        for text, people in (("1,x,email,send,,a\n", "40"), ("1,5,email,send,,a\n2,3,email,send,no reply,b\n", "40"),
                             ("1,0,fax,send,,a\n", "40"), ("1,0,linkedin,like,,a\n", "40"), ("", "40"), ("1,0,email,send,,a\n", "0")):
            self.assertEqual(rows(text, "--people", people).returncode, 2, text)


if __name__ == "__main__":
    unittest.main()
