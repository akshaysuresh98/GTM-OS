#!/usr/bin/env python3
"""Sort places that list companies (registers, member lists, award lists) into use, check first and drop.

A source is only worth copying from when it's fresh, when most of the companies on it fit, and when you're
allowed to use it. This reads what you found out about each one and never fills in a blank for you.

  lead_sources.py rate sources.csv [--min-fit 0.5] [--max-age 365] [--today YYYY-MM-DD]
      sources.csv columns: source, link, kind (register, members, awards, events, marketplace, money, open-data,
      content), shows (what being on it tells you), last_updated (YYYY-MM-DD, from the page itself), looked_at
      (how many companies you opened, at least 20), fit (how many of those fit), access (open, signup, paid),
      may_use (yes or no: do its terms let you copy from it for this?).

Exit codes: 0 every source can be used, 1 at least one has to be checked or dropped, 2 bad input.
Standard library only. It opens nothing and contacts nobody.
"""
import argparse, csv, sys
from datetime import date

NEED = ["source", "link", "kind", "shows", "last_updated", "looked_at", "fit", "access", "may_use"]
SAMPLE = 20


def read(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = [{(k or "").strip().lower(): (v or "").strip() for k, v in r.items() if not isinstance(v, list)} for r in csv.DictReader(f)]
    if not rows or set(NEED) - set(rows[0]):
        raise ValueError(f"{path} needs at least one row and the columns: {', '.join(NEED)}")
    return rows


def judge(r, a, today):
    """The verdict, the reasons for it, and the fit rate when there is one."""
    name = r["source"] or "(no name)"
    ask, drop, fit = [f"{k} is blank" for k in ("link", "shows", "last_updated", "looked_at", "fit", "may_use") if not r[k]], [], None
    if r["may_use"] and r["may_use"].lower() not in ("yes", "no"):
        raise ValueError(f"{name}: may_use is yes, no or blank, not '{r['may_use']}'")
    if r["may_use"].lower() == "no":
        drop.append("its terms don't allow it")
    if r["last_updated"]:
        try:
            age = (today - date.fromisoformat(r["last_updated"])).days
        except ValueError:
            raise ValueError(f"{name}: last_updated has to be YYYY-MM-DD, not '{r['last_updated']}'")
        if age < 0:
            raise ValueError(f"{name}: last_updated is in the future")
        if age > a.max_age:
            drop.append(f"last updated {age} days ago")
    if r["looked_at"] and r["fit"]:
        try:
            seen, good = int(r["looked_at"]), int(r["fit"])
        except ValueError:
            raise ValueError(f"{name}: looked_at and fit are whole numbers of companies")
        if not 0 <= good <= seen or seen == 0:
            raise ValueError(f"{name}: {good} fits out of {seen} opened can't be right")
        if seen < SAMPLE:
            ask.append(f"only {seen} companies opened, look at {SAMPLE} before trusting a rate")
        else:
            fit = good / seen
            if fit < a.min_fit:
                drop.append(f"{fit:.0%} of its companies fit, under {a.min_fit:.0%}")
    return ("DROP" if drop else "CHECK" if ask else "USE"), drop or ask, fit


def rate(a):
    today = date.fromisoformat(a.today) if a.today else date.today()
    done = [(r, *judge(r, a, today)) for r in read(a.sources)]
    order = {"USE": 0, "CHECK": 1, "DROP": 2}
    for r, verdict, why, fit in sorted(done, key=lambda d: (order[d[1]], -(d[3] or 0))):
        if verdict == "USE":
            print(f"  USE    {r['source']}: {fit:.0%} fit, {r['kind']}, {r['access'] or 'access not noted'} · being on it shows: {r['shows']}")
        else:
            print(f"  {verdict:6} {r['source']}: {'; '.join(why)}")
    use = [r for r, v, *_ in done if v == "USE"]
    kinds = [r["kind"].lower() for r in use]
    if len(set(kinds)) < len(kinds):
        print("Two you can use are the same kind, so they'll miss the same companies. Look for one of another kind.")
    print(f"{len(use)} of {len(done)} source(s) can be used." + (" Three to five of different kinds are enough." if len(use) > 5 else ""))
    print("Next: run the companies through signal_queue.py screen, which needs your exclusion list. Being on a list isn't a reason to write to anyone yet.")
    return 0 if len(use) == len(done) else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = ap.add_subparsers(dest="cmd", required=True)
    p = s.add_parser("rate"); p.add_argument("sources"); p.add_argument("--min-fit", type=float, default=0.5)
    p.add_argument("--max-age", type=int, default=365); p.add_argument("--today")
    a = ap.parse_args()
    try:
        return rate(a)
    except (OSError, ValueError) as e:
        print(f"bad input: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
