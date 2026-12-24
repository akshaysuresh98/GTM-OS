#!/usr/bin/env python3
"""Stop until the person has answered every opening question of this skill.

Reads the numbered questions under "## Start by asking" in the SKILL.md next to this scripts folder, and
keeps the person's answers in a small file in their project. It asks nobody and guesses nothing.

  ask_first.py                    run from the person's project folder. The first run writes
                                  gtm-answers/<skill>.json with every question and no answers.
  ask_first.py --answers FILE     keep the answers somewhere else
  ask_first.py --scheduled        a run with nobody there: reads the answers, writes nothing

Each answer has "from", which says how you got it:
  user         the person said it. "None" and "not sure" count when they said so
  confirmed    you found it, showed it to them, and they said it is right
  pick-for-me  they asked you to choose. Write what you chose, and tell them
A blank answer, a placeholder such as TBD, or any other "from" leaves the question open.

Exit codes: 0 every question is answered, 4 at least one is open (it prints which), 2 bad input.
Standard library only.
"""
import argparse
import json
import pathlib
import re
import sys

SKILL = pathlib.Path(__file__).resolve().parents[1]
HOW = {"user": "they said it", "confirmed": "they confirmed it", "pick-for-me": "they asked you to choose"}
PLACEHOLDER = re.compile(r"^\W*$|^\W*(tbd|tbc|todo|unknown|to be (confirmed|decided|filled)|assum(ed|ing|ption)|guess(ed)?)\b"
                         r"|^\s*<.*>\s*$", re.I)


def questions():
    text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    m = re.search(r"^## Start by asking[ \t]*\n(.*?)(?=^## |\Z)", text, re.S | re.M)
    out, going = [], False
    for line in (m.group(1) if m else "").splitlines():
        item = re.match(r"\d+\. +(.*)", line)
        if item:
            out.append(item.group(1).strip())
            going = True
        elif going and re.match(r"\s+\S", line):
            out[-1] += " " + line.strip()
        else:
            going = False
    return out


def is_open(a):
    text = str(a.get("answer") or "")
    return bool(PLACEHOLDER.match(text)) or a.get("from") not in HOW


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--answers", type=pathlib.Path, default=pathlib.Path("gtm-answers") / f"{SKILL.name}.json")
    ap.add_argument("--scheduled", action="store_true")
    a = ap.parse_args()
    asked = questions()
    if not asked:
        print("SKILL.md has no numbered questions under \"## Start by asking\".", file=sys.stderr)
        return 2
    saved = []
    if a.answers.exists():
        try:
            saved = json.loads(a.answers.read_text(encoding="utf-8"))["answers"]
            by_question = {" ".join(str(x["question"]).split()): x for x in saved}
        except (ValueError, KeyError, TypeError) as e:
            print(f"Can't read {a.answers} ({type(e).__name__}: {e}). Fix it; it was left as it is.", file=sys.stderr)
            return 2
    else:
        by_question = {}
    rows = [by_question.get(q) or {"question": q, "answer": "", "from": ""} for q in asked]
    gone = [x for q, x in by_question.items() if q not in asked]      # the skill dropped or reworded it: keep the answer
    if not a.scheduled and saved != rows + gone:
        a.answers.parent.mkdir(parents=True, exist_ok=True)
        a.answers.write_text(json.dumps({"skill": SKILL.name, "answers": rows + gone}, indent=2, ensure_ascii=False) + "\n",
                             encoding="utf-8")
    still = [(i, r) for i, r in enumerate(rows, 1) if is_open(r)]
    if still and a.scheduled:
        print(f"Nobody is here to answer, and {len(still)} of {len(rows)} opening questions are open. "
              "Do no work, guess nothing, and report these:")
    elif still:
        print(f"STOP. {len(still)} of {len(rows)} questions still need the person's own answer. "
              "Send them these, end your turn and wait:\n")
    if still:
        for i, r in still:
            print(f"{i}. {r['question']}")
        if not a.scheduled:
            print(f"\nDon't answer them yourself. If you think you know one, write it beside the question and ask if it's right."
                  f"\nWhen they reply, put each answer in {a.answers} with \"from\" set to user, confirmed or pick-for-me "
                  "(see --help), then run this again.")
        return 4
    print(f"All {len(rows)} questions are answered:\n")
    for i, r in enumerate(rows, 1):
        print(f"{i}. {r['question']}\n   {r['answer']}  ({HOW[r['from']]})")
    if a.scheduled:
        print("\nGo on with these.")
    else:
        print("\nDid they just give you these answers? Go on. Is someone starting this again? Show them the answers, "
              "ask what has changed, end your turn and wait.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
