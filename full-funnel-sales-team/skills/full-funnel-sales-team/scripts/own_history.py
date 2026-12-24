#!/usr/bin/env python3
"""Rate this week's or this campaign's numbers against your own history, and name the pattern.

  own_history.py rate --history past.csv --current now.csv [--targets reply_rate=0.05,...]
      Both files: one row per past week or campaign (history) or per current one (current),
      a name column and one column per metric. Known metrics: open_rate, reply_rate,
      positive_rate, accept_rate, comments, tier12_leads, notes_sent, notes_accepted, replies,
      calls. Any other numeric column is rated too.
      Each number is good (top third of your own history), average (middle) or bad (bottom).
      With fewer than 5 history rows, --targets is needed and each number is rated against it.
      Open rate and comments are hints only; replies, positive replies and calls decide.
      Then it names the shape of the problem when one metric is fine and the next one down
      is not: subject lines vs message body, reply volume vs reply quality, post reach vs
      lead quality, invite acceptance vs first-message replies, replies vs booked calls,
      and a low invite acceptance rate.

Exit codes: 0 ok, 1 a deciding number is bad, 2 bad input. Read-only. Standard library only.
"""
import argparse, csv, sys

DECIDES = {"reply_rate", "positive_rate", "calls"}
PATTERNS = [("open_rate", "reply_rate", "opens ok but replies low: subject lines land, the message body does not"),
            ("reply_rate", "positive_rate", "replies ok but few positive: the angle attracts non-buyers"),
            ("comments", "tier12_leads", "comments ok but few top-tier leads: the post reaches the wrong audience"),
            ("notes_accepted", "replies", "invites accepted but few replies: rethink the question in the opening message"),
            ("replies", "calls", "replies ok but few calls: speed up and lighten the answer and the booking step")]


def read(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return [{(k or "").strip().lower(): (v or "").strip() for k, v in r.items()} for r in csv.DictReader(f)]


def num(v):
    try:
        return float((v or "").replace("%", "").replace(",", ""))
    except ValueError:
        return None


def rate(v, hist, target):
    if target is not None:
        return "good" if v >= target else "bad" if v < 0.7 * target else "average"
    below = sum(1 for h in hist if h < v)
    pct = below / len(hist)
    return "good" if pct >= 2 / 3 else "bad" if pct < 1 / 3 else "average"


def cmd_rate(a):
    hist, cur = read(a.history), read(a.current)
    targets = {}
    for kv in filter(None, (a.targets or "").split(",")):
        k, v = kv.split("=")
        targets[k.strip()] = float(v)
    namecol = next((c for c in ("name", "week", "campaign") if c in cur[0]), None)
    metrics = [c for c in cur[0] if c != namecol and num(cur[0][c]) is not None]
    use_targets = len(hist) < 5
    if use_targets and not all(m in targets for m in metrics):
        missing = [m for m in metrics if m not in targets]
        raise ValueError(f"only {len(hist)} history rows; give --targets for {', '.join(missing)}")
    bad_decider = False
    for r in cur:
        ratings = {}
        parts = []
        for m in metrics:
            v = num(r[m])
            hv = [x for x in (num(h.get(m)) for h in hist) if x is not None]
            rt = rate(v, hv, targets.get(m) if use_targets else None)
            ratings[m] = rt
            tag = "" if m in DECIDES else " (hint)" if m in ("open_rate", "comments") else ""
            parts.append(f"{m} {r[m]} {rt}{tag}")
            bad_decider |= m in DECIDES and rt == "bad"
        print(f"{r.get(namecol, '?')}: " + " · ".join(parts))
        for first, second, msg in PATTERNS:
            if ratings.get(first) in ("good", "average") and ratings.get(second) == "bad":
                print("  pattern: " + msg)
        if ratings.get("accept_rate") == "bad":
            print("  pattern: invites rarely accepted: check the list targeting, the profile and the note")
    print("Yardstick: " + ("the team's targets (under 5 rows of history)" if use_targets else f"your own history ({len(hist)} rows)"))
    return 1 if bad_decider else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("rate")
    p.add_argument("--history", required=True)
    p.add_argument("--current", required=True)
    p.add_argument("--targets")
    a = ap.parse_args()
    try:
        return cmd_rate(a)
    except (OSError, ValueError, KeyError, IndexError, ZeroDivisionError) as e:
        print(f"bad input: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
