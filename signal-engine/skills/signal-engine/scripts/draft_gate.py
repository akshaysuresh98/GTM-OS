#!/usr/bin/env python3
"""Quality gate for outbound drafts: checks, a 100-point score and a decision.

A draft goes to a person only when it is ready. The gate does the mechanical
checks itself and takes the judgement scores (from a model judge or a person)
as input, then decides: ready, rewrite, or needs a person.

  python3 draft_gate.py rubric                                  # what each point means
  python3 draft_gate.py check draft.txt --type first-email --proof context/proof.md
  python3 draft_gate.py score draft.txt --type first-email --proof context/proof.md \
      --judge '{"trigger":18,"fit":16,"voice":12,"ask":14,"proof":9}' --rewrites 0
  python3 draft_gate.py calibrate gate-vs-human.csv --threshold 80

Types: first-email, follow-up, reply, note (a LinkedIn invite note: 200 characters,
no question needed), linkedin (a LinkedIn message), post. Limits can be changed
with --max-words or --max-chars.

Exit codes for `score`: 0 ready, 1 rewrite, 2 needs a person. For `check`:
0 no blocking issue, 2 a blocking issue (unfilled placeholder, unsourced
figure, link in a first email). Standard library only. It helps people send
fewer, better messages; it sends nothing.
"""
import argparse
import csv
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import slop_check  # noqa: E402  (sibling script in this skill)

# Rubric: judged criteria come from a model judge or a person; measured ones are computed here.
RUBRIC = [
    ("trigger", 20, "judged", "Line 1 names a real, dated, sourced change at the account and what it likely means for them."),
    ("fit", 20, "judged", "The problem and offer match this account and this person's role, not the segment in general."),
    ("voice", 15, "judged", "Sounds like the sender's own best writing (context/voice.md), not like a template."),
    ("ask", 15, "judged", "One clear, low-effort question. Nothing else asked of the reader."),
    ("proof", 10, "judged", "At most one proof point, taken from the approved proof list, matched to the account."),
    ("length", 10, "measured", "Within the length limit for the message type."),
    ("clean", 10, "measured", "No stock phrases, filler, banned openers, placeholders or other flags."),
]
LIMITS = {  # words for email types, characters for LinkedIn
    "first-email": {"words": 90, "questions": 1, "links": False},
    "follow-up": {"words": 60, "questions": 1, "links": False},
    "reply": {"words": 120, "questions": 1, "links": True},
    "note": {"chars": 200, "questions": None, "links": False},
    "linkedin": {"chars": 300, "questions": 1, "links": False},
    "post": {"chars": 1300, "questions": None, "links": True},
}
BANNED = [(r"just (checking|following|bumping|circling)", "just checking in"), (r"bumping this", "bumping this"),
          (r"circling back", "circling back"), (r"touching base", "touching base"),
          (r"hope (this|you).{0,20}(well|finds)", "hope this finds you well"), (r"i saw you liked", "I saw you liked"),
          (r"noticed you (visited|viewed|looked)", "noticed you visited"), (r"saw your job post", "saw your job post"),
          (r"\bi (saw|noticed) (that )?you", "I saw / I noticed you"), (r"quick question", "quick question"), (r"as per my last", "as per my last")]
SELF_OPENER = re.compile(r"^(hi|hey|hello|dear)?\s*[\w .,'-]{0,30}[,!]?\s*(i am|i'm|my name|we are|we're|our company|at \w+ we)\b", re.I)
PLACEHOLDER = re.compile(r"\[ASK ME[^\]]*\]|\{\{[^}]+\}\}|\{[A-Za-z_][\w .-]{0,40}\}|<(first|last|company)[ _-]?name>|%[A-Z][A-Z_]{2,}%|\[(first ?name|company|name|todo|tbd|insert[^\]]*)\]", re.I)
URL = re.compile(r"https?://|www\.", re.I)
FIGURE = re.compile(r"(?<![\w.])(\$\s?\d[\d,.]*\s?[kmb]?|\d[\d,.]*\s?(%|x\b|percent|hours?|days?|weeks?|minutes?))", re.I)


def norm_fig(s):
    return re.sub(r"[\s,]", "", s.lower()).replace("percent", "%")


def in_question(body, pos):
    """True when the character at pos sits in a sentence that ends with a question mark."""
    ends = [i for i in (body.find(c, pos) for c in ".!?\n") if i != -1]
    end = min(ends) if ends else len(body)
    return end < len(body) and body[end] == "?"


def body_lines(text):
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    if lines and lines[0].lower().startswith("subject:"):
        lines = lines[1:]
    if lines and re.match(r"^(hi|hey|hello|dear)\b[^.?!]{0,30}[,!]?$", lines[0], re.I):
        lines = lines[1:]
    return lines


def check(text, kind, proof_text=None, max_words=None, max_chars=None):
    lim = dict(LIMITS[kind])
    if max_words:
        lim["words"] = max_words
    if max_chars:
        lim["chars"] = max_chars
    issues = []

    def add(code, detail, blocking=False):
        issues.append({"code": code, "detail": detail, "blocking": blocking})

    lines = body_lines(text)
    body = "\n".join(lines)
    words = len(body.split())
    chars = len(body)
    over = 0
    if "words" in lim and words > lim["words"]:
        over = (words - lim["words"]) / lim["words"]
        add("too-long", f"{words} words, limit {lim['words']}")
    if "chars" in lim and chars > lim["chars"]:
        over = (chars - lim["chars"]) / lim["chars"]
        add("too-long", f"{chars} characters, limit {lim['chars']}")
    q = body.count("?")
    if lim["questions"] is not None and q != lim["questions"]:
        add("ask", f"{q} questions; this type wants exactly {lim['questions']}")
    if not lim["links"] and URL.search(body):
        add("link", "a link in this message type; save links for replies", blocking=(kind == "first-email"))
    if PLACEHOLDER.search(text):
        add("placeholder", f"unfilled: {PLACEHOLDER.search(text).group(0)}", blocking=True)
    low = body.lower()
    for b, label in BANNED:
        if re.search(b, low):
            add("banned-phrase", f'"{label}"')
    if lines and kind in ("first-email", "linkedin", "note") and SELF_OPENER.search(lines[0]):
        add("opener", "line 1 is about the sender; open with what changed at the account")
    if proof_text is not None:
        allowed = {norm_fig(m.group(0)) for m in FIGURE.finditer(proof_text)}
        for m in FIGURE.finditer(body):
            f = norm_fig(m.group(0))
            if f in allowed:
                continue
            # a short duration inside the ask ("15 minutes next week?") is not a claim;
            # the same figure in a statement ("close in 3 days") is, and needs proof
            if re.fullmatch(r"\d{1,2}(minutes?|days?|weeks?|hours?)", f) and in_question(body, m.start()):
                continue
            add("unsourced-figure", f"{m.group(0).strip()} is not in the proof file", blocking=True)
    else:
        figs = [m.group(0).strip() for m in FIGURE.finditer(body)
                if not (re.fullmatch(r"\d{1,2}(minutes?|days?|weeks?|hours?)", norm_fig(m.group(0))) and in_question(body, m.start()))]
        if figs:
            add("figure-unchecked", f"{', '.join(figs[:3])}: no proof file given, so these figures were not checked; rerun with --proof")
    slop = slop_check.check(body)
    for x in slop["findings"]:
        if x["kind"] in ("stock phrase", "filler opener", "filler closer", "not-X-but-Y frame", "jargon", "em dash"):
            add("slop", f"{x['kind']}: {x['detail']}")
    length_pts = 10 if over <= 0 else max(0, round(10 - over * 40))
    clean_flags = sum(1 for i in issues if i["code"] in ("banned-phrase", "slop", "placeholder", "opener", "link"))
    clean_pts = max(0, 10 - 3 * clean_flags)
    return {"type": kind, "words": words, "chars": chars, "questions": q, "issues": issues,
            "blocking": any(i["blocking"] for i in issues),
            "measured": {"length": length_pts, "clean": clean_pts}, "slop_score": slop["score"]}


def score(chk, judge, threshold, rewrites, max_rewrites):
    pts, missing = {}, []
    for name, mx, how, _ in RUBRIC:
        if how == "measured":
            pts[name] = chk["measured"][name]
        elif name in judge:
            v = float(judge[name])
            if not 0 <= v <= mx:
                raise SystemExit(f"judge score for {name} must be 0 to {mx}, got {v}")
            pts[name] = v
        else:
            missing.append(name)
    if missing:
        raise SystemExit("judge scores missing for: " + ", ".join(missing) + " (see `rubric`)")
    total = round(sum(pts.values()))
    weakest = sorted(((pts[n] / mx, n) for n, mx, _, _ in RUBRIC))[:2]
    if chk["blocking"]:
        decision, why = "needs-person", "blocking issue: " + "; ".join(i["detail"] for i in chk["issues"] if i["blocking"])
    elif total >= threshold:
        decision, why = "ready", f"{total} meets the bar of {threshold}"
    elif rewrites < max_rewrites:
        decision, why = "rewrite", f"{total} under {threshold}; improve {weakest[0][1]} and {weakest[1][1]}"
    else:
        decision, why = "needs-person", f"{total} under {threshold} after {rewrites} rewrites; mark it for a person to check"
    return {"total": total, "points": pts, "decision": decision, "why": why,
            "fix": [i["detail"] for i in chk["issues"]], "rewrites_used": rewrites}


def read(p):
    return sys.stdin.read() if p == "-" else pathlib.Path(p).read_text(encoding="utf-8", errors="replace")


def cmd_rubric(a):
    for name, mx, how, desc in RUBRIC:
        print(f"{name:8} {mx:3}  ({how})  {desc}")
    print("\nThreshold 80 by default. Under it: rewrite, at most 2 times; then a person checks it.")
    print("Limits: " + ", ".join(f"{k} {v.get('words', v.get('chars'))} {'words' if 'words' in v else 'chars'}" for k, v in LIMITS.items()))


def cmd_check(a):
    r = check(read(a.file), a.type, read(a.proof) if a.proof else None, a.max_words, a.max_chars)
    if a.json:
        print(json.dumps(r, indent=2))
    else:
        print(f"# {a.file}: {a.type}, {r['words']} words, questions {r['questions']}, slop score {r['slop_score']}")
        for i in r["issues"]:
            print(f"- {'BLOCK ' if i['blocking'] else ''}{i['code']}: {i['detail']}")
        if not r["issues"]:
            print("- No issues found by the checks. A judge still scores trigger, fit, voice, ask and proof.")
    sys.exit(2 if r["blocking"] else 0)


def cmd_score(a):
    chk = check(read(a.file), a.type, read(a.proof) if a.proof else None, a.max_words, a.max_chars)
    judge = json.loads(read(a.judge[1:]) if a.judge.startswith("@") else a.judge)
    r = score(chk, judge, a.threshold, a.rewrites, a.max_rewrites)
    if a.json:
        print(json.dumps(r, indent=2))
    else:
        print(f"# {a.file}: {r['total']}/100, {r['decision']} ({r['why']})")
        print("- " + ", ".join(f"{k} {v:g}" for k, v in r["points"].items()))
        for f in r["fix"]:
            print(f"- fix: {f}")
    sys.exit({"ready": 0, "rewrite": 1, "needs-person": 2}[r["decision"]])


def cmd_calibrate(a):
    rows = list(csv.DictReader(open(a.csv, newline="", encoding="utf-8")))
    if not rows:
        raise SystemExit("no rows")
    pairs = [(float(r["gate_score"]), float(r["human_score"])) for r in rows if r.get("gate_score") and r.get("human_score")]
    n = len(pairs)
    mad = sum(abs(g - h) for g, h in pairs) / n
    agree = sum((g >= a.threshold) == (h >= a.threshold) for g, h in pairs) / n
    gate_only = sum(g >= a.threshold > h for g, h in pairs)
    human_only = sum(h >= a.threshold > g for g, h in pairs)
    best = min(range(50, 96), key=lambda t: (sum((g >= t) != (h >= a.threshold) for g, h in pairs), abs(t - a.threshold)))
    print(f"# Gate vs person on {n} drafts")
    print(f"- Average gap: {mad:.1f} points")
    print(f"- Same pass or fail at {a.threshold}: {agree:.0%}")
    print(f"- Gate passed, person would not: {gate_only}. Person passed, gate would not: {human_only}")
    print(f"- Threshold that best matches the person: {best}")
    if n < 30:
        print("- Fewer than 30 drafts: keep scoring by hand before you trust the gate alone.")
    sys.exit(0 if agree >= a.min_agree else 3)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("rubric", help="print the 100-point rubric")
    for name in ("check", "score"):
        p = sub.add_parser(name)
        p.add_argument("file", help="draft text file, or - for stdin")
        p.add_argument("--type", required=True, choices=sorted(LIMITS))
        p.add_argument("--proof", help="approved proof file; figures not in it are blocked")
        p.add_argument("--max-words", type=int)
        p.add_argument("--max-chars", type=int)
        p.add_argument("--json", action="store_true")
        if name == "score":
            p.add_argument("--judge", required=True, help='JSON scores for trigger, fit, voice, ask, proof, or @file.json')
            p.add_argument("--threshold", type=int, default=80)
            p.add_argument("--rewrites", type=int, default=0, help="rewrites already done on this draft")
            p.add_argument("--max-rewrites", type=int, default=2)
    c = sub.add_parser("calibrate", help="compare gate scores with a person's scores (columns gate_score, human_score)")
    c.add_argument("csv")
    c.add_argument("--threshold", type=int, default=80)
    c.add_argument("--min-agree", type=float, default=0.8, help="exit 3 when agreement is below this")
    a = ap.parse_args()
    {"rubric": cmd_rubric, "check": cmd_check, "score": cmd_score, "calibrate": cmd_calibrate}[a.cmd](a)


if __name__ == "__main__":
    main()
