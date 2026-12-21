#!/usr/bin/env python3
"""Propose a decision per paid ad, check funnel-stage coverage, and gate a push (paid social testing and the sale run plays).

It proposes and checks; it never changes a budget, pauses an ad or launches anything. A person
approves every kill, scale and push.

  ad_decision.py verdict --results results.csv --target-cpa 40 --spend-gate 80
                         [--stable-days 3] [--iterate-band 1.5] [--step 0.2] [--json]
      results.csv columns: ad_id, angle, hypothesis, spend, results, days_at_target
      (optional: format, stage). Per ad: tag first (no angle or hypothesis written at
      launch), wait (under the spend gate, or on target for fewer than --stable-days days),
      scale (on target for --stable-days days: raise budget by --step), iterate (cost per
      result above target but within --iterate-band times it), kill (past the band, or no
      result after the spend gate). Each line gives the deciding number against the target.
  ad_decision.py stages --ads ads.csv [--thin 0.10]
      ads.csv columns: ad_id, stage, landing_page. Stage is the buyer's awareness where the
      ad's first line meets them: unaware, problem, solution, product, most. Counts ads per
      stage, flags empty or thin stages and stages that share one landing page.
  ad_decision.py guard --mer 3.1 --mer-floor 3.0 --cac 52 --cac-target 55
                       [--stock 400 --stock-min 250]
      before a budget step, launch or send: blended return on spend against its floor,
      blended acquisition cost against its target, stock against its minimum.

Exit codes: 0 ok (verdict and stages always 0; guard all pass), 1 guard failed (the push waits
for the owner), 2 bad input. Standard library only.
"""
import argparse, csv, json, sys
from collections import Counter, defaultdict

STAGES = ["unaware", "problem", "solution", "product", "most"]


def num(r, k, default=None):
    v = (r.get(k) or "").strip().replace(",", "")
    if v == "":
        if default is None:
            raise ValueError(f"{r.get('ad_id', '?')}: {k} is missing")
        return default
    return float(v)


def read(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return [{(k or "").strip().lower(): (v or "").strip() for k, v in r.items()} for r in csv.DictReader(f)]


def cmd_verdict(a):
    rows = read(a.results)
    if not rows or "ad_id" not in rows[0]:
        raise ValueError("results.csv needs ad_id, angle, hypothesis, spend, results, days_at_target")
    out = []
    for r in rows:
        spend, res = num(r, "spend"), num(r, "results", 0)
        days = num(r, "days_at_target", 0)
        cpa = spend / res if res else None
        if not r.get("angle") or not r.get("hypothesis"):
            v, why = "tag first", "no angle or hypothesis written at launch, so a result teaches nothing"
        elif spend < a.spend_gate and (cpa is None or cpa > a.target_cpa):
            v, why = "wait", f"spend {spend:g} under the gate of {a.spend_gate:g}"
        elif cpa is None:
            v, why = "kill", f"no result after {spend:g} spent (gate {a.spend_gate:g})"
        elif cpa <= a.target_cpa and days >= a.stable_days:
            v, why = "scale", (f"cost per result {cpa:.2f} at or under {a.target_cpa:g} for {days:g} days; "
                               f"raise budget by {a.step:.0%}")
        elif cpa <= a.target_cpa:
            v, why = "wait", f"cost per result {cpa:.2f} on target for {days:g} of {a.stable_days:g} days"
        elif cpa <= a.target_cpa * a.iterate_band:
            v, why = "iterate", (f"cost per result {cpa:.2f} above {a.target_cpa:g} but within "
                                 f"{a.iterate_band:g}x; change one variable")
        else:
            v, why = "kill", f"cost per result {cpa:.2f} past {a.target_cpa * a.iterate_band:.2f}"
        out.append({"ad_id": r["ad_id"], "angle": r.get("angle", ""), "verdict": v, "why": why})
    if a.json:
        print(json.dumps(out, indent=1))
        return 0
    order = {"scale": 0, "kill": 1, "iterate": 2, "tag first": 3, "wait": 4}
    for o in sorted(out, key=lambda o: order[o["verdict"]]):
        print(f"{o['verdict'].upper():9} {o['ad_id']:12} {o['angle'][:24]:24} {o['why']}")
    c = Counter(o["verdict"] for o in out)
    print("Proposed only: " + ", ".join(f"{c[k]} {k}" for k in order if c[k]) +
          ". A person approves each kill and scale; log a learning for every verdict.")
    return 0


def cmd_stages(a):
    rows = read(a.ads)
    if not rows or "stage" not in rows[0]:
        raise ValueError("ads.csv needs ad_id, stage, landing_page")
    cnt, pages = Counter(), defaultdict(set)
    for r in rows:
        st = r["stage"].lower().replace(" aware", "").replace("-aware", "").strip()
        if st not in STAGES:
            raise ValueError(f"{r.get('ad_id')}: stage must be one of {', '.join(STAGES)}")
        cnt[st] += 1
        if r.get("landing_page"):
            pages[r["landing_page"]].add(st)
    n = len(rows)
    print(f"{n} ads by the buyer's awareness at the first line:")
    gaps = []
    for st in STAGES:
        share = cnt[st] / n
        flag = "  EMPTY" if not cnt[st] else "  thin" if share < a.thin else ""
        if flag:
            gaps.append(st)
        print(f"  {st:9} {cnt[st]:>4}  {share:>5.0%}{flag}")
    shared = [(p, sorted(s, key=STAGES.index)) for p, s in pages.items() if len(s) > 1]
    for p, s in shared:
        print(f"  one landing page for {', '.join(s)}: {p} (each stage needs its own page)")
    print(f"Brief first: {', '.join(gaps)}." if gaps else "Every stage has ads.")
    return 0


def cmd_guard(a):
    checks = [("blended return on spend", a.mer, a.mer_floor, a.mer >= a.mer_floor, "floor"),
              ("blended acquisition cost", a.cac, a.cac_target, a.cac <= a.cac_target, "target")]
    if a.stock is not None:
        checks.append(("stock", a.stock, a.stock_min, a.stock >= a.stock_min, "minimum"))
    bad = 0
    for name, v, lim, ok, word in checks:
        bad += not ok
        print(f"  {'PASS' if ok else 'FAIL'} {name}: {v:g} against the {word} of {lim:g}")
    print("All pass: the push can go to the owner for approval." if not bad else
          f"{bad} check(s) failed: the push waits until the owner reviews it.")
    return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("verdict")
    p.add_argument("--results", required=True)
    p.add_argument("--target-cpa", type=float, required=True)
    p.add_argument("--spend-gate", type=float, required=True)
    p.add_argument("--stable-days", type=float, default=3)
    p.add_argument("--iterate-band", type=float, default=1.5)
    p.add_argument("--step", type=float, default=0.2)
    p.add_argument("--json", action="store_true")
    p = sp.add_parser("stages")
    p.add_argument("--ads", required=True)
    p.add_argument("--thin", type=float, default=0.10)
    p = sp.add_parser("guard")
    p.add_argument("--mer", type=float, required=True)
    p.add_argument("--mer-floor", type=float, required=True)
    p.add_argument("--cac", type=float, required=True)
    p.add_argument("--cac-target", type=float, required=True)
    p.add_argument("--stock", type=float)
    p.add_argument("--stock-min", type=float)
    a = ap.parse_args()
    if a.cmd == "guard" and (a.stock is None) != (a.stock_min is None):
        print("give --stock and --stock-min together", file=sys.stderr)
        return 2
    try:
        return {"verdict": cmd_verdict, "stages": cmd_stages, "guard": cmd_guard}[a.cmd](a)
    except (OSError, ValueError) as e:
        print(f"bad input: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
