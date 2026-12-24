#!/usr/bin/env python3
"""Store and ad-account numbers an ecom team decides on, worked out the same way every time.

Proposal only: nothing here changes a budget, a price or a flow.

  ecom_numbers.py clean --gross 120000 --tax 18000 --discounts 9000 --returns 6000 --ad-spend 30000
      Revenue after tax, discounts and returns, and return on spend on both the raw and the
      clean number. The clean figure still holds every channel (email, repeat buyers), so it
      is a blended number, not a paid-only one.
  ecom_numbers.py margin --periods periods.csv
      periods.csv: period, clean_revenue, cogs, shipping, fees, other, ad_spend. Margin before
      ads and after ads per period, and its direction as spend rises. A blank cost is a
      question to answer, never a zero: the row is flagged and left out of the trend.
  ecom_numbers.py tiers --days days.csv --tiers tiers.csv --current N [--hold 7]
      days.csv: date, new_customer_roas, mer (one row per full day).
      tiers.csv: tier, daily_budget, min_new_customer_roas, min_mer (tier 1 lowest).
      Proposes the next tier when both numbers held the current tier's floors for --hold days
      in a row, one tier down when either was under its floor for --hold days, otherwise
      stay, with the days left on the clock. Floors are agreed in advance and not moved to
      fit a week. Every change waits for a yes.
  ecom_numbers.py concentration --launches launches.csv [--max-share 0.6] [--hero-plan 0.6] [--promo-max 0.5]
      launches.csv: ad, bucket, product, is_hero (y/n), is_promo (y/n), spend.
      Flags one bucket holding more than --max-share of launches, a hero/rest spend split far
      from the plan, and promo spend above --promo-max (what would go if the promo stopped).
  ecom_numbers.py freeship --orders orders.csv [--step 5]
      orders.csv: order_id, value. Average and median order value, and a free-shipping
      threshold set a little over the average (rounded up to --step), with the share of orders
      that sit within reach of it.
  ecom_numbers.py rpv --test test.csv [--min-visitors 1000]
      test.csv: arm, visitors, orders, revenue. Revenue per visitor and conversion per arm,
      the lift of each arm over the first, and whether every arm has --min-visitors yet.
      One change per test; judge on revenue per visitor, not conversion alone.
  ecom_numbers.py affiliates --creators creators.csv [--min-views 1000] [--min-sales 50]
      creators.csv: handle, avg_views, avg_sales_per_video, on_brand (y/n). The bar a shop
      creator clears before a sample is sent; the rest are listed with the reason.

Exit codes: 0 nothing flagged, 1 something flagged (a blank cost, a tier move, a
concentration problem, an arm short of visitors, creators below the bar), 2 bad input.
Standard library only.
"""
import argparse, csv, math, statistics, sys


def rows(path, need):
    with open(path, newline="", encoding="utf-8") as f:
        r = [{(k or "").strip().lower(): (v or "").strip() for k, v in x.items()} for x in csv.DictReader(f)]
    if not r or set(need) - set(r[0]):
        raise ValueError(f"{path} needs columns: {', '.join(need)}")
    return r


def num(v, who, blank=None):
    v = str(v).replace(",", "").replace("$", "").strip()
    if v == "":
        if blank is not None:
            return blank
        raise ValueError(f"{who}: blank value")
    try:
        return float(v)
    except ValueError:
        raise ValueError(f"{who}: '{v}' is not a number")


def yes(v):
    return v.strip().lower() in ("y", "yes", "true", "1")


def clean(a):
    c = a.gross - a.tax - a.discounts - a.returns
    print(f"Gross {a.gross:,.0f} - tax {a.tax:,.0f} - discounts {a.discounts:,.0f} - returns {a.returns:,.0f} = clean revenue {c:,.0f}")
    if a.ad_spend:
        print(f"Return on spend: {a.gross / a.ad_spend:.2f} on gross, {c / a.ad_spend:.2f} on clean (blended: email and repeat buyers included)")
    return 0


def margin(a):
    flagged, trend = 0, []
    for r in rows(a.periods, ["period", "clean_revenue", "cogs", "shipping", "fees", "other", "ad_spend"]):
        p = r["period"]
        blanks = [k for k in ("cogs", "shipping", "fees", "other", "ad_spend") if r[k] == ""]
        if blanks:
            flagged += 1
            print(f"  QUESTION {p}: no figure for {', '.join(blanks)}; a missing cost is not zero")
            continue
        rev = num(r["clean_revenue"], p)
        before = rev - sum(num(r[k], p) for k in ("cogs", "shipping", "fees", "other"))
        spend = num(r["ad_spend"], p)
        after = before - spend
        trend.append((spend, after))
        print(f"  {p:10} revenue {rev:>10,.0f} · margin before ads {before:>9,.0f} · ad spend {spend:>8,.0f} · after ads {after:>9,.0f} ({after / rev:.0%})" if rev else f"  {p}: no revenue")
    if len(trend) >= 2:
        trend.sort()
        print("As spend rose, margin after ads went " + ("up." if trend[-1][1] > trend[0][1] else "down: more spend is buying less margin."))
    return 1 if flagged else 0


def tiers(a):
    ts = sorted(rows(a.tiers, ["tier", "daily_budget", "min_new_customer_roas", "min_mer"]), key=lambda t: num(t["tier"], "tier"))
    cur = next((t for t in ts if int(num(t["tier"], "tier")) == a.current), None)
    if not cur:
        raise ValueError(f"tier {a.current} is not in {a.tiers}")
    ds = sorted(rows(a.days, ["date", "new_customer_roas", "mer"]), key=lambda d: d["date"])
    fr, fm = num(cur["min_new_customer_roas"], "tier"), num(cur["min_mer"], "tier")
    held = under = 0
    for d in reversed(ds):
        ok = num(d["new_customer_roas"], d["date"]) >= fr and num(d["mer"], d["date"]) >= fm
        if ok and not under:
            held += 1
        elif not ok and not held:
            under += 1
        else:
            break
    i = ts.index(cur)
    if held >= a.hold and i + 1 < len(ts):
        print(f"PROPOSE UP to tier {ts[i + 1]['tier']} (daily {ts[i + 1]['daily_budget']}): both floors held {held} days in a row. Waits for a yes.")
        return 1
    if under >= a.hold and i > 0:
        print(f"PROPOSE DOWN to tier {ts[i - 1]['tier']} (daily {ts[i - 1]['daily_budget']}): under a floor {under} days in a row. Waits for a yes.")
        return 1
    left = a.hold - max(held, under)
    print(f"STAY at tier {a.current}: {'held' if held else 'under'} {max(held, under)} day(s); {left} more to decide.")
    return 0


def concentration(a):
    rs = rows(a.launches, ["ad", "bucket", "product", "is_hero", "is_promo", "spend"])
    probs = []
    n = len(rs)
    for b in sorted({r["bucket"] for r in rs}):
        share = sum(1 for r in rs if r["bucket"] == b) / n
        print(f"  bucket {b:20} {share:.0%} of launches")
        if share > a.max_share:
            probs.append(f"bucket '{b}' is {share:.0%} of launches (over {a.max_share:.0%})")
    total = sum(num(r["spend"], r["ad"]) for r in rs) or 1
    hero = sum(num(r["spend"], r["ad"]) for r in rs if yes(r["is_hero"])) / total
    promo = sum(num(r["spend"], r["ad"]) for r in rs if yes(r["is_promo"])) / total
    print(f"  hero product {hero:.0%} of spend (plan {a.hero_plan:.0%}) · promo {promo:.0%} of spend")
    if abs(hero - a.hero_plan) > 0.15:
        probs.append(f"hero split {hero:.0%} is far from the planned {a.hero_plan:.0%}")
    if promo > a.promo_max:
        probs.append(f"{promo:.0%} of spend rides on the promo; that much goes if it stops")
    for p in probs:
        print("  PROBLEM " + p)
    return 1 if probs else 0


def freeship(a):
    vals = [num(r["value"], r["order_id"]) for r in rows(a.orders, ["order_id", "value"])]
    avg, med = statistics.mean(vals), statistics.median(vals)
    th = math.ceil(avg * 1.1 / a.step) * a.step
    near = sum(1 for v in vals if th * 0.75 <= v < th) / len(vals)
    print(f"{len(vals)} orders · average {avg:,.2f} · median {med:,.2f}")
    print(f"Free-shipping threshold to test: {th:g} (just above the average); {near:.0%} of orders are within a quarter of it.")
    print("Test it alone against revenue per visitor, and check margin per order on any bundle that helps reach it.")
    return 0


def rpv(a):
    rs = rows(a.test, ["arm", "visitors", "orders", "revenue"])
    base = None
    short = 0
    for r in rs:
        v, o, rev = num(r["visitors"], r["arm"]), num(r["orders"], r["arm"]), num(r["revenue"], r["arm"])
        if not v:
            raise ValueError(f"{r['arm']}: no visitors")
        x = rev / v
        base = base if base is not None else x
        lift = f" · {x / base - 1:+.1%} against {rs[0]['arm']}" if base and r is not rs[0] else ""
        need = "" if v >= a.min_visitors else f" · needs {a.min_visitors - v:,.0f} more visitors before a call"
        short += 1 if need else 0
        print(f"  {r['arm']:12} revenue per visitor {x:,.2f} · conversion {o / v:.2%} · order value {rev / o if o else 0:,.2f}{lift}{need}")
    print("Too early to call." if short else "Every arm has enough visitors; call it on revenue per visitor.")
    return 1 if short else 0


def affiliates(a):
    fails = 0
    for r in rows(a.creators, ["handle", "avg_views", "avg_sales_per_video", "on_brand"]):
        why = []
        if num(r["avg_views"], r["handle"]) < a.min_views:
            why.append(f"views {r['avg_views']} under {a.min_views:g}")
        if num(r["avg_sales_per_video"], r["handle"]) < a.min_sales:
            why.append(f"sales per video {r['avg_sales_per_video']} under {a.min_sales:g}")
        if not yes(r["on_brand"]):
            why.append("not on brand")
        fails += 1 if why else 0
        print(f"  {'SAMPLE' if not why else 'HOLD':6} {r['handle']}" + (f": {'; '.join(why)}" if why else ""))
    return 1 if fails else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = ap.add_subparsers(dest="cmd", required=True)
    p = s.add_parser("clean")
    for k in ("gross", "tax", "discounts", "returns"):
        p.add_argument("--" + k, type=float, required=True)
    p.add_argument("--ad-spend", type=float, default=0)
    p = s.add_parser("margin"); p.add_argument("--periods", required=True)
    p = s.add_parser("tiers"); p.add_argument("--days", required=True); p.add_argument("--tiers", required=True); p.add_argument("--current", type=int, required=True); p.add_argument("--hold", type=int, default=7)
    p = s.add_parser("concentration"); p.add_argument("--launches", required=True); p.add_argument("--max-share", type=float, default=0.6); p.add_argument("--hero-plan", type=float, default=0.6); p.add_argument("--promo-max", type=float, default=0.5)
    p = s.add_parser("freeship"); p.add_argument("--orders", required=True); p.add_argument("--step", type=float, default=5)
    p = s.add_parser("rpv"); p.add_argument("--test", required=True); p.add_argument("--min-visitors", type=float, default=1000)
    p = s.add_parser("affiliates"); p.add_argument("--creators", required=True); p.add_argument("--min-views", type=float, default=1000); p.add_argument("--min-sales", type=float, default=50)
    a = ap.parse_args()
    try:
        return {"clean": clean, "margin": margin, "tiers": tiers, "concentration": concentration, "freeship": freeship, "rpv": rpv, "affiliates": affiliates}[a.cmd](a)
    except (OSError, ValueError, ZeroDivisionError, statistics.StatisticsError) as e:
        print(f"bad input: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
