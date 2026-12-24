#!/usr/bin/env python3
"""Install each skill on its own and prove it still works.

A skill that points at a file in another folder works in this repo and breaks for everyone who copies
one skill into .claude/skills. This copies each skill folder, alone, to an empty directory and checks:
  - every scripts/, references/, templates/ and examples/ path its markdown names exists in the folder
  - no markdown link climbs out of the folder
  - every python3 command in a ```bash block of SKILL.md runs there as written. A command that is
    meant to flag something says so in its comment ("# exit 1: ..."). Commands that take a
    file the reader has to supply (no examples/ or templates/ path) only have to name a real script.
  - shared copies of a script match the original (see sync_shared.py)

  python3 .github/scripts/standalone_check.py            # every skill
  python3 .github/scripts/standalone_check.py brand-brain signal-engine
Exit 0 when every skill passes, 1 when one fails. Standard library only.
"""
import pathlib
import re
import shlex
import shutil
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
# These drive a toolkit folder or an app that is more than a skill; each says so in its own text.
NEEDS_MODULE = {"investor-outreach", "outreach-crm-sync", "outreach-find-prospects", "outreach-research",
                "outreach-send", "outreach-sheet", "outreach-write-and-review", "job-search-crm"}
PATH = re.compile(r"(?<![\w/.-])((?:scripts|references|templates|examples)/[\w./-]*[\w/])")
LINK = re.compile(r"\]\((\.\.?/[^)#]+)")
BLOCK = re.compile(r"```bash\n(.*?)```", re.S)


def commands(text):
    for block in BLOCK.findall(text):
        for line in block.splitlines():
            line = line.strip()
            if line.startswith("python3 "):
                cmd, _, note = line.partition(" # ")
                m = re.search(r"exit (\d)", note)
                yield cmd.strip(), int(m.group(1)) if m else 0


def check(skill):
    problems = []
    with tempfile.TemporaryDirectory() as tmp:
        home = pathlib.Path(tmp) / skill.name
        shutil.copytree(skill, home, ignore=shutil.ignore_patterns("__pycache__"))
        for md in sorted(home.rglob("*.md")):
            text = md.read_text(encoding="utf-8")
            here = md.relative_to(home)
            for p in sorted(set(PATH.findall(text))):
                if not (home / p).exists() and not (md.parent / p).exists():
                    problems.append(f"{here}: names {p}, which is not in the skill")
            for p in LINK.findall(text):
                if not (md.parent / p).resolve().is_relative_to(home.resolve()):
                    problems.append(f"{here}: links outside the skill ({p})")
        for cmd, want in commands((home / "SKILL.md").read_text(encoding="utf-8")):
            args = shlex.split(cmd)
            if not (home / args[1]).is_file():
                problems.append(f"SKILL.md: {args[1]} is not in the skill ({cmd[:70]})")
                continue
            if "examples/" not in cmd and "templates/" not in cmd:
                continue
            r = subprocess.run([sys.executable, *args[1:]], cwd=home, capture_output=True, text=True, timeout=60)
            if r.returncode != want:
                tail = (r.stderr or r.stdout).strip().splitlines()[-1:] or [""]
                problems.append(f"SKILL.md: exit {r.returncode}, expected {want}: {cmd[:90]} · {tail[0][:120]}")
    return problems


def main():
    only = set(sys.argv[1:])
    bad = n = 0
    for f in sorted(ROOT.glob("*/skills/*/SKILL.md")):
        name = f.parent.name
        if name in NEEDS_MODULE or (only and name not in only):
            continue
        n += 1
        probs = check(f.parent)
        bad += bool(probs)
        for p in probs:
            print(f"{name}: {p}")
    print(f"{n} skill(s) installed alone; {bad} with problems.")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
