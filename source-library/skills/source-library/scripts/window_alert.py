#!/usr/bin/env python3
"""Rolling-window signal alerts with dedupe and cooldown (standard library only).

Counts distinct visits (visitor + UTC day, so refreshes don't count twice) per
account in a rolling N-day window, after dropping repeated event ids, and
alerts when the count first reaches the threshold. Each account alerts at most
once per window (cooldown), so later events in the same burst stay quiet.

Why rolling, not calendar weeks: visits on Thursday, Friday and the next
Monday split 2 and 1 across two calendar weeks and never reach 3; a rolling
7-day window sees all 3 on Monday. GTM Engineering Handbook ch. 5 (signal pipeline, alert
budget); window, visit and cooldown rules from Ducktate's signal pipelines
lesson, in our own words.

Input CSV columns (names configurable): event_id, account, visitor_id, ts
(ISO date or datetime, UTC). Rows can arrive out of order and repeated.

Example:
  python3 window_alert.py visits.csv --threshold 3 --window 7 [--targets targets.txt] [--compare-calendar]
"""
import argparse, csv, datetime as dt
from collections import defaultdict


def when(s):
    s = s.strip().replace("Z", "+00:00")
    t = dt.datetime.fromisoformat(s) if "T" in s or " " in s else dt.datetime.fromisoformat(s + "T00:00:00+00:00")
    return t if t.tzinfo else t.replace(tzinfo=dt.timezone.utc)


def load(path, cols):
    seen, rows, dups = set(), [], 0
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            eid = r[cols["id"]].strip()
            if eid in seen:
                dups += 1
                continue
            seen.add(eid)
            rows.append((when(r[cols["ts"]]), r[cols["account"]].strip().lower(), r[cols["visitor"]].strip()))
    rows.sort()
    return rows, dups


def rolling_alerts(rows, threshold, window, targets=None):
    visits = defaultdict(set)          # account -> {(visitor, date)}
    last_alert = {}
    out = []
    for t, acct, visitor in rows:
        if targets is not None and acct not in targets:
            continue                   # filter to target accounts before counting
        visits[acct].add((visitor, t.date()))
        start = t.date() - dt.timedelta(days=window - 1)
        n = sum(1 for _, d in visits[acct] if start <= d <= t.date())
        prev = last_alert.get(acct)
        if n >= threshold and (prev is None or (t.date() - prev).days >= window):
            last_alert[acct] = t.date()
            out.append((t.date(), acct, n))
    return out


def calendar_alerts(rows, threshold, targets=None):
    weeks = defaultdict(set)
    fired = set()
    out = []
    for t, acct, visitor in rows:
        if targets is not None and acct not in targets:
            continue
        wk = t.date().isocalendar()[:2]
        weeks[(acct, wk)].add((visitor, t.date()))
        if len(weeks[(acct, wk)]) >= threshold and (acct, wk) not in fired:
            fired.add((acct, wk))
            out.append((t.date(), acct, len(weeks[(acct, wk)])))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("events")
    ap.add_argument("--threshold", type=int, default=3)
    ap.add_argument("--window", type=int, default=7)
    ap.add_argument("--targets", help="file with one target account domain per line")
    ap.add_argument("--id-col", default="event_id"); ap.add_argument("--account-col", default="account")
    ap.add_argument("--visitor-col", default="visitor_id"); ap.add_argument("--ts-col", default="ts")
    ap.add_argument("--compare-calendar", action="store_true", help="also show what calendar weeks would fire")
    a = ap.parse_args()
    cols = {"id": a.id_col, "account": a.account_col, "visitor": a.visitor_col, "ts": a.ts_col}
    rows, dups = load(a.events, cols)
    targets = None
    if a.targets:
        with open(a.targets, encoding="utf-8") as f:
            targets = {l.strip().lower() for l in f if l.strip()}
    alerts = rolling_alerts(rows, a.threshold, a.window, targets)
    print(f"{len(rows)} events after dropping {dups} repeated ids; threshold {a.threshold} visits in a rolling {a.window}-day window; one alert per account per window")
    for d, acct, n in alerts:
        print(f"ALERT {d} {acct}: {n} visits in the last {a.window} days")
    print(f"{len(alerts)} alert(s)")
    if a.compare_calendar:
        cal = calendar_alerts(rows, a.threshold, targets)
        missed = sorted({x[1] for x in alerts} - {x[1] for x in cal})
        print(f"calendar weeks would fire {len(cal)} alert(s); missed by calendar weeks: {', '.join(missed) or 'none'}")


if __name__ == "__main__":
    main()
