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
  ad_decision.py funnel --ads funnel.csv [--ratio 0.5]
      funnel.csv columns: ad_id, impressions, clicks, landing_views, mid_actions, results.
      Reads each ad top-down against the median of the set and names the first step that
      breaks: the creative (click rate), the page loading (landing views per click), the page
      itself (mid actions per landing view: when people click and don't act, the page's promise
      likely doesn't match the ad, so fix the page before touching the ad) or the offer and
      checkout (results per mid action). A step breaks when it is under --ratio times the median.
  ad_decision.py memo --results results.csv --target-cpa 40 --spend-gate 80
                      [--iterate-band 1.5] [--plan 9000 --spend-to-date 9800]
      the three most expensive leaks in the period, largest amount first: spend on
      ads the rules say to kill, cost above target across all ads (spend minus results at the
      target cost), and spend over plan. Ads under the spend gate are unread, not losing.
  ad_decision.py fading --weekly weekly.csv [--weeks 3]
      weekly.csv columns: week, angle, spend, results, ctr, frequency. Flags an angle whose cost
      per result rose --weeks weeks in a row, or whose click rate fell while frequency rose for
      --weeks weeks: brief its replacement before it dies.
  ad_decision.py pages --pages pages.csv [--short 300] [--long 800]
      pages.csv columns: page, stage, page_type, words. Checks each page against the buyer's
      awareness: unaware gets a story-led page, problem aware a problem page, solution aware a
      comparison or how-it-works page, product aware a proof page, most aware an offer page;
      colder traffic needs longer copy. Flags the wrong page type, a cold page under --short
      words, a most-aware page over --long words, and a colder page shorter than a warmer one.

Exit codes: 0 ok (verdict, stages, funnel, memo always 0; guard all pass; fading and pages
nothing flagged), 1 guard failed (the push waits for the owner), or fading or pages flagged
something, 2 bad input. Standard library only.
"""
import argparse, csv, json, statistics, sys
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


PAGE_TYPES = {"unaware": {"story", "advertorial", "editorial"}, "problem": {"problem"},
              "solution": {"comparison", "mechanism", "how-it-works"}, "product": {"proof", "case-study"},
              "most": {"offer", "checkout", "pricing"}}


def stage_of(v, who):
    st = (v or "").lower().replace(" aware", "").replace("-aware", "").strip()
    if st not in STAGES:
        raise ValueError(f"{who}: stage must be one of {', '.join(STAGES)}")
    return st


def cmd_funnel(a):
    rows = read(a.ads)
    if not rows or "landing_views" not in rows[0]:
        raise ValueError("funnel.csv needs ad_id, impressions, clicks, landing_views, mid_actions, results")
    steps = [("click rate", "impressions", "clicks", "the creative isn't earning the click"),
             ("landing views per click", "clicks", "landing_views", "the page loses people before it loads (speed, redirect, tracking)"),
             ("actions per landing view", "landing_views", "mid_actions",
              "a page problem: people click and don't act, so the page's promise likely doesn't match the ad; fix the page before touching the ad"),
             ("results per action", "mid_actions", "results", "the offer or checkout loses them")]
    rates = {r["ad_id"]: [] for r in rows}
    for _, top, bot, _ in steps:
        for r in rows:
            t, b = num(r, top, 0), num(r, bot, 0)
            rates[r["ad_id"]].append(b / t if t else None)
    meds = []
    for i in range(len(steps)):
        vals = [v[i] for v in rates.values() if v[i] is not None]
        meds.append(statistics.median(vals) if vals else None)
    print("Each ad read top-down against the median of these ads:")
    for r in rows:
        broke = None
        for i, (name, top, bot, why) in enumerate(steps):
            v, m = rates[r["ad_id"]][i], meds[i]
            if v is None or not m:
                continue
            if v < a.ratio * m:
                broke = f"BREAKS AT {name}: {v:.2%} against a median of {m:.2%}; {why}"
                break
        print(f"  {r['ad_id']:12} {broke or 'no step under half the median'}")
    print("Read only; a person decides what to change, and a cheap metric alone never decides a scale.")
    return 0


def cmd_memo(a):
    rows = read(a.results)
    items = []
    kill_spend, kill_names = 0.0, []
    tot_spend = tot_res = 0.0
    for r in rows:
        spend, res = num(r, "spend"), num(r, "results", 0)
        tot_spend += spend
        tot_res += res
        if spend < a.spend_gate:
            continue
        cpa = spend / res if res else None
        if cpa is None or cpa > a.target_cpa * a.iterate_band:
            kill_spend += spend
            kill_names.append((spend, r["ad_id"]))
    if kill_spend:
        worst = max(kill_names)[1]
        items.append((kill_spend, f"spend on ads the rules say to kill: {kill_spend:,.0f} across {len(kill_names)} ad(s); worst with real spend: {worst}"))
    over = tot_spend - tot_res * a.target_cpa
    if over > 0:
        cac = tot_spend / tot_res if tot_res else float("inf")
        items.append((over, f"cost per result above target: {cac:,.2f} against {a.target_cpa:g}; {over:,.0f} more than the same results at target"))
    if a.plan is not None and a.spend_to_date is not None and a.spend_to_date > a.plan:
        d = a.spend_to_date - a.plan
        items.append((d, f"spend over plan: {a.spend_to_date:,.0f} against {a.plan:,.0f}, {d:,.0f} over"))
    items.sort(reverse=True)
    print("Most expensive leaks in this period:")
    for i, (_, line) in enumerate(items[:3], 1):
        print(f"  {i}. {line}")
    if not items:
        print("  nothing above target, over plan or past the kill line")
    print("Ads under the spend gate are unread, not losing; a cheap metric alone is never in the memo.")
    return 0


def cmd_fading(a):
    rows = read(a.weekly)
    if not rows or "angle" not in rows[0]:
        raise ValueError("weekly.csv needs week, angle, spend, results, ctr, frequency")
    by = defaultdict(list)
    for r in rows:
        by[r["angle"]].append(r)
    flagged = 0
    for angle, rs in sorted(by.items()):
        rs.sort(key=lambda r: r["week"])
        cpa = [num(r, "spend") / num(r, "results") if num(r, "results", 0) else None for r in rs]
        ctr = [num(r, "ctr", 0) for r in rs]
        fq = [num(r, "frequency", 0) for r in rs]
        n = a.weeks
        why = None
        if len(rs) > n:
            tail = cpa[-(n + 1):]
            if None not in tail and all(tail[i + 1] > tail[i] for i in range(n)):
                why = f"cost per result rose {n} weeks in a row: " + " > ".join(f"{x:.2f}" for x in tail)
            c, f = ctr[-(n + 1):], fq[-(n + 1):]
            if not why and all(c[i + 1] < c[i] and f[i + 1] > f[i] for i in range(n)):
                why = f"click rate fell while frequency rose for {n} weeks ({c[0]:g} to {c[-1]:g}, frequency {f[0]:g} to {f[-1]:g})"
        if why:
            flagged += 1
            print(f"  FADING {angle}: {why}; brief its replacement now")
    print(f"{len(by)} angle(s) read; {flagged} fading." if flagged else f"{len(by)} angle(s) read; none fading.")
    return 1 if flagged else 0


def cmd_pages(a):
    rows = read(a.pages)
    if not rows or "page_type" not in rows[0]:
        raise ValueError("pages.csv needs page, stage, page_type, words")
    probs, pages = [], []
    for r in rows:
        st = stage_of(r.get("stage"), r.get("page", "?"))
        words = num(r, "words")
        pt = r["page_type"].lower().strip()
        pages.append((STAGES.index(st), words, r["page"]))
        if pt not in PAGE_TYPES[st]:
            probs.append(f"{r['page']}: {'an' if pt[:1] in 'aeiou' else 'a'} {pt} page for {st}-aware traffic; it should be {' or '.join(sorted(PAGE_TYPES[st]))}")
        if st in ("unaware", "problem") and words < a.short:
            probs.append(f"{r['page']}: {words:g} words for {st}-aware traffic leaves no room to teach the problem")
        if st == "most" and words > a.long:
            probs.append(f"{r['page']}: {words:g} words for most-aware buyers puts friction before the buy")
    for i, (si, wi, pi) in enumerate(pages):
        for sj, wj, pj in pages[i + 1:]:
            if si != sj and ((si < sj and wi < wj) or (sj < si and wj < wi)):
                cold, warm = (pi, pj) if si < sj else (pj, pi)
                probs.append(f"{cold} is colder traffic but shorter than {warm}")
    for p in probs:
        print("  PROBLEM " + p)
    print(f"{len(rows)} page(s); {len(probs)} problem(s). Fix within the stage, then test inside it."
          if probs else f"{len(rows)} page(s) match their traffic's awareness.")
    return 1 if probs else 0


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
    p = sp.add_parser("funnel")
    p.add_argument("--ads", required=True)
    p.add_argument("--ratio", type=float, default=0.5)
    p = sp.add_parser("memo")
    p.add_argument("--results", required=True)
    p.add_argument("--target-cpa", type=float, required=True)
    p.add_argument("--spend-gate", type=float, required=True)
    p.add_argument("--iterate-band", type=float, default=1.5)
    p.add_argument("--plan", type=float)
    p.add_argument("--spend-to-date", type=float)
    p = sp.add_parser("fading")
    p.add_argument("--weekly", required=True)
    p.add_argument("--weeks", type=int, default=3)
    p = sp.add_parser("pages")
    p.add_argument("--pages", required=True)
    p.add_argument("--short", type=float, default=300)
    p.add_argument("--long", type=float, default=800)
    a = ap.parse_args()
    if a.cmd == "guard" and (a.stock is None) != (a.stock_min is None):
        print("give --stock and --stock-min together", file=sys.stderr)
        return 2
    try:
        return {"verdict": cmd_verdict, "stages": cmd_stages, "guard": cmd_guard, "funnel": cmd_funnel,
                "memo": cmd_memo, "fading": cmd_fading, "pages": cmd_pages}[a.cmd](a)
    except (OSError, ValueError, ZeroDivisionError) as e:
        print(f"bad input: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
