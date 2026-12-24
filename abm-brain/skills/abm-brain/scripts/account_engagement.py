#!/usr/bin/env python3
"""Read what target accounts did with the pages and messages they got. Reads only; alerts go to
the account owner, never to the buyer.

  account_engagement.py heat --events events.csv [--today YYYY-MM-DD] [--half-life 14]
                             [--weights open=1,forward=5,calculator=3,pricing=3,reply=4,visit=1]
      events.csv: account, date, kind (open, forward, calculator, pricing, reply, visit, or any
      kind you weight). Each event counts its weight, halved every --half-life days, so a
      forward last week outweighs ten opens last quarter. Ranks accounts with what drives each
      score and lists accounts gone cold (no event in two half-lives). The weights are printed
      with the result, and a cold account goes back to signal watching, never off the list.
  account_engagement.py forwards --sent sent.csv --visits visits.csv
      sent.csv: account, person (who the page was sent to). visits.csv: account, visitor, time.
      A visitor at the account who was never sent the page means the page was passed on:
      the owner hears who is new, so the next message can go to the rest of the buying group.
      Repeat visits by the same person are not new.
  account_engagement.py signals --acted acted.csv [--min-acted 10]
      acted.csv: account, signal, acted_on (date), meeting (y/n). Meetings per signal acted on.
      A signal acted on at least --min-acted times with no meeting is marked "stop acting on it";
      fewer than that is "too few to judge".

Exit codes: 0 ok, 1 something for a person (hot accounts, forwards, a signal to stop),
2 bad input. Standard library only.
"""
import argparse, csv, datetime as dt, sys
from collections import defaultdict

DEFAULT_W = "open=1,forward=5,calculator=3,pricing=3,reply=4,visit=1"


def rows(path, need):
    with open(path, newline="", encoding="utf-8") as f:
        r = [{(k or "").strip().lower(): (v or "").strip() for k, v in x.items()} for x in csv.DictReader(f)]
    if not r or set(need) - set(r[0]):
        raise ValueError(f"{path} needs columns: {', '.join(need)}")
    return r


def day(v, who):
    try:
        return dt.date.fromisoformat(v[:10])
    except ValueError:
        raise ValueError(f"{who}: '{v}' is not a date (YYYY-MM-DD)")


def heat(a):
    w = {}
    for part in a.weights.split(","):
        k, _, v = part.partition("=")
        try:
            w[k.strip().lower()] = float(v)
        except ValueError:
            raise ValueError(f"weight '{part}' should look like kind=number")
    today = day(a.today, "--today") if a.today else dt.date.today()
    score, drivers, last = defaultdict(float), defaultdict(lambda: defaultdict(float)), {}
    for r in rows(a.events, ["account", "date", "kind"]):
        k = r["kind"].lower()
        if k not in w:
            raise ValueError(f"{r['account']}: kind '{k}' has no weight; add it with --weights")
        d = day(r["date"], r["account"])
        s = w[k] * 0.5 ** (max((today - d).days, 0) / a.half_life)
        score[r["account"]] += s
        drivers[r["account"]][k] += s
        last[r["account"]] = max(last.get(r["account"], d), d)
    print("Weights: " + ", ".join(f"{k} {v:g}" for k, v in w.items()) + f"; half-life {a.half_life:g} days")
    ranked = sorted(score, key=lambda x: -score[x])
    cold = [x for x in ranked if (today - last[x]).days > 2 * a.half_life]
    hot = [x for x in ranked if x not in cold]
    for i, acc in enumerate(hot, 1):
        top = sorted(drivers[acc].items(), key=lambda kv: -kv[1])[:3]
        print(f"  {i}. {acc}: heat {score[acc]:.1f} · driven by " + ", ".join(f"{k} {v:.1f}" for k, v in top))
    if cold:
        print("Gone cold (back to signal watching): " + ", ".join(cold))
    return 1 if hot else 0


def forwards(a):
    sent = defaultdict(set)
    for r in rows(a.sent, ["account", "person"]):
        sent[r["account"].lower()].add(r["person"].lower())
    new = defaultdict(dict)
    for r in rows(a.visits, ["account", "visitor", "time"]):
        acc, v = r["account"].lower(), r["visitor"].lower()
        if acc in sent and v not in sent[acc] and v not in new[r["account"]]:
            new[r["account"]][v] = r["time"]
    flagged = 0
    for acc, vs in sorted(new.items()):
        if vs:
            flagged += 1
            print(f"  FORWARDED {acc}: {len(vs)} new visitor(s): " + ", ".join(f"{v} (first {t})" for v, t in sorted(vs.items(), key=lambda kv: kv[1])))
    print(f"{flagged} account(s) passed the page on. Tell the owner; reach the rest of the buying group next.")
    return 1 if flagged else 0


def signals(a):
    acted, met = defaultdict(int), defaultdict(int)
    for r in rows(a.acted, ["account", "signal", "acted_on", "meeting"]):
        acted[r["signal"]] += 1
        met[r["signal"]] += 1 if r["meeting"].lower() in ("y", "yes", "1", "true") else 0
    stop = 0
    for s in sorted(acted, key=lambda s: -(met[s] / acted[s])):
        rate = met[s] / acted[s]
        verdict = "keep" if met[s] else ("stop acting on it" if acted[s] >= a.min_acted else "too few to judge")
        stop += verdict == "stop acting on it"
        print(f"  {s:34} acted {acted[s]:>3} · meetings {met[s]:>3} ({rate:.0%}) · {verdict}")
    return 1 if stop else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = ap.add_subparsers(dest="cmd", required=True)
    p = s.add_parser("heat"); p.add_argument("--events", required=True); p.add_argument("--today"); p.add_argument("--half-life", type=float, default=14); p.add_argument("--weights", default=DEFAULT_W)
    p = s.add_parser("forwards"); p.add_argument("--sent", required=True); p.add_argument("--visits", required=True)
    p = s.add_parser("signals"); p.add_argument("--acted", required=True); p.add_argument("--min-acted", type=int, default=10)
    a = ap.parse_args()
    try:
        return {"heat": heat, "forwards": forwards, "signals": signals}[a.cmd](a)
    except (OSError, ValueError) as e:
        print(f"bad input: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
