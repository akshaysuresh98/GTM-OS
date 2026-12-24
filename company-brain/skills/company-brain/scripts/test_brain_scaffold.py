"""Tests for brain_scaffold.py. Run: python -m unittest discover -s company-brain/skills/company-brain/scripts -p "test_*.py" """
import subprocess, sys, tempfile, unittest
from pathlib import Path

S = Path(__file__).resolve().parent / "brain_scaffold.py"
KINDS = ["abm", "sales", "gtm", "paid-ads", "sale-season", "brand", "product-visuals", "team-os"]


def run(*args):
    return subprocess.run([sys.executable, "-I", str(S), *args], capture_output=True, text=True)


class Scaffold(unittest.TestCase):
    def test_make_and_check_every_kind(self):
        with tempfile.TemporaryDirectory() as d:
            for k in KINDS:
                self.assertEqual(run("make", "--kind", k, "--out", f"{d}/{k}").returncode, 0, k)
                r = run("check", "--kind", k, "--dir", f"{d}/{k}")
                self.assertEqual(r.returncode, 1, k)
                self.assertNotIn("MISSING", r.stdout)
            self.assertEqual(run("make", "--kind", "abm", "--out", f"{d}/abm").returncode, 2)

    def test_shipped_layouts_match(self):
        """The empty brain each module ships is exactly what `make` writes for its kind."""
        root = S.parents[4]
        shipped = {k: root / f"{k}-brain/skills/{k}-brain/templates/brain" for k in KINDS}
        with tempfile.TemporaryDirectory() as d:
            for k, folder in shipped.items():
                if not folder.is_dir():
                    continue  # the skill was installed on its own
                run("make", "--kind", k, "--out", f"{d}/{k}")
                made = {p.relative_to(f"{d}/{k}"): p.read_text() for p in Path(f"{d}/{k}").rglob("*") if p.is_file()}
                here = {p.relative_to(folder): p.read_text() for p in folder.rglob("*") if p.is_file()}
                self.assertEqual(here, made, f"{k}: run brain_scaffold.py make --kind {k} --out {folder} --force")


if __name__ == "__main__":
    unittest.main()
