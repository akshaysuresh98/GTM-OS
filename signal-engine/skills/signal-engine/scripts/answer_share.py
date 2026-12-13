#!/usr/bin/env python3
"""AI answer share: how often AI assistants name you, and who they name instead.

AI answers change from run to run, so ask each buyer question in several fresh
chats and count across them. This script makes the run sheet and turns it into
a weekly report. It never opens an AI app itself: a person, or an agent the
owner has allowed to use the app, fills in the sheet.

  python3 answer_share.py template questions.txt --runs 3 --engines chatgpt,perplexity --out runs.csv
  python3 answer_share.py report runs.csv --us "Tallowmere" --aliases "tallowmere.example" \
      --competitors "Kestrel Spend,Arbolt" --previous last-week.csv --out report.md

Run sheet columns: question, engine, run, named (companies in the order the
answer names them, separated by ;), sources (links shown, separated by ;),
wrong_about_us (a claim about you that your offer or proof files contradict).

A question is flagged when a competitor is named in at least --min-runs runs
and in more runs than you. The report gives counts and changes only: it does
not guess why an engine named someone. Exit 3 with --fail-on-flag when any
question is flagged. Standard library only.
"""
import argparse
import collections
import csv
import json
import pathlib
import sys

COLS = ["question", "engine", "run", "named", "sources", "wrong_about_us"]


def split(s):
    return [x.strip() for x in (s or "").split(";") if x.strip()]


def load(path):
    rows = list(csv.DictReader(open(path, newline="", encoding="utf-8")))
    missing = [c for c in ("question", "run", "named") if rows and c not in rows[0]]
    if missing:
        raise SystemExit(f"{path}: missing columns {', '.join(missing)}")
    return rows


def matches(name, names):
    n = name.lower()
    return any(a.lower() == n or a.lower() in n for a in names)


def analyse(rows, us, competitors, min_runs):
    by_q = collections.OrderedDict()
    for r in rows:
        key = (r["question"].strip(), (r.get("engine") or "any").strip())
        by_q.setdefault(key, []).append(r)
    out = []
    for (q, eng), rs in by_q.items():
        filled = [r for r in rs if (r.get("named") or "").strip() or (r.get("sources") or "").strip()]
        runs = len(filled)
        us_runs, comp_runs, first = 0, collections.Counter(), collections.Counter()
        others = collections.Counter()
        sources, wrong = [], []
        for r in filled:
            named = split(r.get("named"))
            if any(matches(n, us) for n in named):
                us_runs += 1
            seen = set()
            for n in named:
                if matches(n, us):
                    continue
                label = next((c for c in competitors if matches(n, [c])), None)
                if label and label not in seen:
                    comp_runs[label] += 1
                    seen.add(label)
                elif not label:
                    others[n] += 1
            if named:
                first[named[0]] += 1
            sources += split(r.get("sources"))
            if (r.get("wrong_about_us") or "").strip():
                wrong.append(r["wrong_about_us"].strip())
        top = comp_runs.most_common(1)
        flagged = bool(top and top[0][1] >= min_runs and top[0][1] > us_runs)
        out.append({"question": q, "engine": eng, "runs": runs, "runs_naming_us": us_runs,
                    "competitors": dict(comp_runs.most_common()), "named_first": first.most_common(1)[0][0] if first else "",
                    "new_names": [n for n, c in others.most_common(3)], "flagged": flagged,
                    "sources": sorted(set(sources))[:5], "wrong_about_us": wrong, "empty_runs": len(rs) - runs})
    return out


def render(res, prev, us_label):
    pmap = {(p["question"], p["engine"]): p for p in prev} if prev else {}
    lines = [f"# AI answer share for {us_label}", ""]
    total_runs = sum(r["runs"] for r in res)
    named = sum(r["runs_naming_us"] for r in res)
    flagged = [r for r in res if r["flagged"]]
    lines.append(f"{len(res)} questions, {total_runs} runs. Named in {named} runs ({named / max(total_runs, 1):.0%}). {len(flagged)} flagged.")
    empty = sum(r["empty_runs"] for r in res)
    if empty:
        lines.append(f"{empty} run{'s are' if empty != 1 else ' is'} still empty on the sheet and left out.")
    lines += ["", "| Question | Engine | Runs naming us | Competitors named (runs) | Flagged |", "|---|---|---|---|---|"]
    for r in sorted(res, key=lambda r: (not r["flagged"], r["runs_naming_us"])):
        comps = ", ".join(f"{k} ({v})" for k, v in r["competitors"].items()) or "none"
        lines.append(f"| {r['question']} | {r['engine']} | {r['runs_naming_us']} of {r['runs']} | {comps} | {'yes' if r['flagged'] else ''} |")
    if flagged:
        lines += ["", "## Flagged questions", ""]
        for r in flagged:
            src = "; ".join(r["sources"]) or "no sources shown"
            lines.append(f"- **{r['question']}** ({r['engine']}): named first: {r['named_first'] or 'n/a'}. Sources shown: {src}")
    if pmap:
        lines += ["", "## Changes since last report", ""]
        changes = []
        for r in res:
            p = pmap.get((r["question"], r["engine"]))
            if not p:
                changes.append(f"- New question: {r['question']}")
                continue
            if r["flagged"] != p["flagged"]:
                changes.append(f"- {r['question']}: {'now flagged' if r['flagged'] else 'no longer flagged'}")
            if r["runs_naming_us"] != p["runs_naming_us"]:
                changes.append(f"- {r['question']}: named us in {p['runs_naming_us']} runs, now {r['runs_naming_us']}")
            for c in set(r["competitors"]) - set(p["competitors"]):
                changes.append(f"- {r['question']}: {c} appears for the first time")
        lines += changes or ["- No changes."]
    wrong = [(r["question"], w) for r in res for w in r["wrong_about_us"]]
    if wrong:
        lines += ["", "## Wrong about us", "", "Check each against the offer and proof files before acting on it.", ""]
        lines += [f'- {q}: "{w}"' for q, w in wrong]
    new = sorted({n for r in res for n in r["new_names"]})
    if new:
        lines += ["", "## Other companies named", "", "Not on the competitor list. Add any that are real competitors: " + ", ".join(new)]
    return "\n".join(lines) + "\n"


def cmd_template(a):
    qs = [l.strip() for l in pathlib.Path(a.questions).read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")]
    engines = [e.strip() for e in a.engines.split(",") if e.strip()]
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(COLS)
        for q in qs:
            for e in engines:
                for i in range(1, a.runs + 1):
                    w.writerow([q, e, i, "", "", ""])
    print(f"Wrote {a.out}: {len(qs)} questions x {len(engines)} engines x {a.runs} runs. Use a fresh chat for every run.")


def cmd_report(a):
    us = [a.us] + [x.strip() for x in (a.aliases or "").split(",") if x.strip()]
    comps = [x.strip() for x in (a.competitors or "").split(",") if x.strip()]
    if a.competitors_file:
        comps += [l.strip() for l in pathlib.Path(a.competitors_file).read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")]
    res = analyse(load(a.runs_csv), us, comps, a.min_runs)
    prev = analyse(load(a.previous), us, comps, a.min_runs) if a.previous else None
    text = render(res, prev, a.us)
    if a.out:
        pathlib.Path(a.out).write_text(text, encoding="utf-8")
        print(f"Wrote {a.out}")
    if a.json:
        print(json.dumps(res, indent=2))
    elif not a.out:
        print(text)
    flagged = sum(r["flagged"] for r in res)
    print(f"{flagged} of {len(res)} questions flagged.")
    sys.exit(3 if a.fail_on_flag and flagged else 0)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    t = sub.add_parser("template", help="write an empty run sheet")
    t.add_argument("questions", help="text file, one buyer question per line")
    t.add_argument("--runs", type=int, default=3)
    t.add_argument("--engines", default="chatgpt")
    t.add_argument("--out", required=True)
    r = sub.add_parser("report", help="count, flag and compare")
    r.add_argument("runs_csv")
    r.add_argument("--us", required=True, help="your company name as answers write it")
    r.add_argument("--aliases", help="other names or domains for you, comma separated")
    r.add_argument("--competitors", help="comma separated")
    r.add_argument("--competitors-file", help="one competitor per line")
    r.add_argument("--min-runs", type=int, default=2)
    r.add_argument("--previous", help="last report's run sheet, for changes")
    r.add_argument("--out")
    r.add_argument("--json", action="store_true")
    r.add_argument("--fail-on-flag", action="store_true")
    a = ap.parse_args()
    {"template": cmd_template, "report": cmd_report}[a.cmd](a)


if __name__ == "__main__":
    main()
