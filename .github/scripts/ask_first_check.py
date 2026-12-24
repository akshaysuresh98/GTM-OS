#!/usr/bin/env python3
"""Every skill that starts work for someone asks all its opening questions and waits.

A list of questions is not enough: an agent on a fresh install tends to answer them itself and carry on.
So each skill opens with the same short rule, and carries scripts/ask_first.py, which stops while an
answer is missing. This fails when a skill, old or new, loses any of that:
  - "Start by asking" is the first section, holds a numbered list, and opens with the rule
  - the rule gives the right number of questions, and nothing in the skill says to ask only some of them
  - scripts/ask_first.py is there, stops on a blank answer file, and goes on once every answer is in
  - a skill with no questions is listed below, with the reason

  python3 .github/scripts/ask_first_check.py
Exit 0 when every skill passes, 1 when one fails. Standard library only.
"""
import json
import pathlib
import re
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
# Steps of another skill: they say whose questions come first, and check that those are answered.
STEP_OF = {"linkedin-sdr-team": "linkedin-sdr-onboard",
           **{s: "investor-outreach" for s in ("outreach-crm-sync", "outreach-find-prospects", "outreach-research",
                                               "outreach-send", "outreach-sheet", "outreach-write-and-review")}}
# Answers a question and sets nothing up.
NO_QUESTIONS = {"source-library": "a look-up: it lists sources or runs one read-only tool on a file you name"}

SKIPS = re.compile(r"only what you (can't|cannot|don't)|don't already know|ask only what|only ask what"
                   r"|over asking the user|skip (the|these|any) questions?|instead of asking|without asking (them|the user|the person)", re.I)


def section(text):
    m = re.search(r"^## Start by asking[ \t]*\n(.*?)(?=^## |\Z)", text, re.S | re.M)
    return m.group(1) if m else None


def round_trip(skill, count):
    script = skill / "scripts" / "ask_first.py"
    if not script.exists():
        return ["scripts/ask_first.py is missing: add the skill to .github/shared-files.json and run sync_shared.py"]
    out = []
    with tempfile.TemporaryDirectory() as tmp:
        def run():
            return subprocess.run([sys.executable, str(script)], cwd=tmp, capture_output=True, text=True, timeout=30)
        first = run()
        if first.returncode != 4:
            return [f"ask_first.py exits {first.returncode} with no answers; it should stop with 4"]
        f = pathlib.Path(tmp) / "gtm-answers" / f"{skill.name}.json"
        d = json.loads(f.read_text(encoding="utf-8"))
        if len(d["answers"]) != count:
            out.append(f"ask_first.py finds {len(d['answers'])} questions, SKILL.md has {count}")
        for a in d["answers"]:
            a["answer"], a["from"] = "an answer", "user"
        f.write_text(json.dumps(d), encoding="utf-8")
        if run().returncode != 0:
            out.append("ask_first.py still stops when every answer is in")
        d["answers"][-1]["answer"] = ""
        f.write_text(json.dumps(d), encoding="utf-8")
        if run().returncode != 4:
            out.append("ask_first.py goes on with the last answer missing")
    return out


def check(path):
    skill, text = path.parent, path.read_text(encoding="utf-8")
    name = skill.name
    probs = [f"tells the agent to skip questions: \"{m.group(0)}\"" for m in SKIPS.finditer(text)]
    if name in NO_QUESTIONS:
        return probs
    if name in STEP_OF:
        if STEP_OF[name] not in text or "ask_first.py" not in text:
            probs.append(f"must say that {STEP_OF[name]}'s opening questions come first, and run its ask_first.py")
        return probs
    first = re.search(r"^## (.+)$", text, re.M)
    body = section(text)
    if body is None:
        return probs + ["no \"Start by asking\" section. Add one, or list the skill in ask_first_check.py with the reason"]
    if first.group(1).strip() != "Start by asking":
        probs.append(f"\"{first.group(1)}\" comes before \"Start by asking\"")
    count = len(re.findall(r"^\d+\. ", body, re.M))
    m = re.match(r"\s*\*\*Ask first, then stop\.\*\* Send all (\d+) questions", body)
    if not m:
        probs.append("the section doesn't open with the \"Ask first, then stop.\" rule")
    elif int(m.group(1)) != count:
        probs.append(f"the rule says {m.group(1)} questions, the list has {count}")
    for must in ("end your turn", "scripts/ask_first.py", "scheduled run"):
        if must not in body:
            probs.append(f"the section no longer says \"{must}\"")
    return probs + round_trip(skill, count)


def main():
    bad = n = 0
    for p in sorted(ROOT.glob("*/skills/*/SKILL.md")):
        n += 1
        probs = check(p)
        bad += bool(probs)
        for x in probs:
            print(f"{p.parent.name}: {x}")
    print(f"{n} skills: {n - len(STEP_OF) - len(NO_QUESTIONS)} ask first, {len(STEP_OF)} are steps of one that does, "
          f"{len(NO_QUESTIONS)} asks nothing; {bad} with problems.")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
