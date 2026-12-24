#!/usr/bin/env python3
"""Score a company list with points you agreed on, and show where every point came from.

  score_companies.py companies.csv --model scoring-model.json --out scored.csv

The model is a JSON file (templates/scoring-model.json is a starting one):
  max      what the groups add up to
  groups   name, field, type and points:
             range     bands of [from, below, points]; null means no limit
             match     {"words|other words": points}, the best match counts; "else" for anything else
             contains  {"words|other words": points}, every match adds up, to the group's "max"
           "unknown" is what a blank earns. Keep it small and above zero.
  disqualify   rules with a field and "contains" or "not_in", and a reason
  tiers    lowest score for each tier, highest first. Under the last one is "Low".

A company that misses a rule is "DQ" with the reason. One where more than half of the groups were blank is
"Check", because its score says more about the data than about the company.
Any column can be a field: ours (industry, employee_count, revenue, country ...) or a header from your file.
Exit codes: 0 done, 2 a bad file or model. Standard library only.
"""
import argparse
import collections
import json
import re
import sys

import fields
from list_clean import merge, save


def bad(msg):
    raise ValueError(msg)


def load_model(path):
    with open(path, encoding="utf-8") as f:
        m = json.load(f)
    for k in ("name", "max", "groups", "tiers"):
        k in m or bad(f"the model has no \"{k}\"")
    top = 0
    for g in m["groups"]:
        kind = g.get("type")
        if kind == "range":
            g["bands"] or bad(f"{g['name']}: no bands")
            top += max(p for _, _, p in g["bands"])
        elif kind == "match":
            top += max([*g["points"].values(), g.get("else", 0)])
        elif kind == "contains":
            "max" in g or bad(f"{g['name']}: a contains group needs a \"max\"")
            top += g["max"]
        else:
            bad(f"{g.get('name')}: type is {kind!r}; use range, match or contains")
    top == m["max"] or bad(f"the groups add up to {top}, but max says {m['max']}")
    cuts = list(m["tiers"].values())
    cuts == sorted(cuts, reverse=True) or bad("tiers must go from the highest score to the lowest")
    cuts and cuts[0] <= m["max"] or bad("the top tier starts above max, so nobody could reach it")
    return m


def has(words, text):
    return re.search(r"\b(" + "|".join(re.escape(w.strip()) for w in words.lower().split("|")) + r")", text) is not None


def value(row, field):
    v = row.get(field)
    return v if v not in (None, "") else row.get("extra", {}).get(field, "")


def points(g, row):
    v = value(row, g["field"])
    n = fields.number(v) if g["type"] == "range" else None
    if v == "" or (g["type"] == "range" and n is None):
        return g.get("unknown", 0), True
    if g["type"] == "range":
        return next((p for lo, hi, p in g["bands"] if (lo is None or n >= lo) and (hi is None or n < hi)), 0), False
    text = str(v).lower()
    hits = [p for words, p in g["points"].items() if has(words, text)]
    if g["type"] == "match":
        return max(hits, default=g.get("else", 0)), False
    return min(sum(hits), g["max"]), False


def out_of(row, rules):
    for r in rules:
        v = str(value(row, r["field"])).lower()
        if not v:
            continue
        if "contains" in r and has("|".join(r["contains"]), v):
            return r.get("reason") or f"{r['field']} is {v}"
        if "not_in" in r and v not in [x.lower() for x in r["not_in"]]:
            return r.get("reason") or f"{r['field']} is {v}"
    return None


def score(row, m):
    total, why, blank = 0, [], 0
    for g in m["groups"]:
        p, unknown = points(g, row)
        total, blank = total + p, blank + unknown
        why.append(f"{g['name']} {p}{' (no data)' if unknown else ''}")
    dq = out_of(row, m.get("disqualify", []))
    if dq:
        tier = "DQ"
    elif blank * 2 > len(m["groups"]):
        tier = "Check"
    else:
        tier = next((t for t, cut in m["tiers"].items() if total >= cut), "Low")
    return {**row, "score": total, "tier": tier, "score_reason": dq or "; ".join(why), "scoring_model": m["name"]}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("companies")
    ap.add_argument("--model", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    try:
        m = load_model(a.model)
        rows, _, _ = fields.read_rows(a.companies, "companies")
    except (OSError, ValueError, KeyError, TypeError) as e:
        print(f"Can't score: {e}", file=sys.stderr)
        return 2
    asked = {g["field"] for g in m["groups"]} | {r["field"] for r in m.get("disqualify", [])}
    never = sorted(f for f in asked if not any(value(r, f) for r in rows))
    rows, dupes = merge(rows, "companies")
    done = sorted((score(r, m) for r in rows), key=lambda r: (r["tier"] in ("Check", "DQ"), r["tier"] == "DQ", -r["score"]))
    save(a.out, done, ["company_name", "domain", "score", "tier", "score_reason"])
    count = collections.Counter(r["tier"] for r in done)
    print(f"{len(done)} companies scored with {m['name']} (out of {m['max']}), {dupes} repeats merged. Saved in {a.out}.")
    for t in [*m["tiers"], "Low", "Check", "DQ"]:
        if count[t]:
            print(f"  {t:6} {count[t]:4}  {count[t] / len(done):4.0%}")
    if never:
        print("No company has a value for: " + ", ".join(never) + ". Those points are the same for everyone, so they rank nobody.")
    first = next(iter(m["tiers"]))
    if len(done) >= 20 and count[first] / len(done) > 0.4:
        print(f"Over 40% landed in {first}. A top tier that big doesn't tell you where to start: raise its cut or sharpen a group.")
    print("Read ten rows from each tier with the person who knows the market before anyone spends on contacts.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
