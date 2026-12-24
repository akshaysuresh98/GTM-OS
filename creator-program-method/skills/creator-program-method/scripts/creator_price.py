#!/usr/bin/env python3
"""Price a creator video against buying the same reach on paid social (creator program play).

  creator_price.py --paid-cpm 10 --views 38000,42000,41000,... [--mismatch 0.25]
                   [--discount 0.5] [--offer 200]
  creator_price.py --paid-cpm 10 --creators creators.csv [--discount 0.5]
      creators.csv columns: creator, avg_views (or views as a ; list), mismatch, offer

Target creator CPM = paid CPM x --discount (half by default: a creator post should cost less than
the same reach bought as ads, since its reach is less controlled). Adjusted CPM = target CPM x
(1 - mismatch), where mismatch is the share of the creator's audience you can't sell to (wrong
country, age, interest). Fair price per video = average views of the last ten videos / 1000 x
adjusted CPM. With --offer, says whether the asked price is under, near or over that.

Exit codes: 0 ok (every offer at or under fair price, or no offers given), 1 an offer is over
1.5x the fair price, 2 bad input. Standard library only.
"""
import argparse, csv, sys


def fair(paid_cpm, discount, avg_views, mismatch):
    return avg_views / 1000 * paid_cpm * discount * (1 - mismatch)


def views(s):
    vals = [float(x) for x in s.replace(";", ",").split(",") if x.strip()]
    if not vals:
        raise ValueError("no views given")
    return sum(vals[-10:]) / len(vals[-10:])


def verdict(price, offer):
    if offer is None:
        return "", False
    r = offer / price if price else float("inf")
    word = "under" if r <= 1 else "near" if r <= 1.5 else "over"
    return f"; asked {offer:,.0f} is {word} fair ({r:.1f}x)", r > 1.5


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--paid-cpm", type=float, required=True)
    ap.add_argument("--discount", type=float, default=0.5)
    ap.add_argument("--views")
    ap.add_argument("--mismatch", type=float, default=0.0)
    ap.add_argument("--offer", type=float)
    ap.add_argument("--creators")
    a = ap.parse_args()
    if not (0 <= a.mismatch < 1) or a.paid_cpm <= 0 or not (0 < a.discount <= 1):
        print("--paid-cpm must be over 0, --discount in (0, 1], --mismatch in [0, 1)", file=sys.stderr)
        return 2
    over = False
    try:
        if a.creators:
            with open(a.creators, newline="", encoding="utf-8-sig") as f:
                rows = [{(k or "").strip().lower(): (v or "").strip() for k, v in r.items()} for r in csv.DictReader(f)]
            print(f"Target creator CPM {a.paid_cpm * a.discount:.2f} (paid {a.paid_cpm:g} x {a.discount:g})")
            for r in rows:
                av = float(r["avg_views"]) if r.get("avg_views") else views(r.get("views", ""))
                mm = float(r.get("mismatch") or 0)
                p = fair(a.paid_cpm, a.discount, av, mm)
                txt, bad = verdict(p, float(r["offer"]) if r.get("offer") else None)
                over |= bad
                print(f"  {r.get('creator', '?')[:24]:24} avg views {av:,.0f}, mismatch {mm:.0%}: fair {p:,.0f}{txt}")
        elif a.views:
            av = views(a.views)
            p = fair(a.paid_cpm, a.discount, av, a.mismatch)
            txt, over = verdict(p, a.offer)
            print(f"Average views (last 10) {av:,.0f}; target CPM {a.paid_cpm * a.discount:.2f}; adjusted CPM "
                  f"{a.paid_cpm * a.discount * (1 - a.mismatch):.2f}; fair price per video {p:,.0f}{txt}")
        else:
            print("give --views or --creators", file=sys.stderr)
            return 2
    except (OSError, ValueError, KeyError) as e:
        print(f"bad input: {e}", file=sys.stderr)
        return 2
    return 1 if over else 0


if __name__ == "__main__":
    sys.exit(main())
