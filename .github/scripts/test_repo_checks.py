"""Do the repo's own checks catch what they are there for? Run: python -m unittest discover -s .github/scripts -p "test_*.py" """
import pathlib
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import build_catalog  # noqa: E402
import link_check  # noqa: E402
import outreach_check  # noqa: E402
import private_data_check as private  # noqa: E402
import schema_check  # noqa: E402

# Put together here, so that this file holds nothing shaped like a key.
FAKE = {"slack hook": "https://hooks.slack.com/" + "services/T0" + "0000000/B00000000/abc", "github": "ghp_" + "a1" * 18, "openai": "sk-" + "a1b2" * 8,
        "aws": "AKIA" + "A1B2C3D4E5F6G7H8", "supabase": "sb_" + "secret_" + "a1b2c3d4e5f6", "assignment": "api_key" + ' = "' + "a1b2c3d4" * 4 + '"',
        "jwt": "eyJ" + "a" * 20 + "." + "b" * 20 + "." + "c" * 20, "private key": "-----BEGIN RSA " + "PRIVATE KEY-----",
        "make hook": "https://hook.eu2." + "make.com/" + "a1b2c3d4e5f6g7h8i9"}


class PrivateData(unittest.TestCase):
    def test_every_kind_of_key_is_found(self):
        for what, line in FAKE.items():
            self.assertTrue(private.look(line), what)

    def test_ordinary_lines_pass(self):
        for line in ("SUPABASE_KEY=            # the secret key", "keep SLACK_WEBHOOK_URL in your scheduler's secrets", "ada@one.example, a@example.com",
                     "https://your-project.supabase.co", "token: a named person", "sb_secret_made_up", "uses: actions/checkout@v4"):
            self.assertEqual(private.look(line), [], line)

    def test_a_real_domain_in_an_email_is_found(self):
        self.assertTrue(private.look("write to jo@" + "somebody.io"))

    def test_files_that_do_not_belong(self):
        for name in (".env", "a/.env.local", "x/config.env", "gtm.sqlite3", "leads.csv", "signal-engine/today.csv", "a/list.xlsx", "investor-outreach/config/pipeline.toml"):
            self.assertTrue(private.look_at_name(name), name)
        for name in (".env.example", "a/config.env.example", "a/examples/leads.csv", "a/skills/a/templates/jobs.csv", "investor-outreach/config/sheet-schema.csv"):
            self.assertIsNone(private.look_at_name(name), name)


class Links(unittest.TestCase):
    def page(self, text):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = pathlib.Path(tmp.name)
        (root / "mod" / "scripts").mkdir(parents=True)
        (root / "mod" / "scripts" / "run.py").write_text("")
        (root / "mod" / "README.md").write_text("# Mod\n\n## Try it, twice\n")
        (root / "README.md").write_text(text)
        return link_check.check(root)[2]

    def test_good_links(self):
        self.assertEqual(self.page("[a](mod/) [b](mod/README.md#try-it-twice) [c](https://example.com/x) `[d](nowhere)`\n\n```\npython3 mod/scripts/run.py\n```\n"), [])

    def test_broken_ones(self):
        self.assertEqual(len(self.page("[a](gone.md) [b](mod/README.md#nope)\n\n```\npython3 mod/scripts/gone.py\n```\n")), 3)


class Outreach(unittest.TestCase):
    def test_a_new_outreach_skill_without_the_rules_fails(self):
        self.assertTrue(outreach_check.check("new-skill", "Drafts a cold email.", False))
        self.assertEqual(outreach_check.check("new-skill", "Reads a spreadsheet.", False), [])

    def test_a_skill_that_loses_the_section_fails(self):
        self.assertTrue(outreach_check.check("signal-engine", "no section", True))


class Schemas(unittest.TestCase):
    def test_a_renamed_column_fails(self):
        spec = {"files": [{"file": "candidates.csv", "required": ["company", "site"], "optional": [], "read_by": ["signal-engine/skills/signal-engine/scripts/signal_queue.py"],
                           "samples": ["signal-engine/examples/candidates.csv"]}], "brain": {"home": "company-brain", "files": {"gone.md": ""}}}
        text = "\n".join(schema_check.check_files(spec))
        for part in ("no site column", "website isn't in", "gone.md isn't there"):
            self.assertIn(part, text)


class Catalog(unittest.TestCase):
    def test_a_module_in_no_group_fails(self):
        cat = build_catalog.catalog()
        lost = cat["groups"][0]["modules"].pop()["name"]
        self.assertTrue(any(lost in p for p in build_catalog.problems(cat)))

    def test_a_neighbour_that_is_not_here_fails(self):
        with mock.patch.object(build_catalog, "NOT_SKILLS", set()):
            self.assertTrue(any("one-off" in p for p in build_catalog.problems(build_catalog.catalog())))


if __name__ == "__main__":
    unittest.main()
