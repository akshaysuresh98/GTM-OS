#!/usr/bin/env python3
"""Flag writing that reads as machine-made or padded, before a person sends or publishes it.

  python3 slop_check.py draft.md
  python3 slop_check.py emails/*.txt --json
  echo "text" | python3 slop_check.py -

Flags: stock AI phrases, filler openers and closers, "not X, but Y" frames,
vague authorities ("studies show"), fake depth (", highlighting..."), curly quotes,
em dashes, jargon, long sentences, long paragraphs, exclamation marks and hedges.
Gives a score out of 100 (higher is cleaner) per file. Exit code 1 when any file
scores under --min (default 70). Standard library only. It helps people write
clearly for human readers; it is not a tool for hiding AI use from detectors.
"""
import argparse
import json
import pathlib
import re
import sys

PHRASES = ["delve", "tapestry", "testament to", "in today's fast-paced", "ever-evolving", "ever-changing",
           "unlock", "unleash", "elevate", "seamless", "seamlessly", "game-changer", "game changer",
           "revolutionize", "revolutionise", "supercharge", "cutting-edge", "next-level", "world-class",
           "best-in-class", "robust", "leverage", "synergy", "empower", "empowers", "unlocks", "elevates", "harness the power", "navigate the",
           "landscape", "realm", "embark", "journey", "paradigm", "holistic", "transformative", "pivotal",
           "crucial", "vital", "foster", "bustling", "meticulous", "comprehensive", "furthermore", "moreover",
           "additionally", "it's worth noting", "it is worth noting", "it's important to note", "dive into",
           "deep dive", "at the end of the day", "move the needle", "low-hanging fruit", "circle back",
           "serves as", "stands as", "boasts", "showcase", "showcasing", "underscore", "underscores", "garner",
           "intricate", "evolving landscape", "sets the stage", "groundbreaking", "renowned", "must-have",
           "due to the fact that", "could potentially", "might possibly", "future looks bright",
           "exciting times ahead"]
AUTHORITY = re.compile(r"\b(experts (say|agree)|studies (show|suggest)|research (shows|suggests)|many (believe|say))\b", re.I)
ING = re.compile(r",\s+(highlighting|ensuring|showcasing|underscoring|contributing to|reflecting|emphasizing|emphasising|fostering)\b", re.I)
OPENERS = [r"^i hope (this|you)", r"^hope (this|you)", r"^just (wanted|checking|following|circling)",
           r"^i wanted to reach out", r"^i'm reaching out", r"^great question", r"^certainly", r"^absolutely",
           r"^as an ai", r"^in conclusion", r"^in summary", r"^to sum up", r"^that['\u2019]?s (the|why|how|what) "]
CLOSERS = [r"let me know if you have any questions", r"don't hesitate to", r"feel free to reach out",
           r"at your earliest convenience", r"looking forward to hearing", r"happy to help"]
FRAME = re.compile(r"\b(it'?s|this is|that'?s|isn'?t|is)\s+not\s+(just\s+|only\s+|about\s+)?[^.;!?]{1,40}[,;]\s*(it'?s|but|this is)\b", re.I)
HEDGE = re.compile(r"\b(perhaps|arguably|somewhat|quite|rather|very|really|basically|essentially|actually|literally)\b", re.I)
JARGON = ["utilize", "utilise", "facilitate", "operationalize", "ideate", "actionable", "bandwidth",
          "learnings", "value-add", "best practices", "thought leadership", "mission-critical", "scalable solution"]


def sentences(text):
    return [s for s in re.split(r"(?<=[.!?])\s+", re.sub(r"\s+", " ", text)) if len(s.split()) > 2]


def check(text):
    low = text.lower()
    f = []

    def add(kind, detail, weight):
        f.append({"kind": kind, "detail": detail, "weight": weight})

    for p in PHRASES:
        n = len(re.findall(r"\b" + re.escape(p) + r"\b", low))
        if n:
            add("stock phrase", f'"{p}" x{n}', 3 * n)
    for line in [l.strip().lower() for l in text.splitlines() if l.strip()]:
        for r in OPENERS:
            if re.search(r, line):
                add("filler opener", line[:60], 4)
    for r in CLOSERS:
        if re.search(r, low):
            add("filler closer", r.replace("\\", ""), 3)
    for m in FRAME.finditer(text):
        add("not-X-but-Y frame", m.group(0)[:70], 4)
    for m in AUTHORITY.finditer(text):
        add("vague authority", m.group(0) + "; name the source or cut it", 3)
    for m in ING.finditer(text):
        add("fake depth", m.group(0).strip(", ") + "...; drop the trailing clause or give it its own sentence", 2)
    curly = sum(text.count(c) for c in "\u201c\u201d\u2018\u2019")
    if curly:
        add("curly quotes", f"{curly} found; use straight quotes", 1)
    dashes = text.count("—") + text.count(" -- ")
    if dashes:
        add("em dash", f"{dashes} found; use a full stop or comma", 2 * dashes)
    for j in JARGON:
        if j in low:
            add("jargon", j, 2)
    hedges = len(HEDGE.findall(text))
    if hedges > 2:
        add("hedges and intensifiers", f"{hedges} (perhaps, very, really...)", hedges)
    ex = text.count("!")
    if ex > 1:
        add("exclamation marks", str(ex), 2 * (ex - 1))
    ss = sentences(text)
    long_s = [s for s in ss if len(s.split()) > 25]
    if long_s:
        add("long sentences", f"{len(long_s)} over 25 words, e.g. \"{long_s[0][:60]}...\"", 2 * len(long_s))
    paras = [p for p in re.split(r"\n\s*\n", text) if p.strip()]
    long_p = [p for p in paras if len(p.split()) > 80]
    if long_p:
        add("long paragraphs", f"{len(long_p)} over 80 words", 3 * len(long_p))
    words = max(len(text.split()), 1)
    avg = sum(len(s.split()) for s in ss) / max(len(ss), 1)
    penalty = sum(x["weight"] for x in f) * 100 / max(words, 50) * 2
    score = max(0, round(100 - penalty))
    return {"score": score, "words": words, "avg_sentence_words": round(avg, 1), "findings": f}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+", help="text or markdown files, or - for stdin")
    ap.add_argument("--min", type=int, default=70, help="lowest passing score (default 70)")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    results, fail = {}, False
    for name in a.files:
        text = sys.stdin.read() if name == "-" else pathlib.Path(name).read_text(encoding="utf-8", errors="replace")
        r = check(text)
        results[name] = r
        fail |= r["score"] < a.min
    if a.json:
        print(json.dumps(results, indent=2))
    else:
        for name, r in results.items():
            print(f"# {name}: {r['score']}/100 ({r['words']} words, {r['avg_sentence_words']} words a sentence)")
            for x in sorted(r["findings"], key=lambda x: -x["weight"]):
                print(f"- {x['kind']}: {x['detail']}")
            if not r["findings"]:
                print("- Nothing flagged. Read it aloud anyway.")
            print()
    sys.exit(1 if fail else 0)


if __name__ == "__main__":
    main()
