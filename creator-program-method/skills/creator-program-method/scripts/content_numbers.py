#!/usr/bin/env python3
"""Numbers for short videos and LinkedIn posts: outliers worth copying, cut/keep/scale on your own
history, and a test plan that can actually be read.

  content_numbers.py outliers --items items.csv [--x 5] [--days 90] [--min-accounts 3] [--today YYYY-MM-DD]
      items.csv columns: link, account, followers, usual, metric, posted, format
      (usual: the account's typical views or comments; leave blank to compare with followers).
      An outlier gets at least --x times the account's usual (or its followers). Only posts from
      the last --days days count. A format is worth testing once --min-accounts different
      accounts hit with it; one viral post is luck. Small accounts prove the format.
  content_numbers.py calls --items posts.csv [--rounds 2]
      posts.csv columns: item, format, hook, creator, age_days, views, result, round
      (result: booked calls, sales or installs; blank if you don't track one). Compares only
      items read at the same age, ranks them on your own history in thirds (result first, views
      second) and proposes scale (top third), keep (middle, or top on views only) or cut (bottom
      third after --rounds rounds).
  content_numbers.py angles --quotes quotes.csv [--min-sources 2]
      quotes.csv columns: quote, who, source_type, link, date, type, theme. Groups buyers' exact
      words by theme; only themes that --min-sources unrelated sources raise are worth testing
      (another person or another kind of source); themes heard once wait.
      A quote with no link doesn't count.
  content_numbers.py matrix --plan plan.csv [--accounts accounts.csv] [--min-creators 2] [--warmup 7]
      plan.csv columns: creator, format, hook, post_date, account.
      accounts.csv columns: account, new (y/n), warmup_start. Checks each hook runs on at least
      --min-creators creators (one creator's result says little about the hook), each row has its fields,
      and no new account posts before its --warmup days are up.

Exit codes: 0 ok, 1 something flagged (matrix problems; outliers, calls and angles never flag), 2 bad input.
It proposes only: a person decides what to cut, keep or scale. Standard library only.
"""
import argparse, csv, sys
from collections import defaultdict
from datetime import date, timedelta


def read(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return [{(k or "").strip().lower(): (v or "").strip() for k, v in r.items()} for r in csv.DictReader(f)]


def f(v, default=None):
    v = (v or "").replace(",", "").strip()
    if v == "":
        return default
    return float(v)


def cmd_outliers(a):
    rows = read(a.items)
    today = date.fromisoformat(a.today) if a.today else date.today()
    hits = defaultdict(list)
    seen = 0
    for r in rows:
        posted = date.fromisoformat(r["posted"][:10])
        if today - posted > timedelta(days=a.days):
            continue
        seen += 1
        base = f(r.get("usual")) or f(r.get("followers"))
        m = f(r.get("metric"), 0)
        if base and m >= a.x * base:
            hits[r.get("format") or "other"].append((m / base, r))
    print(f"Read {seen} post(s) from the last {a.days} days.")
    test, watch = [], []
    for fmt, hs in hits.items():
        accounts = {h[1]["account"] for h in hs}
        best = max(hs, key=lambda h: h[0])
        line = (f"{fmt}: {len(accounts)} account(s), best {best[1]['link']} at {best[0]:.1f}x "
                f"({best[1]['metric']} on {best[1].get('usual') or best[1].get('followers')})")
        (test if len(accounts) >= a.min_accounts else watch).append(line)
    print("Formats to test:" if test else "Formats to test: none yet")
    for t in test:
        print("  " + t)
    for w in watch:
        print("  watching " + w)
    print("Facts only; why a post works is the breakdown step's job.")
    return 0


def cmd_calls(a):
    rows = read(a.items)
    ages = defaultdict(list)
    for r in rows:
        ages[r.get("age_days", "")].append(r)
    for age, rs in sorted(ages.items()):
        tracked = any(r.get("result") for r in rs)
        key = (lambda r: (f(r.get("result"), 0), f(r.get("views"), 0))) if tracked else (lambda r: f(r.get("views"), 0))
        rs = sorted(rs, key=key, reverse=True)
        n = len(rs)
        views_sorted = sorted((f(r.get("views"), 0) for r in rs), reverse=True)
        top_views = views_sorted[max(0, n // 3 - 1)] if n >= 3 else views_sorted[0]
        print(f"Read at {age} days ({n} item(s); ranked on {'result, then views' if tracked else 'views'}):")
        if n < 3:
            print("  fewer than 3 items at this age: keep posting before calling anything")
            continue
        for i, r in enumerate(rs):
            third = 0 if i < n / 3 else 1 if i < 2 * n / 3 else 2
            rnd = f(r.get("round"), 1)
            if third == 0:
                call = "SCALE: more creators and hooks on this format"
            elif third == 2 and rnd >= a.rounds:
                call = f"CUT: bottom third after {rnd:g} rounds"
            elif third == 2:
                call = f"KEEP for one more round (round {rnd:g} of {a.rounds})"
            else:
                call = "KEEP: one more round with new hooks"
            if third != 0 and f(r.get("views"), 0) >= top_views and tracked:
                call = "KEEP: top on views only, the result decides a scale"
            print(f"  {call:55} {r['item']} · {r.get('format')} · hook {r.get('hook')} · {r.get('creator')}")
    print("Proposed only: a person makes every cut and scale call; compare hooks over several creators and creators over several hooks.")
    return 0


def cmd_angles(a):
    rows = read(a.quotes)
    themes = defaultdict(list)
    unlinked = 0
    for r in rows:
        if not r.get("link"):
            unlinked += 1
            continue
        themes[(r.get("theme") or "untagged").lower()].append(r)
    cands, parked = [], []
    for theme, qs in themes.items():
        people = {q.get("who", "").lower() for q in qs}
        kinds = {q.get("source_type", "").lower() for q in qs}
        indep = max(len(people), len(kinds))
        best = max(qs, key=lambda q: len(q.get("quote", "")))
        line = f'{theme}: {indep} independent source(s), {len(qs)} quote(s); e.g. "{best.get("quote", "")[:90]}" ({best.get("type", "")})'
        (cands if indep >= a.min_sources else parked).append((indep, line))
    print("Angle candidates:" if cands else "Angle candidates: none yet")
    for _, line in sorted(cands, reverse=True):
        print("  " + line)
    for _, line in sorted(parked, reverse=True):
        print("  parked " + line)
    if unlinked:
        print(f"{unlinked} quote(s) without a link were left out.")
    print("Count by hand before briefing: a keyword can match for an unrelated reason.")
    return 0


def cmd_matrix(a):
    plan = read(a.plan)
    probs = []
    hook_creators = defaultdict(set)
    for i, r in enumerate(plan, 1):
        for k in ("creator", "format", "hook", "post_date", "account"):
            if not r.get(k):
                probs.append(f"row {i}: {k} is missing")
        hook_creators[(r.get("format"), r.get("hook"))].add(r.get("creator"))
    for (fmt, hook), cs in hook_creators.items():
        if len(cs) < a.min_creators:
            probs.append(f"hook {hook} on {fmt} runs on {len(cs)} creator(s); give it {a.min_creators} so it isn't judged on one person")
    if a.accounts:
        acc = {r["account"]: r for r in read(a.accounts)}
        for i, r in enumerate(plan, 1):
            ac = acc.get(r.get("account"))
            if ac and ac.get("new", "").lower().startswith("y"):
                start = ac.get("warmup_start")
                if not start:
                    probs.append(f"row {i}: {r['account']} is new with no warm-up start date")
                elif date.fromisoformat(r["post_date"][:10]) < date.fromisoformat(start[:10]) + timedelta(days=a.warmup):
                    probs.append(f"row {i}: {r['account']} posts on {r['post_date']}, before its {a.warmup}-day warm-up ends")
    for p in probs:
        print("  PROBLEM " + p)
    print(f"{len(plan)} planned post(s); {len(probs)} problem(s)." if probs else
          f"{len(plan)} planned post(s): one variable per post, every hook on {a.min_creators}+ creators, warm-ups respected.")
    return 1 if probs else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("outliers")
    p.add_argument("--items", required=True)
    p.add_argument("--x", type=float, default=5)
    p.add_argument("--days", type=int, default=90)
    p.add_argument("--min-accounts", type=int, default=3)
    p.add_argument("--today")
    p = sp.add_parser("calls")
    p.add_argument("--items", required=True)
    p.add_argument("--rounds", type=int, default=2)
    p = sp.add_parser("angles")
    p.add_argument("--quotes", required=True)
    p.add_argument("--min-sources", type=int, default=2)
    p = sp.add_parser("matrix")
    p.add_argument("--plan", required=True)
    p.add_argument("--accounts")
    p.add_argument("--min-creators", type=int, default=2)
    p.add_argument("--warmup", type=int, default=7)
    a = ap.parse_args()
    try:
        return {"outliers": cmd_outliers, "calls": cmd_calls, "angles": cmd_angles, "matrix": cmd_matrix}[a.cmd](a)
    except (OSError, ValueError, KeyError) as e:
        print(f"bad input: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
