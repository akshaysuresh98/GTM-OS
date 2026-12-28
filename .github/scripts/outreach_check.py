#!/usr/bin/env python3
"""Every skill that prepares a message to someone outside the company carries the shared outreach rules.

COMPLIANCE_AND_SAFETY.md is the one original. A skill that drafts outreach needs its own copy, the script that
checks people against the never-contact list, and a section that tells the agent to use both. This fails when:
  - a skill talks about first messages, cold email, DMs or outreach and has none of that, or isn't listed below
    with the reason
  - a skill carries the rules and its SKILL.md no longer says to run the check, or to stop without the list
  - the check would run without a never-contact list

  python3 .github/scripts/outreach_check.py
Exit 0 when every skill passes, 1 when one fails. Standard library only.
"""
import json
import pathlib
import re
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
SPEAKS = re.compile(r"\bfirst (email|message)s?\b|\bcold (email|call)s?\b|\binvite notes?\b|\boutreach\b|\bDMs?\b|\bconnection (note|request)s?\b", re.I)
# Mentions outreach and writes to nobody, or leaves it to a skill that carries the rules.
EXEMPT = {
    "creator-ads-library-method": "studies published ads",
    "job-search-crm": "one person's own applications, one at a time, with its own rules in SKILL.md",
    "linkedin-campaign-retro": "reads results",
    "linkedin-voice-calibration": "writes a voice profile",
    **{s: "a step of investor-outreach, which carries the rules" for s in (
        "outreach-crm-sync", "outreach-find-prospects", "outreach-research", "outreach-send", "outreach-sheet", "outreach-write-and-review")},
}
MUST = ("## Before anyone is written to", "references/compliance-and-safety.md", "scripts/outreach_guard.py contacts", "Exit code 2 means")


def check(name, text, carries):
    if name in EXEMPT:
        return [] if not carries else [f"is listed in outreach_check.py as writing to nobody ({EXEMPT[name]}), yet carries the rules"]
    if carries:
        return [f"SKILL.md no longer says \"{m}\"" for m in MUST if m not in text]
    hit = SPEAKS.search(text)
    return [f"mentions \"{hit.group(0)}\" and carries no outreach rules. Add compliance-and-safety.md and outreach_guard.py to it in "
            ".github/shared-files.json with the section, or list it in outreach_check.py with the reason"] if hit else []


def guard_stops(script):
    with tempfile.TemporaryDirectory() as tmp:
        people = pathlib.Path(tmp) / "people.csv"
        people.write_text("email\na@one.example\n", encoding="utf-8")
        empty = pathlib.Path(tmp) / "never.csv"
        empty.write_text("email,reason\n", encoding="utf-8")
        for args in ([], ["--never", str(pathlib.Path(tmp) / "gone.csv")], ["--never", str(empty)]):
            r = subprocess.run([sys.executable, str(script), "contacts", str(people), *args], capture_output=True, text=True, timeout=30)
            if r.returncode != 2:
                return False
    return True


def main():
    shared = json.loads((ROOT / ".github" / "shared-files.json").read_text(encoding="utf-8"))
    skills = {p.parent.name: p for p in sorted(ROOT.glob("*/skills/*/SKILL.md"))}
    carrying = {s for s, files in shared["skills"].items() if "compliance-and-safety.md" in files}
    bad = 0
    for name, path in skills.items():
        probs = check(name, path.read_text(encoding="utf-8"), name in carrying)
        bad += bool(probs)
        for p in probs:
            print(f"{name}: {p}")
    for name in sorted(set(EXEMPT) - set(skills)):
        bad += 1
        print(f"{name}: listed in outreach_check.py, and there is no such skill")
    if not guard_stops(ROOT / shared["sources"]["outreach_guard.py"]):
        bad += 1
        print("outreach_guard.py ran without a usable never-contact list; it has to stop with exit code 2")
    print(f"{len(skills)} skills: {len(carrying)} carry the outreach rules, {len(EXEMPT)} mention outreach and write to nobody; {bad} with problems.")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
