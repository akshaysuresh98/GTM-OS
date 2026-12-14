#!/usr/bin/env python3
"""Compare attribution models side by side (standard library only).

Every model is directional. Report the range across models, and let a holdout
(a holdout test) decide before budget moves. GTM Engineering Handbook ch. 15; the model
set, the tie-out rule and the Markov and Shapley method follow Ducktate's
RevOps and attribution lesson, written in our own words.

Input
  touches CSV: one row per touch (account key, channel, date)
  deals CSV:   one row per opportunity (account key, stage, amount, created date)
Rules
  - touches count only inside the lookback window before the deal was created
    (default 180 days) and on or before that date
  - rule-based models split each won deal's amount across its touches, with
    weights that sum to 1 per deal: first, last, linear, U-shaped (40/20/40),
    time decay (half-life 7 days before the deal)
  - won deals with no touches go to a "no touch" row, so every model column
    ties out to total won revenue; never add up "influenced" revenue
  - Markov: removal effect on paths from every touched account, converted or
    not (non-converters give the null paths); Shapley: channel-set values,
    exact, up to 12 channels. Both give shares of touched won revenue.

Example:
  python3 attribution.py touches.csv deals.csv --account-col company_domain \
      --channel-col channel --date-col occurred_at --won-stage closed_won
"""
import argparse, csv, datetime as dt, itertools, math, sys
from collections import defaultdict


def day(s):
    return dt.date.fromisoformat(s.strip()[:10])


def rule_weights(n, days_before, model, half_life=7.0):
    if n == 0:
        return []
    if model == "first":
        return [1.0] + [0.0] * (n - 1)
    if model == "last":
        return [0.0] * (n - 1) + [1.0]
    if model == "linear":
        return [1.0 / n] * n
    if model == "u_shaped":
        if n == 1:
            return [1.0]
        if n == 2:
            return [0.5, 0.5]
        mid = 0.2 / (n - 2)
        return [0.4] + [mid] * (n - 2) + [0.4]
    if model == "time_decay":
        raw = [0.5 ** (d / half_life) for d in days_before]
        t = sum(raw)
        return [r / t for r in raw]
    raise ValueError(model)


def solve(a, b):
    """Gaussian elimination with partial pivoting: returns x for a·x = b."""
    n = len(a)
    m = [row[:] + [b[i]] for i, row in enumerate(a)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(m[r][c]))
        if abs(m[p][c]) < 1e-12:
            raise ValueError("singular matrix")
        m[c], m[p] = m[p], m[c]
        for r in range(n):
            if r != c:
                f = m[r][c] / m[c][c]
                for k in range(c, n + 1):
                    m[r][k] -= f * m[c][k]
    return [m[i][n] / m[i][i] for i in range(n)]


def p_convert(paths, removed=None):
    """Probability of reaching conv from start in the first-order chain built
    from paths; moves into a removed channel go to null."""
    counts = defaultdict(lambda: defaultdict(float))
    for seq, conv in paths:
        states = ["start"] + seq + ["conv" if conv else "null"]
        for a, b in zip(states, states[1:]):
            counts[a]["null" if b == removed else b] += 1
    transient = [s for s in counts if s != removed]
    idx = {s: i for i, s in enumerate(transient)}
    n = len(transient)
    a = [[0.0] * n for _ in range(n)]
    r = [0.0] * n
    for s in transient:
        tot = sum(counts[s].values())
        a[idx[s]][idx[s]] += 1.0
        for t, c in counts[s].items():
            if t == "conv":
                r[idx[s]] += c / tot
            elif t in idx:
                a[idx[s]][idx[t]] -= c / tot
    return solve(a, r)[idx["start"]]


def markov_shares(paths, channels):
    base = p_convert(paths)
    if base <= 0:
        return {c: 0.0 for c in channels}
    eff = {c: max(0.0, 1 - p_convert(paths, c) / base) for c in channels}
    tot = sum(eff.values())
    return {c: (eff[c] / tot if tot else 0.0) for c in channels}


def shapley_shares(paths, channels):
    k = len(channels)
    if k > 12:
        raise ValueError("more than 12 channels: group them first, exact Shapley doubles per channel")
    conv_sets = [frozenset(seq) for seq, conv in paths if conv]

    def v(s):
        return sum(1 for cs in conv_sets if cs <= s)

    val = {}
    for c in channels:
        others = [x for x in channels if x != c]
        tot = 0.0
        for size in range(len(others) + 1):
            w = math.factorial(size) * math.factorial(k - size - 1) / math.factorial(k)
            for sub in itertools.combinations(others, size):
                s = frozenset(sub)
                tot += w * (v(s | {c}) - v(s))
        val[c] = tot
    t = sum(val.values())
    return {c: (val[c] / t if t else 0.0) for c in channels}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("touches"); ap.add_argument("deals")
    ap.add_argument("--account-col", default="account_id")
    ap.add_argument("--channel-col", default="channel")
    ap.add_argument("--date-col", default="touch_date")
    ap.add_argument("--stage-col", default="stage")
    ap.add_argument("--amount-col", default="amount")
    ap.add_argument("--created-col", default="created_at")
    ap.add_argument("--won-stage", default="closed_won")
    ap.add_argument("--lookback", type=int, default=180)
    ap.add_argument("--half-life", type=float, default=7.0)
    a = ap.parse_args()

    touches = defaultdict(list)
    with open(a.touches, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            ch = (r.get(a.channel_col) or "").strip().lower()
            if ch and r.get(a.account_col):
                touches[r[a.account_col].strip().lower()].append((day(r[a.date_col]), ch))
    deals = []
    with open(a.deals, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            deals.append((r[a.account_col].strip().lower(), r[a.stage_col].strip(),
                          float(r[a.amount_col] or 0), day(r[a.created_col])))

    models = ["first", "last", "linear", "u_shaped", "time_decay"]
    credit = {m: defaultdict(float) for m in models + ["markov", "shapley"]}
    won_total, touched_won = 0.0, 0.0
    won_accounts = {}
    for acct, stage, amount, created in deals:
        if stage != a.won_stage:
            continue
        won_total += amount
        won_accounts[acct] = created
        tl = sorted((d, c) for d, c in touches.get(acct, [])
                    if 0 <= (created - d).days <= a.lookback)
        if not tl:
            for m in models:
                credit[m]["(no touch)"] += amount
            continue
        touched_won += amount
        days_before = [(created - d).days for d, _ in tl]
        for m in models:
            for (d, c), w in zip(tl, rule_weights(len(tl), days_before, m, a.half_life)):
                credit[m][c] += w * amount

    # journeys for Markov and Shapley: every touched account, converted or not
    paths = []
    for acct, tl in touches.items():
        cut = won_accounts.get(acct)
        seq = [c for d, c in sorted(tl) if cut is None or 0 <= (cut - d).days <= a.lookback]
        if seq:
            paths.append((seq, acct in won_accounts))
    channels = sorted({c for seq, _ in paths for c in seq})
    if not any(conv for _, conv in paths):
        print("no converted journeys: Markov and Shapley need at least one won deal with touches")
        mk = sh = {c: 0.0 for c in channels}
    else:
        mk = markov_shares(paths, channels)
        sh = shapley_shares(paths, channels)
    for c in channels:
        credit["markov"][c] = mk[c] * touched_won
        credit["shapley"][c] = sh[c] * touched_won
    models += ["markov", "shapley"]

    rows = channels + (["(no touch)"] if won_total > touched_won else [])
    print(f"Won revenue {won_total:,.0f}; touched {touched_won:,.0f}; lookback {a.lookback} days; "
          f"{len(paths)} journeys ({sum(1 for _, c in paths if c)} converted)")
    print("| channel | " + " | ".join(models) + " | range of share |")
    print("|---|" + "---|" * (len(models) + 1))
    for ch in rows:
        vals = [credit[m].get(ch, 0.0) for m in models]
        if ch == "(no touch)" or not touched_won:
            rng = "n/a"
        else:
            shares = [v / touched_won for v in vals]
            rng = f"{min(shares):.0%} to {max(shares):.0%}"
        print(f"| {ch} | " + " | ".join(f"{v:,.0f}" for v in vals) + f" | {rng} |")
    totals = [sum(credit[m].values()) for m in models]
    print("| total | " + " | ".join(f"{t:,.0f}" for t in totals) + " | |")
    bad = [m for m, t in zip(models, totals) if abs(t - won_total) > 0.01 * max(1.0, won_total)
           and m not in ("markov", "shapley")]
    bad += [m for m, t in zip(models, totals) if m in ("markov", "shapley") and touched_won
            and abs(t - touched_won) > 0.01 * touched_won]
    if bad:
        print(f"tie-out failed for: {', '.join(bad)}"); sys.exit(1)
    print("Every rule-based column ties out to won revenue; Markov and Shapley tie out to touched won revenue.")
    print("Read the range, not one column. Where models disagree, run a holdout test before moving budget.")


if __name__ == "__main__":
    main()
