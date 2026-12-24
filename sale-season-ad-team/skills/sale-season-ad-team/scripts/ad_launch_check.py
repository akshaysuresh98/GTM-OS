#!/usr/bin/env python3
"""Check a paid social launch plan field by field before anyone publishes it.

Launch errors usually hide in one unchecked setting. This reads the plan as a CSV, one row per
ad, and lists every problem it finds. It publishes nothing; a person approves the recap and the start time.

  ad_launch_check.py --plan launch.csv --campaign-budget 300 [--naming REGEX] [--now ISO]
      launch.csv columns: campaign, ad_set, ad_name, concept, hypothesis, variable, format
      (video or static), feed_ratio, story_ratio, enhancements (on/off), multi_advertiser
      (on/off), utm, start_time, floor (the ad set's daily minimum, if the campaign shares
      one budget across ad sets).

Checks: each ad states its hypothesis; an ad set tests a single concept and a single variable;
moving and still formats sit in different ad sets; 4:5 on feed and 9:16 on stories and reels; creative enhancements
and multi-advertiser placements off; tracking parameters on every ad; names that follow your
convention (--naming); a start time that is set and not in the past (a past start time can't
be edited); ad set floors that add up to well under the campaign budget (at most 80%), each at
most two thirds of an even split.

Exit codes: 0 ready for the recap and a person's yes, 1 problems found, 2 bad input.
Standard library only.
"""
import argparse, csv, re, sys
from collections import defaultdict
from datetime import datetime, timezone


def read(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return [{(k or "").strip().lower(): (v or "").strip() for k, v in r.items()} for r in csv.DictReader(f)]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--plan", required=True)
    ap.add_argument("--campaign-budget", type=float, required=True)
    ap.add_argument("--naming")
    ap.add_argument("--now")
    a = ap.parse_args()
    try:
        rows = read(a.plan)
        if not rows or "ad_set" not in rows[0]:
            raise ValueError("launch.csv needs campaign, ad_set, ad_name, concept, hypothesis, format ...")
        now = datetime.fromisoformat(a.now) if a.now else datetime.now(timezone.utc)
        if now.tzinfo is None:
            now = now.replace(tzinfo=timezone.utc)
        naming = re.compile(a.naming) if a.naming else None
    except (OSError, ValueError, re.error) as e:
        print(f"bad input: {e}", file=sys.stderr)
        return 2
    probs = []
    sets = defaultdict(list)
    for r in rows:
        ad = r.get("ad_name") or "(no name)"
        sets[r.get("ad_set", "")].append(r)
        if not r.get("hypothesis"):
            probs.append(f"{ad}: no hypothesis; state the bet and record it first")
        if (r.get("feed_ratio") or "4:5") != "4:5":
            probs.append(f"{ad}: feed ratio {r['feed_ratio']}, use 4:5")
        if (r.get("story_ratio") or "9:16") != "9:16":
            probs.append(f"{ad}: stories and reels ratio {r['story_ratio']}, use 9:16")
        if r.get("enhancements", "").lower() != "off":
            probs.append(f"{ad}: creative enhancements must be off (crops, touch-ups, templates, text tweaks, music)")
        if r.get("multi_advertiser", "").lower() != "off":
            probs.append(f"{ad}: multi-advertiser placement must be off")
        if not r.get("utm"):
            probs.append(f"{ad}: no tracking parameters")
        if naming and not naming.fullmatch(ad):
            probs.append(f"{ad}: name doesn't follow the convention")
        st = r.get("start_time")
        if not st:
            probs.append(f"{ad}: no start time; ask, and propose midnight tomorrow in the account's time zone")
        else:
            t = datetime.fromisoformat(st)
            if t.tzinfo is None:
                t = t.replace(tzinfo=timezone.utc)
            if t < now:
                probs.append(f"{ad}: start time {st} is in the past and can't be edited once live")
    floors = []
    for name, rs in sets.items():
        if len({r.get("concept") for r in rs}) > 1:
            probs.append(f"ad set {name}: mixes concepts; one concept per ad set")
        if len({r.get("variable") for r in rs if r.get("variable")}) > 1:
            probs.append(f"ad set {name}: tests more than one variable")
        if len({(r.get("format") or "").lower() for r in rs}) > 1:
            probs.append(f"ad set {name}: videos and statics together; keep them apart")
        fl = {r.get("floor") for r in rs if r.get("floor")}
        if fl:
            floors.append((name, float(fl.pop())))
    if floors:
        total = sum(v for _, v in floors)
        split = a.campaign_budget / len(sets)
        if total > 0.8 * a.campaign_budget:
            probs.append(f"floors add up to {total:g} of a {a.campaign_budget:g} budget; keep them well under "
                         f"(80% at most): fewer ad sets, lower floors or more budget")
        for name, v in floors:
            if v > split * 2 / 3:
                probs.append(f"ad set {name}: floor {v:g} is over two thirds of an even split ({split:g})")
    for p in probs:
        print("  PROBLEM " + p)
    print(f"{len(rows)} ad(s) in {len(sets)} ad set(s); {len(probs)} problem(s)." if probs else
          f"{len(rows)} ad(s) in {len(sets)} ad set(s): ready for the recap. Publish only after a person's yes, "
          "then preview each ad per placement and log the ad IDs copied from the platform.")
    return 1 if probs else 0


if __name__ == "__main__":
    sys.exit(main())
