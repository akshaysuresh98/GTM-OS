#!/usr/bin/env python3
"""Campaign dashboard: one read-only page that shows whether the live plays are working.

Reads a GTM warehouse (SQLite, or DuckDB when installed, with the tables touches, opportunities,
runs and assignments) or a folder of plain CSV exports (--csv-dir), and writes one self-contained
HTML page with three sections:

  1 Is it making money   meetings, sourced pipeline and wins per play, and each play's
                         meeting rate against its holdout arm, with an honest verdict
  2 Is each campaign     sends, bounces, replies, positive replies, unsubscribes and
    healthy              spam complaints per play, each against an alert threshold
  3 Is the system        failed runs, spend against budget, changes waiting for approval,
    working              data freshness and suppression list size

It opens the database read-only and never writes to it, a CRM or any live tool. Metric
words come from metrics.json (the warehouse skill's, or templates/metrics.json beside this
script). Thresholds live in a small JSON file (--config); the defaults follow the usual
rule: alert below a limit, not at it (spam complaints under 0.1%, never 0.3%).

  python3 dashboard.py build gtm.db --client "Acme" --out dashboard.html
  python3 dashboard.py build --csv-dir exports/ --as-of 2026-12-11 --days 90 --budget-usd 500 \\
      --json summary.json --fail-on stop
  python3 dashboard.py config --out dashboard.json   # write the default thresholds to edit

CSV files for --csv-dir (a company may be company_id or company_domain):
  touches.csv      play_id, company_domain, channel, direction, outcome, occurred_at   (required)
  deals.csv        play_id, company_domain, amount, created_at, stage, close_date
  runs.csv         play_id, step, credits, usd, status, started_at
  assignments.csv  play_id, company_domain, arm (treatment or holdout), assigned_at
  suppression.csv  one row per suppressed address or domain;  approvals.csv  status per staged change

Outbound touches count as sends, each with its final outcome: sent, bounced, replied_positive,
replied_negative, unsubscribed, complaint; meeting_booked (any direction) counts as a meeting.
Standard library only.
"""
import argparse
import datetime as dt
import html
import json
import math
import pathlib
import sqlite3
import sys

HERE = pathlib.Path(__file__).resolve().parent.parent
METRICS = next((p for p in (HERE.parent / "gtm-data-warehouse" / "templates" / "metrics.json", HERE / "templates" / "metrics.json")
                if p.exists()), HERE / "templates" / "metrics.json")
CSV_TABLES = {  # --csv-dir: file name -> (table, columns); a company may be given as company_id or company_domain
    "touches.csv": ("touches", ["play_id", "company_id", "channel", "direction", "outcome", "occurred_at"]),
    "deals.csv": ("opportunities", ["play_id", "company_id", "amount", "created_at", "closed_at", "is_won"]),
    "runs.csv": ("runs", ["play_id", "step", "credits", "usd", "status", "started_at"]),
    "assignments.csv": ("assignments", ["play_id", "company_id", "arm", "assigned_at"]),
    "suppression.csv": ("suppression", ["key_value"]),
    "approvals.csv": ("sync_outbox", ["status"]),
}

DEFAULTS = {
    "_note": "Alert thresholds in percent of delivered sends. Alert below a limit, not at it. "
             "Bounce and unsubscribe limits are starting points, not sourced rules: set your own.",
    "complaint_watch": 0.08, "complaint_stop": 0.10,
    "bounce_watch": 2.0, "bounce_stop": 5.0,
    "unsubscribe_watch": 1.0, "unsubscribe_stop": 2.0,
    "min_sends_for_status": 50,
    "freshness_days": 30,
}
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600"]
SERIES_DARK = ["#338ced", "#e76624", "#00a888", "#d28e05"]
STATUS = {"ok": ("Healthy", "✓"), "watch": ("Watch", "!"), "stop": ("Stop", "✕"), "few": ("Too few sends", "…")}


def esc(v):
    return html.escape(str(v), quote=True)


def from_csv(folder):
    """Build an in-memory database from plain CSV exports, for use without the warehouse."""
    import csv
    folder = pathlib.Path(folder)
    if not folder.is_dir():
        sys.exit(f"no folder at {folder}")
    con, found = sqlite3.connect(":memory:"), []
    for name, (table, cols) in CSV_TABLES.items():
        con.execute(f"CREATE TABLE {table} ({', '.join(cols)})")
        f = folder / name
        if not f.exists():
            continue
        found.append(name)
        with open(f, newline="", encoding="utf-8-sig") as fh:
            for r in csv.DictReader(fh):
                r = {k.strip(): (v or "").strip() for k, v in r.items() if k}
                if "company_id" in cols and not r.get("company_id"):
                    dom = r.get("company_domain") or r.get("domain") or ""
                    r["company_id"] = dom.lower().replace("https://", "").replace("http://", "").removeprefix("www.").split("/")[0]
                if table == "opportunities":
                    st = (r.get("stage") or "").lower()
                    if not r.get("is_won") and ("closed" in st or st in ("won", "lost")):
                        r["is_won"] = "1" if "won" in st else "0"
                    r["closed_at"] = r.get("closed_at") or (r.get("close_date") if "closed" in st or st in ("won", "lost") else "")
                    r["is_won"] = 1 if str(r.get("is_won")).lower() in ("1", "true", "yes") else 0
                for k in ("amount", "credits", "usd"):
                    if k in cols:
                        try:
                            r[k] = float(r.get(k) or 0)
                        except ValueError:
                            r[k] = 0.0
                con.execute(f"INSERT INTO {table} VALUES ({', '.join('?' * len(cols))})", [r.get(c) or None if not isinstance(r.get(c), (int, float)) else r.get(c) for c in cols])
    if "touches.csv" not in found:
        sys.exit(f"{folder} needs at least touches.csv; it can also hold " + ", ".join(n for n in CSV_TABLES if n != "touches.csv"))
    return con


def connect_ro(path):
    p = pathlib.Path(path)
    if not p.exists():
        sys.exit(f"no database at {path}")
    if p.suffix == ".duckdb":
        try:
            import duckdb  # optional
        except ImportError:
            sys.exit("this is a DuckDB file and duckdb is not installed; pip install duckdb or use SQLite")
        return duckdb.connect(str(p), read_only=True)
    return sqlite3.connect(f"file:{p}?mode=ro", uri=True)


def tables(con):
    try:
        rows = con.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
    except Exception:
        rows = con.execute("SELECT table_name FROM information_schema.tables").fetchall()
    return {r[0] for r in rows}


def rows(con, sql, params=()):
    return con.execute(sql, params).fetchall()


def day(v):
    return (v or "")[:10]


def pct(n, d):
    return 100.0 * n / d if d else 0.0


def needed_per_arm(p, d):
    """Accounts per arm to see a difference d at base rate p (handbook: n = 16 p (1 - p) / d^2)."""
    if d <= 0:
        return math.inf
    p = min(max(p, 0.01), 0.99)
    return math.ceil(16 * p * (1 - p) / (d * d))


NAMES_FILE = None  # --play-names


def play_names():
    import csv
    names = {}
    # Only the client's own names: the pack's play catalogue uses its own ids (P01...), which
    # can collide with a client's ids and put the wrong name on their play.
    for f in (NAMES_FILE,):
        if f and pathlib.Path(f).exists():
            with open(f, newline="", encoding="utf-8-sig") as fh:
                for r in csv.DictReader(fh):
                    if r.get("play_id"):
                        names[r["play_id"]] = r.get("play") or r.get("name") or r["play_id"]
    return names


def status_for(m, cfg):
    if m["sent"] < cfg["min_sends_for_status"]:
        return "few", "Fewer than %d sends in the window" % cfg["min_sends_for_status"]
    checks = [("complaint", m["complaint_rate"], "spam complaints"), ("bounce", m["bounce_rate"], "bounces"),
              ("unsubscribe", m["unsub_rate"], "unsubscribes")]
    for level in ("stop", "watch"):
        for key, val, words in checks:
            if val >= cfg[f"{key}_{level}"]:
                return level, f"{words.capitalize()} at {val:.2f}% (limit {cfg[key + '_' + level]:.2f}%)"
    return "ok", "All rates under their limits"


def compute(con, as_of, days, cfg, budget):
    have = tables(con)
    start = (as_of - dt.timedelta(days=days)).isoformat()
    end = as_of.isoformat()
    names = play_names()

    def in_win(v):
        return start <= day(v) <= end

    touches = rows(con, "SELECT play_id, company_id, channel, direction, outcome, occurred_at FROM touches") if "touches" in have else []
    touches = [t for t in touches if in_win(t[5])]
    opps = rows(con, "SELECT play_id, company_id, amount, created_at, closed_at, is_won FROM opportunities") if "opportunities" in have else []
    runs = rows(con, "SELECT play_id, step, credits, usd, status, started_at FROM runs") if "runs" in have else []
    runs = [r for r in runs if in_win(r[5])]
    arms = rows(con, "SELECT play_id, company_id, arm, assigned_at FROM assignments") if "assignments" in have else []

    plays = sorted({p for p in [t[0] for t in touches] + [o[0] for o in opps] + [a[0] for a in arms] + [r[0] for r in runs] if p})
    met = {}  # company -> earliest meeting or opportunity date in the window
    for t in touches:
        if t[4] == "meeting_booked" and t[1]:
            met[t[1]] = min(met.get(t[1], "9999"), day(t[5]))
    for o in opps:
        if o[1] and in_win(o[3]):
            met[o[1]] = min(met.get(o[1], "9999"), day(o[3]))

    touched = {t[1] for t in touches if t[3] == "outbound" and t[1]}
    out = []
    for p in plays:
        tp = [t for t in touches if t[0] == p]
        sends = [t for t in tp if t[3] == "outbound"]
        n = len(sends)
        count = lambda *o: sum(1 for t in sends if t[4] in o)
        bounced = count("bounced")
        delivered = n - bounced
        positive = count("replied_positive") + sum(1 for t in tp if t[3] != "outbound" and t[4] == "replied_positive")
        replies = positive + count("replied_negative", "unsubscribed")
        meetings = sum(1 for t in tp if t[4] == "meeting_booked")
        po = [o for o in opps if o[0] == p and in_win(o[3])]
        won = [o for o in opps if o[0] == p and o[5] == 1 and in_win(o[4])]
        usd = sum(r[3] or 0 for r in runs if r[0] == p)
        m = {
            "play_id": p, "name": names.get(p, p),
            "channels": sorted({t[2] for t in sends if t[2]}),
            "accounts_touched": len({t[1] for t in sends if t[1]}),
            "sent": n, "delivered": delivered, "bounced": bounced,
            "bounce_rate": pct(bounced, n), "reply_rate": pct(replies, delivered),
            "positive_rate": pct(positive, delivered), "unsub_rate": pct(count("unsubscribed"), delivered),
            "complaint_rate": pct(count("complaint"), delivered), "complaints": count("complaint"),
            "positive_replies": positive, "meetings": meetings,
            "pipeline": sum(o[2] or 0 for o in po), "opportunities": len(po),
            "won_amount": sum(o[2] or 0 for o in won), "won": len(won),
            "usd": round(usd, 2), "cost_per_meeting": round(usd / meetings, 2) if meetings else None,
        }
        m["status"], m["status_reason"] = status_for(m, cfg)
        pa = [a for a in arms if a[0] == p]
        lift = {"treatment_n": 0, "holdout_n": 0}
        for arm in ("treatment", "holdout"):
            ids = [a[1] for a in pa if (a[2] or "").lower() == arm]
            conv = sum(1 for a in pa if (a[2] or "").lower() == arm and met.get(a[1], "9999") >= day(a[3]) and a[1] in met)
            lift[f"{arm}_n"], lift[f"{arm}_conv"] = len(ids), conv
            lift[f"{arm}_rate"] = pct(conv, len(ids))
        lift["holdout_touched"] = sum(1 for a in pa if (a[2] or "").lower() == "holdout" and a[1] in touched)
        if not lift["holdout_n"]:
            lift["verdict"], lift["why"] = "No holdout", "No holdout arm is set for this play, so lift can't be shown"
        else:
            d = (lift["treatment_rate"] - lift["holdout_rate"]) / 100
            need = needed_per_arm(lift["holdout_rate"] / 100 or lift["treatment_rate"] / 100, abs(d))
            lift["needed_per_arm"] = None if need == math.inf else need
            small = min(lift["treatment_n"], lift["holdout_n"])
            if need == math.inf or small < need:
                lift["verdict"] = "Too early to call"
                lift["why"] = ("No difference yet" if need == math.inf else
                               f"About {need} accounts per arm needed to trust a {abs(d) * 100:.0f}-point gap; the smaller arm has {small}")
            elif d > 0:
                lift["verdict"], lift["why"] = "Lift", f"{d * 100:.0f} points above holdout with enough accounts"
            else:
                lift["verdict"], lift["why"] = "No lift", "Not better than holdout with enough accounts"
        if lift["holdout_touched"]:
            lift["why"] += (f"; {lift['holdout_touched']} holdout account(s) got outbound from a play,"
                            " so the holdout is not clean")
        m["lift"] = lift
        out.append(m)

    # weekly positive replies (and meetings) per play
    weeks = []
    w0 = as_of - dt.timedelta(days=as_of.weekday())
    while w0 >= as_of - dt.timedelta(days=days):
        weeks.insert(0, w0)
        w0 -= dt.timedelta(days=7)
    weekly = {p: [0] * len(weeks) for p in plays}
    for t in touches:
        if t[0] in weekly and t[4] in ("replied_positive", "meeting_booked"):
            d0 = dt.date.fromisoformat(day(t[5]))
            for i in range(len(weeks) - 1, -1, -1):
                if d0 >= weeks[i]:
                    weekly[t[0]][i] += 1
                    break

    week_ago = (as_of - dt.timedelta(days=7)).isoformat()
    recent = [r for r in runs if day(r[5]) >= week_ago]
    failed = [{"play_id": r[0] or "(none)", "step": r[1], "status": r[4], "when": r[5]} for r in runs if (r[4] or "") != "done"]
    pending = rows(con, "SELECT count(*) FROM sync_outbox WHERE status = 'pending'")[0][0] if "sync_outbox" in have else 0
    supp = rows(con, "SELECT count(*) FROM suppression")[0][0] if "suppression" in have else 0
    fresh_cut = (as_of - dt.timedelta(days=cfg["freshness_days"])).isoformat()
    fresh = None
    if {"scores", "companies"} <= have:
        ab = rows(con, "SELECT c.updated_at FROM companies c JOIN scores s ON s.company_id = c.company_id WHERE s.tier IN ('A','B')")
        if ab:
            fresh = pct(sum(1 for r in ab if day(r[0]) >= fresh_cut), len(ab))
    latest = max([day(t[5]) for t in touches] + [day(o[3]) for o in opps if o[3]] + [""])
    spend = round(sum(r[3] or 0 for r in runs), 2)
    system = {
        "runs_7d": len(recent), "failed_runs": failed, "spend_usd": spend, "budget_usd": budget,
        "credits": round(sum(r[2] or 0 for r in runs), 1),
        "approvals_pending": pending, "suppressed": supp, "freshness_pct": fresh,
        "latest_activity": latest or None,
    }
    totals = {
        "meetings": sum(m["meetings"] for m in out), "pipeline": sum(m["pipeline"] for m in out),
        "won_amount": sum(m["won_amount"] for m in out), "usd": round(sum(m["usd"] for m in out), 2),
        "at_risk": sum(1 for m in out if m["status"] in ("stop", "watch")),
    }
    totals["cost_per_meeting"] = round(totals["usd"] / totals["meetings"], 2) if totals["meetings"] else None
    return {"window": {"start": start, "end": end, "days": days}, "plays": out, "totals": totals,
            "weeks": [w.isoformat() for w in weeks], "weekly": weekly, "system": system, "thresholds": cfg}


# ---------- rendering ----------

def money(v):
    if v is None:
        return "n/a"
    v = float(v)
    if abs(v) >= 1_000_000:
        return f"${v / 1_000_000:.1f}M"
    if abs(v) >= 10_000:
        return f"${v / 1000:.1f}K"
    return f"${v:,.0f}"


def hbars(items, fmt, series=1, label="value"):
    """Horizontal bars: items = [(name, [v1, v2...])]. Thin bars, rounded data end."""
    if not items:
        return "<p class='muted'>No data in this window.</p>"
    k = len(items[0][1])
    mx = max([max(v) for _, v in items] + [1e-9])
    bar, gap, lw, w = 14, 2, 210, 640
    plot = w - lw - 70
    group = k * bar + (k - 1) * gap + 14
    h = len(items) * group + 6
    out = [f"<svg class='chart' viewBox='0 0 {w} {h}' role='img' aria-label='{esc(label)}'>"]
    for i, (name, vals) in enumerate(items):
        y0 = 4 + i * group
        out.append(f"<text class='tick' x='{lw - 10}' y='{y0 + (k * (bar + gap)) / 2 + 4:.1f}' text-anchor='end'>{esc(name[:30])}</text>")
        for j, v in enumerate(vals):
            y = y0 + j * (bar + gap)
            bw = max(plot * v / mx, 0)
            r = min(4, bw / 2)
            path = (f"M{lw},{y} h{bw - r:.1f} a{r},{r} 0 0 1 {r},{r} v{bar - 2 * r} a{r},{r} 0 0 1 -{r},{r} h-{bw - r:.1f} z"
                    if bw > 0 else "")
            if path:
                out.append(f"<path class='mark s{j + 1}' d='{path}' tabindex='0'><title>{esc(name)}: {esc(fmt(v))}</title></path>")
            out.append(f"<text class='val' x='{lw + bw + 6:.1f}' y='{y + bar - 3}'>{esc(fmt(v))}</text>")
    out.append(f"<line class='axis' x1='{lw}' x2='{lw}' y1='0' y2='{h}'/></svg>")
    return "".join(out)


def lines(weeks, weekly, names):
    plays = list(weekly)
    if not plays or not weeks:
        return "<p class='muted'>No replies in this window.</p>"
    shown = plays[:3]
    series = {p: weekly[p] for p in shown}
    if len(plays) > 3:
        series["Other"] = [sum(weekly[p][i] for p in plays[3:]) for i in range(len(weeks))]
    w, h, l, r, t, b = 640, 220, 40, 120, 12, 28
    mx = max([max(v) for v in series.values()] + [1])
    top = max(2, math.ceil(mx / 2) * 2)
    xs = [l + (w - l - r) * i / max(len(weeks) - 1, 1) for i in range(len(weeks))]
    y = lambda v: t + (h - t - b) * (1 - v / top)
    out = [f"<svg class='chart' id='weekly' viewBox='0 0 {w} {h}' role='img' aria-label='Positive replies per week by play'>"]
    for g in range(0, top + 1, max(1, top // 4)):
        out.append(f"<line class='grid' x1='{l}' x2='{w - r}' y1='{y(g):.1f}' y2='{y(g):.1f}'/><text class='tick' x='{l - 6}' y='{y(g) + 4:.1f}' text-anchor='end'>{g}</text>")
    for i in range(0, len(weeks), max(1, len(weeks) // 6)):
        out.append(f"<text class='tick' x='{xs[i]:.1f}' y='{h - 8}' text-anchor='middle'>{esc(weeks[i][5:])}</text>")
    ends = []
    for j, (p, vals) in enumerate(series.items()):
        pts = " ".join(f"{xs[i]:.1f},{y(v):.1f}" for i, v in enumerate(vals))
        out.append(f"<polyline class='line s{j + 1}' points='{pts}'/>")
        out.append(f"<circle class='dot s{j + 1}' cx='{xs[-1]:.1f}' cy='{y(vals[-1]):.1f}' r='4'/>")
        ends.append((y(vals[-1]), p, j))
    ends.sort()
    if all(b2[0] - a2[0] >= 14 for a2, b2 in zip(ends, ends[1:])):
        for yy, p, j in ends:
            out.append(f"<text class='val' x='{xs[-1] + 10:.1f}' y='{yy + 4:.1f}'>{esc(p)}</text>")
    out.append(f"<line class='cross' id='cross' x1='0' x2='0' y1='{t}' y2='{h - b}' visibility='hidden'/>")
    out.append(f"<rect id='hit' x='{l}' y='{t}' width='{w - l - r}' height='{h - t - b}' fill='transparent'/></svg>")
    data = {"x": xs, "weeks": weeks, "series": [{"name": p, "label": names.get(p, p), "vals": v} for p, v in series.items()]}
    legend = "".join(f"<span class='key'><i class='sw s{j + 1}'></i>{esc(s['name'])} {esc(s['label'] if s['label'] != s['name'] else '')}</span>"
                     for j, s in enumerate(data["series"]))
    return (f"<div class='legend'>{legend}</div><div class='wrap'>" + "".join(out) +
            "<div class='tip' id='tip' hidden></div></div><script>window.WEEKLY=" + json.dumps(data).replace("</", "<\\/") + ";</script>")


def table(head, body):
    return ("<div class='scroll'><table><thead><tr>" + "".join(f"<th>{esc(h)}</th>" for h in head) + "</tr></thead><tbody>" +
            "".join("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in r) + "</tr>" for r in body) + "</tbody></table></div>")


def pill(level):
    words, icon = STATUS[level]
    return f"<span class='pill {level}'><b aria-hidden='true'>{icon}</b>{esc(words)}</span>"


def tile(label, value, note=""):
    return f"<div class='tile'><div class='lab'>{esc(label)}</div><div class='num'>{esc(value)}</div><div class='note'>{esc(note)}</div></div>"


def render(s, client, db_name, built_at):
    t, sysm, plays = s["totals"], s["system"], s["plays"]
    names = {m["play_id"]: m["name"] for m in plays}
    defs = json.loads(METRICS.read_text()) if METRICS.exists() else {}
    hero = money(t["pipeline"])
    tiles = "".join([
        tile("Meetings booked", f"{t['meetings']:,}", f"last {s['window']['days']} days"),
        tile("Won revenue", money(t["won_amount"]), "closed in the window"),
        tile("Cost per meeting", money(t["cost_per_meeting"]), "tool and data spend / meetings"),
        tile("Plays needing a look", f"{t['at_risk']} of {len(plays)}", "Watch or Stop below"),
    ])
    pipe = hbars([(f"{m['play_id']} {m['name']}", [m["pipeline"]]) for m in sorted(plays, key=lambda m: -m["pipeline"])],
                 money, label="Sourced pipeline by play")
    lift_items = [(f"{m['play_id']} {m['name']}", [m["lift"]["treatment_rate"], m["lift"]["holdout_rate"]])
                  for m in plays if m["lift"]["holdout_n"]]
    lift_chart = hbars(lift_items, lambda v: f"{v:.0f}%", series=2, label="Meeting rate, treated vs holdout")
    money_rows = [[m["play_id"], m["name"], m["accounts_touched"], m["meetings"], money(m["pipeline"]), money(m["won_amount"]),
                   f"{m['lift']['treatment_rate']:.0f}% ({m['lift']['treatment_n']})",
                   f"{m['lift']['holdout_rate']:.0f}% ({m['lift']['holdout_n']})" if m["lift"]["holdout_n"] else "none",
                   m["lift"]["verdict"]] for m in plays]
    verdicts = "".join(f"<li><b>{esc(m['play_id'])} {esc(m['lift']['verdict'])}:</b> {esc(m['lift']['why'])}</li>" for m in plays)
    health_rows = "".join(
        f"<tr><td>{esc(m['play_id'])}</td><td>{esc(m['name'])}</td><td>{esc(', '.join(m['channels']) or '-')}</td>"
        f"<td class='n'>{m['sent']:,}</td><td class='n'>{m['bounce_rate']:.1f}%</td><td class='n'>{m['reply_rate']:.1f}%</td>"
        f"<td class='n'>{m['positive_rate']:.1f}%</td><td class='n'>{m['unsub_rate']:.1f}%</td><td class='n'>{m['complaint_rate']:.2f}%</td>"
        f"<td>{pill(m['status'])}<div class='why'>{esc(m['status_reason'])}</div></td></tr>" for m in plays)
    th = s["thresholds"]
    limits = (f"Watch and stop limits: spam complaints {th['complaint_watch']}% and {th['complaint_stop']}% (Gmail and Yahoo require under 0.3%; "
              f"the handbook says stay under 0.1%), bounces {th['bounce_watch']}% and {th['bounce_stop']}%, unsubscribes "
              f"{th['unsubscribe_watch']}% and {th['unsubscribe_stop']}%. Bounce and unsubscribe limits are starting points: set your own.")
    spend, budget = sysm["spend_usd"], sysm["budget_usd"]
    used = pct(spend, budget) if budget else None
    meter_level = "ok" if used is None or used < 80 else "watch" if used < 100 else "stop"
    meter = (f"<div class='meter {meter_level}' role='img' aria-label='{used:.0f}% of budget used'><i style='width:{min(used, 100):.1f}%'></i></div>"
             f"<div class='note'>{money(spend)} of {money(budget)} budget ({used:.0f}%)</div>" if budget else
             f"<div class='note'>{money(spend)} spent; no budget set (--budget-usd)</div>")
    failed = sysm["failed_runs"]
    failed_html = ("<ul class='flat'>" + "".join(f"<li>{pill('stop')} {esc(f['play_id'])} {esc(f['step'])} on {esc(day(f['when']))}</li>" for f in failed) + "</ul>"
                   if failed else "<p class='muted'>No failed runs in the window.</p>")
    fresh = "n/a" if sysm["freshness_pct"] is None else f"{sysm['freshness_pct']:.0f}%"
    sys_tiles = "".join([
        tile("Runs in the last 7 days", sysm["runs_7d"], f"{len(failed)} failed in the window"),
        tile("Changes waiting for approval", sysm["approvals_pending"], "staged CRM syncs; nothing is sent until a named person approves"),
        tile("Data freshness", fresh, defs.get("data_freshness", "tier A and B companies updated within 30 days")
             if sysm["freshness_pct"] is not None else "needs scored companies in the warehouse"),
        tile("Suppression list", f"{sysm['suppressed']:,}", "opt-outs and blocked domains, checked before every send"),
    ])
    deflist = "".join(f"<li><b>{esc(k.replace('_', ' '))}:</b> {esc(v)}</li>" for k, v in defs.items() if not k.startswith("_"))
    week_tbl = table(["Week of"] + list(s["weekly"]), [[w] + [s["weekly"][p][i] for p in s["weekly"]] for i, w in enumerate(s["weeks"])])
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(client)} campaign dashboard</title><style>{CSS}</style></head><body><main class="viz-root">
<header><div><h1>{esc(client)}: are the live plays working?</h1>
<p class="muted">Last {s['window']['days']} days, {esc(s['window']['start'])} to {esc(s['window']['end'])}. Latest activity in the data: {esc(sysm['latest_activity'] or 'none')}. Built {esc(built_at)} from {esc(db_name)}, read-only.</p></div>
<button id="theme" type="button" aria-label="Switch light or dark">Light / dark</button></header>
<section><h2>1. Is it making money?</h2>
<div class="hero"><div class="lab">Sourced pipeline</div><div class="big">{esc(hero)}</div><div class="note">opportunities created in the window with a play_id</div></div>
<div class="tiles">{tiles}</div>
<div class="grid2"><div class="card"><h3>Sourced pipeline by play</h3>{pipe}</div>
<div class="card"><h3>Meeting rate: treated accounts vs holdout</h3><div class="legend"><span class="key"><i class="sw s1"></i>Treated</span><span class="key"><i class="sw s2"></i>Holdout</span></div>{lift_chart}</div></div>
<div class="card"><h3>Lift verdicts</h3><ul class="flat">{verdicts}</ul>
<details><summary>Show table</summary>{table(['Play', 'Name', 'Accounts touched', 'Meetings', 'Pipeline', 'Won', 'Treated rate (n)', 'Holdout rate (n)', 'Verdict'], money_rows)}</details></div></section>
<section><h2>2. Is each campaign healthy?</h2>
<div class="card"><div class="scroll"><table class="health"><thead><tr><th>Play</th><th>Name</th><th>Channel</th><th>Sent</th><th>Bounced</th><th>Replied</th><th>Positive</th><th>Unsubscribed</th><th>Complaints</th><th>Status</th></tr></thead><tbody>{health_rows}</tbody></table></div>
<p class="note">{esc(limits)}</p></div>
<div class="card"><h3>Positive replies and meetings per week</h3>{lines(s['weeks'], s['weekly'], names)}<details><summary>Show table</summary>{week_tbl}</details></div></section>
<section><h2>3. Is the system working?</h2><div class="tiles">{sys_tiles}</div>
<div class="grid2"><div class="card"><h3>Spend against budget</h3>{meter}<div class="note">{sysm['credits']:,} credits in the window</div></div>
<div class="card"><h3>Failed runs</h3>{failed_html}</div></div></section>
<footer><details><summary>Metric definitions (one meaning everywhere)</summary><ul class="flat">{deflist}</ul></details>
<p class="muted">This page reads the warehouse and writes nothing. Sends, CRM changes, webhooks and rule changes still wait for a named person's approval.</p></footer>
</main><script>{JS}</script></body></html>"""


CSS = """
.viz-root{color-scheme:light;--page:#f9f9f9;--surface-1:#fff;--text-primary:#191919;--text-secondary:#666;--grid:#e7e7e7;--axis:#c2c2c2;
--border:rgba(11,11,11,.10);--s1:#257de0;--s2:#f47230;--s3:#00b894;--s4:#f2a600;--good:#0aac23;--warn:#fbb315;--crit:#dc3c3d;--track:#cce3fd}
@media (prefers-color-scheme:dark){:root:where(:not([data-theme="light"])) .viz-root{color-scheme:dark;--page:#0b0b0b;--surface-1:#191919;--text-primary:#efefef;
--text-secondary:#9c9c9c;--grid:#303030;--axis:#474747;--border:rgba(255,255,255,.10);--s1:#338ced;--s2:#e76624;--s3:#00a888;--s4:#d28e05;--track:#0f4a96}}
:root[data-theme="dark"] .viz-root{color-scheme:dark;--page:#0b0b0b;--surface-1:#191919;--text-primary:#efefef;--text-secondary:#9c9c9c;--grid:#303030;
--axis:#474747;--border:rgba(255,255,255,.10);--s1:#338ced;--s2:#e76624;--s3:#00a888;--s4:#d28e05;--track:#0f4a96}
body{margin:0}*{box-sizing:border-box}.scroll{overflow-x:auto}.viz-root{overflow-x:clip}@media(max-width:600px){.viz-root{padding:14px}.big{font-size:40px}header{flex-wrap:wrap}}.viz-root{font:14px/1.45 system-ui,-apple-system,"Segoe UI",sans-serif;background:var(--page);color:var(--text-primary);padding:28px;min-height:100vh;box-sizing:border-box}
header{display:flex;justify-content:space-between;gap:16px;align-items:flex-start;max-width:1180px;margin:0 auto 8px}
h1{font-size:22px;margin:0 0 4px;font-weight:600}h2{font-size:17px;margin:28px 0 12px;font-weight:600}h3{font-size:14px;margin:0 0 10px;font-weight:600}
section,footer{max-width:1180px;margin:0 auto}.muted,.note,.why{color:var(--text-secondary)}.note,.why{font-size:12px}
.card,.tile,.hero{background:var(--surface-1);border:1px solid var(--border);border-radius:12px;padding:16px;margin-bottom:14px}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(200px,100%),1fr));gap:14px}.tile{margin:0}.grid2{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(420px,100%),1fr));gap:14px;margin-top:14px}
.lab{color:var(--text-secondary);font-size:12px}.num{font-size:26px;font-weight:600;margin:2px 0}.big{font-size:52px;font-weight:600;line-height:1.1}
button{font:inherit;background:var(--surface-1);color:var(--text-primary);border:1px solid var(--border);border-radius:8px;padding:6px 10px;cursor:pointer}
.chart{width:100%;height:auto;display:block}.tick,.val{font-size:11px;fill:var(--text-secondary);font-variant-numeric:tabular-nums}.val{fill:var(--text-primary)}
.grid{stroke:var(--grid);stroke-width:1}.axis{stroke:var(--axis);stroke-width:1}.cross{stroke:var(--axis);stroke-width:1}
.mark.s1{fill:var(--s1)}.mark.s2{fill:var(--s2)}.mark:hover,.mark:focus{opacity:.8;outline:none}
.line{fill:none;stroke-width:2;stroke-linejoin:round;stroke-linecap:round}.line.s1{stroke:var(--s1)}.line.s2{stroke:var(--s2)}.line.s3{stroke:var(--s3)}.line.s4{stroke:var(--s4)}
.dot{stroke:var(--surface-1);stroke-width:2}.dot.s1{fill:var(--s1)}.dot.s2{fill:var(--s2)}.dot.s3{fill:var(--s3)}.dot.s4{fill:var(--s4)}
.legend{display:flex;flex-wrap:wrap;gap:14px;margin:0 0 8px;font-size:12px;color:var(--text-secondary)}.key{display:inline-flex;align-items:center;gap:6px}
.sw{width:10px;height:10px;border-radius:3px;display:inline-block}.sw.s1{background:var(--s1)}.sw.s2{background:var(--s2)}.sw.s3{background:var(--s3)}.sw.s4{background:var(--s4)}
.wrap{position:relative}.tip{position:absolute;top:0;pointer-events:none;background:var(--surface-1);border:1px solid var(--border);border-radius:8px;padding:8px 10px;font-size:12px;box-shadow:0 2px 8px rgba(0,0,0,.12);white-space:nowrap}
table{border-collapse:collapse;width:100%;font-size:13px}th,td{text-align:left;padding:8px 6px;border-bottom:1px solid var(--grid);vertical-align:top}th{color:var(--text-secondary);font-weight:500}
td.n{font-variant-numeric:tabular-nums;text-align:right}.health th:nth-child(n+4):nth-child(-n+9){text-align:right}
.pill{display:inline-flex;align-items:center;gap:6px;font-size:12px;font-weight:600;padding:2px 8px;border-radius:999px;border:1px solid var(--border)}
.pill b{display:inline-grid;place-items:center;width:16px;height:16px;border-radius:50%;font-size:11px;color:#fff}
.pill.ok b{background:var(--good)}.pill.watch b{background:var(--warn);color:#0b0b0b}.pill.stop b{background:var(--crit)}.pill.few b{background:var(--axis)}
.meter{height:8px;border-radius:4px;background:var(--track);overflow:hidden;margin:6px 0}.meter i{display:block;height:100%;background:var(--s1);border-radius:4px}
.meter.watch i{background:var(--warn)}.meter.stop i{background:var(--crit)}ul.flat{list-style:none;padding:0;margin:0}ul.flat li{padding:4px 0}
details{margin-top:10px}summary{cursor:pointer;color:var(--text-secondary);font-size:12px}footer{margin-top:20px}
"""

JS = """
(function(){var b=document.getElementById('theme');b&&b.addEventListener('click',function(){var r=document.documentElement;
var dark=r.dataset.theme?r.dataset.theme==='dark':matchMedia('(prefers-color-scheme: dark)').matches;r.dataset.theme=dark?'light':'dark';});
var d=window.WEEKLY,svg=document.getElementById('weekly');if(!d||!svg)return;var hit=svg.querySelector('#hit'),cross=svg.querySelector('#cross'),tip=document.getElementById('tip');
function show(e){var pt=svg.createSVGPoint();pt.x=e.clientX;pt.y=e.clientY;var x=pt.matrixTransform(svg.getScreenCTM().inverse()).x,i=0,best=1e9;
d.x.forEach(function(v,k){if(Math.abs(v-x)<best){best=Math.abs(v-x);i=k;}});cross.setAttribute('x1',d.x[i]);cross.setAttribute('x2',d.x[i]);cross.setAttribute('visibility','visible');
tip.textContent='';var h=document.createElement('b');h.textContent='Week of '+d.weeks[i];tip.appendChild(h);
d.series.forEach(function(s){var row=document.createElement('div');row.textContent=s.name+': '+s.vals[i];tip.appendChild(row);});
tip.hidden=false;var w=svg.getBoundingClientRect().width;tip.style.left=Math.min(d.x[i]/640*w+12,w-150)+'px';}
hit.addEventListener('pointermove',show);hit.addEventListener('pointerleave',function(){tip.hidden=true;cross.setAttribute('visibility','hidden');});})();
"""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build", help="read the warehouse and write the dashboard page")
    b.add_argument("db", nargs="?", help="warehouse file (SQLite or DuckDB); or use --csv-dir")
    b.add_argument("--csv-dir", help="folder of CSV exports instead of a warehouse: touches.csv, and optionally deals.csv, runs.csv, assignments.csv, suppression.csv, approvals.csv")
    b.add_argument("--out", default="dashboard.html")
    b.add_argument("--client", default="GTM")
    b.add_argument("--days", type=int, default=90)
    b.add_argument("--as-of", help="YYYY-MM-DD; default today")
    b.add_argument("--budget-usd", type=float, default=0)
    b.add_argument("--config", help="JSON thresholds (see the config command)")
    b.add_argument("--json", help="also write the numbers as JSON for an agent or a scheduled check")
    b.add_argument("--play-names", help="CSV with play_id and play (or name) columns, to show names beside play ids")
    b.add_argument("--fail-on", choices=["stop", "watch"], help="exit 2 when any play is at this status or worse")
    c = sub.add_parser("config", help="write the default thresholds to a JSON file to edit")
    c.add_argument("--out", default="dashboard.json")
    a = ap.parse_args()
    if a.cmd == "config":
        pathlib.Path(a.out).write_text(json.dumps(DEFAULTS, indent=2) + "\n")
        print(f"wrote {a.out}")
        return
    global NAMES_FILE
    NAMES_FILE = getattr(a, "play_names", None)
    cfg = dict(DEFAULTS)
    if a.config:
        cfg.update({k: v for k, v in json.loads(pathlib.Path(a.config).read_text()).items() if not k.startswith("_")})
    as_of = dt.date.fromisoformat(a.as_of) if a.as_of else dt.date.today()
    if bool(a.db) == bool(a.csv_dir):
        sys.exit("give a warehouse file or --csv-dir, not both")
    con = connect_ro(a.db) if a.db else from_csv(a.csv_dir)
    s = compute(con, as_of, a.days, cfg, a.budget_usd)
    built = dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()
    pathlib.Path(a.out).write_text(render(s, a.client, pathlib.Path(a.db or a.csv_dir).name, built), encoding="utf-8")
    if a.json:
        pathlib.Path(a.json).write_text(json.dumps(s, indent=2, default=str) + "\n")
    t = s["totals"]
    print(f"wrote {a.out}: {len(s['plays'])} plays, {t['meetings']} meetings, {money(t['pipeline'])} sourced pipeline, "
          f"{t['at_risk']} needing a look, {len(s['system']['failed_runs'])} failed runs, {s['system']['approvals_pending']} approvals waiting")
    for m in s["plays"]:
        print(f"  {m['play_id']} {STATUS[m['status']][0]}: {m['status_reason']}; lift: {m['lift']['verdict']}")
    order = {"ok": 0, "few": 0, "watch": 1, "stop": 2}
    if a.fail_on and any(order[m["status"]] >= order[a.fail_on] for m in s["plays"]):
        sys.exit(2)


if __name__ == "__main__":
    main()
