#!/usr/bin/env python3
"""Check the merged GTM source library (sources.csv).

Usage:
  source_check.py [--file sources.csv] validate
      required columns, allowed values, ISO dates, and no duplicate source names
      or URLs (compared after dropping scheme, www, query and trailing slash).
      Exit 1 when anything is wrong.
  source_check.py [--file sources.csv] due [--today YYYY-MM-DD] [--every 90]
      sources not checked in the last N days (core and high every 30 days).
      Exit 3 when any are due, 0 when none are.
  source_check.py [--file sources.csv] list [--stage S] [--kind K] [--priority P]
      print matching sources, core and high first.

A listing here is not proof that a claim is true. It says where to look and how
far to trust it. The field guide (kind framework, priority core) stays the frame:
every other source slots into one of its five stages.
Standard library only.
"""
import argparse, csv, datetime as dt, os, re, sys

COLS = ["source", "url", "kind", "best_use", "stage", "priority", "licence",
        "vendor_tie", "last_checked", "status", "notes"]
KINDS = {"directory", "playbooks", "repository", "operator", "official-docs",
         "framework", "course", "case-study"}
STAGES = {"1", "2", "3", "4", "5", "learning"}
PRIORITIES = {"core", "high", "medium", "low"}
STATUSES = {"ok", "unverified", "changed", "gone"}
RANK = {"core": 0, "high": 1, "medium": 2, "low": 3}
DEFAULT_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sources.csv")


def norm_url(u):
    u = u.strip().lower()
    u = re.sub(r"^https?://", "", u)
    u = re.sub(r"^www\.", "", u)
    u = re.split(r"[?#]", u)[0]
    return u.rstrip("/")


def load(path):
    with open(path, newline="", encoding="utf-8") as f:
        rd = csv.DictReader(f)
        return rd.fieldnames or [], list(rd)


def validate(head, rows):
    errs = []
    missing = [c for c in COLS if c not in head]
    if missing:
        return [f"missing columns: {', '.join(missing)}"]
    names, urls = {}, {}
    for i, r in enumerate(rows, start=2):
        tag = f"line {i} ({r['source'] or 'no name'})"
        if not r["source"].strip():
            errs.append(f"{tag}: no source name")
        key = r["source"].strip().lower()
        if key in names:
            errs.append(f"{tag}: duplicate name of line {names[key]}")
        names.setdefault(key, i)
        u = r["url"].strip()
        if u:
            if not u.startswith("https://"):
                errs.append(f"{tag}: url must start with https://")
            n = norm_url(u)
            if n in urls:
                errs.append(f"{tag}: duplicate url of line {urls[n]}")
            urls.setdefault(n, i)
        elif not r["notes"].strip():
            errs.append(f"{tag}: no url, so notes must say where it is")
        if r["kind"] not in KINDS:
            errs.append(f"{tag}: kind '{r['kind']}' not in {sorted(KINDS)}")
        st = [s for s in r["stage"].split(";") if s]
        if not st or any(s not in STAGES for s in st):
            errs.append(f"{tag}: stage '{r['stage']}' must be 1-5 or learning, ';' separated")
        if r["priority"] not in PRIORITIES:
            errs.append(f"{tag}: priority '{r['priority']}' not in {sorted(PRIORITIES)}")
        if r["status"] not in STATUSES:
            errs.append(f"{tag}: status '{r['status']}' not in {sorted(STATUSES)}")
        try:
            dt.date.fromisoformat(r["last_checked"])
        except ValueError:
            errs.append(f"{tag}: last_checked '{r['last_checked']}' is not YYYY-MM-DD")
        if not r["licence"].strip():
            errs.append(f"{tag}: licence is blank (write 'not stated' if unknown)")
    if not any(r["priority"] == "core" and r["kind"] == "framework" for r in rows):
        errs.append("no core framework row: the field guide must stay in the library")
    return errs


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--file", default=DEFAULT_FILE)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("validate")
    d = sub.add_parser("due")
    d.add_argument("--today", default=dt.date.today().isoformat())
    d.add_argument("--every", type=int, default=90)
    ls = sub.add_parser("list")
    ls.add_argument("--stage"); ls.add_argument("--kind"); ls.add_argument("--priority")
    a = ap.parse_args()

    head, rows = load(a.file)
    errs = validate(head, rows)
    if a.cmd == "validate":
        if errs:
            print("\n".join(errs)); print(f"{len(errs)} problem(s)"); sys.exit(1)
        print(f"{len(rows)} sources, library ok"); return
    if errs:
        print("library has problems; run validate first"); sys.exit(1)

    if a.cmd == "due":
        today = dt.date.fromisoformat(a.today)
        due = []
        for r in rows:
            if r["status"] == "gone":
                continue
            every = 30 if r["priority"] in ("core", "high") else a.every
            age = (today - dt.date.fromisoformat(r["last_checked"])).days
            if age >= every or r["status"] in ("unverified", "changed"):
                due.append((RANK[r["priority"]], r["source"], age, r["status"]))
        for _, s, age, st in sorted(due):
            print(f"{s}: last checked {age} days ago, status {st}")
        print(f"{len(due)} due")
        sys.exit(3 if due else 0)

    if a.cmd == "list":
        out = [r for r in rows
               if (not a.stage or a.stage in r["stage"].split(";"))
               and (not a.kind or r["kind"] == a.kind)
               and (not a.priority or r["priority"] == a.priority)]
        for r in sorted(out, key=lambda r: (RANK[r["priority"]], r["source"].lower())):
            print(f"[{r['priority']}] {r['source']} | {r['kind']} | {r['best_use']} | {r['url'] or r['notes']}")
        print(f"{len(out)} sources")


if __name__ == "__main__":
    main()
