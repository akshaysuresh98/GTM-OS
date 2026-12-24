"""Tests for draft_gate.py. Run: python -m unittest discover -s signal-engine/skills/signal-engine/scripts -p "test_*.py" """
import subprocess, sys, tempfile, unittest
from pathlib import Path

S = Path(__file__).resolve().parent / "draft_gate.py"


def check(text, *args):
    with tempfile.TemporaryDirectory() as tmp:
        f = Path(tmp) / "draft.txt"
        f.write_text(text)
        return subprocess.run([sys.executable, str(S), "check", str(f), *args], capture_output=True, text=True)


class InviteNote(unittest.TestCase):
    GOOD = "Your point about renewals hiding in shared drives is one we hear a lot from procurement leads. Glad to follow what you write on it."

    def test_a_note_needs_no_question(self):
        r = check(self.GOOD, "--type", "note")
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertNotIn("questions", r.stdout.split("issues")[-1])

    def test_a_note_over_200_characters_is_flagged(self):
        self.assertIn("limit 200", check(self.GOOD + " " + self.GOOD, "--type", "note").stdout)

    def test_a_link_in_a_note_is_flagged(self):
        self.assertIn("link", check(self.GOOD[:80] + " https://example.com", "--type", "note").stdout)

    def test_a_link_blocks_only_a_first_email(self):
        self.assertEqual(check("New plant in Ohio. Worth a look? https://example.com", "--type", "first-email").returncode, 2)


if __name__ == "__main__":
    unittest.main()
