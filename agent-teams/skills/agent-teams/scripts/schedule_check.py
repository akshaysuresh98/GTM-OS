#!/usr/bin/env python3
"""Check a team's scheduled agent jobs before they run, log each run, and report what ran.

An agent that works on a schedule needs the same gates as one you watch: a named owner, a
named approver for anything that writes or spends, output that waits for a person instead of
going out, a spending cap, and a record of every run. This script checks that list, keeps the
run log and reads it. It schedules nothing and runs nothing.

  schedule_check.py lint --jobs jobs.csv
      columns: name, cadence, kind, command, owner, shared_with, output, approver, budget_cap, after
      cadence: daily, weekdays, weekly:Mon (any day), monthly, or a five-field cron line.
      kind: read (reads and reports), writes (changes a record), gate (sends or publishes once
      approved), paid (spends credits or money), network (calls an outside service).
      writes, gate and paid jobs need output "review" and a named approver; paid jobs need a
      budget_cap above 0; network jobs need a named approver. Owners and approvers must be
      people, not "agent" or "team". after names the job whose output this one takes: it must
      exist, run at least as often, and the hand-offs must not loop.
  schedule_check.py log --log runs.jsonl --job NAME --exit 0 [--blocked] [--cost 1.20] [--ts ISO]
      appends one line: time, job, exit code, blocked or not, cost. Never the job's output.
  schedule_check.py report --log runs.jsonl [--jobs jobs.csv] [--today YYYY-MM-DD]
      runs per job: how many, failed, blocked, last run; scheduled jobs that MISSED their window;
      HAND-OFF where a job ran on a day its upstream job failed or was blocked; OVER BUDGET where
      one run cost more than the job's budget_cap; STOP where a job's last two runs both failed,
      so a person looks before it runs again.

Exit codes: 0 ok, 1 a problem in the list (lint) or a missed, failing, over-budget or broken
hand-off job (report), 2 bad input. Standard library only.
"""
import argparse, csv, json, re, sys
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

NOT_PEOPLE = {"agent", "ai", "bot", "claude", "codex", "grok", "gpt", "team", "everyone", "system",
              "auto", "me", "owner", ""}
DAYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
KINDS = {"read", "writes", "gate", "paid", "network"}


def person(s):
    words = re.findall(r"[a-z]+", (s or "").lower())
    return bool(words) and not all(w in NOT_PEOPLE for w in words)


def cadence_ok(c):
    c = (c or "").strip().lower()
    if c in ("daily", "weekdays", "monthly"):
        return True
    if c.startswith("weekly:") and c[7:10] in DAYS:
        return True
    return len(c.split()) == 5 and all(re.fullmatch(r"[\d*/,\-]+", f) for f in c.split())


def window_days(c):
    c = (c or "").strip().lower()
    return {"daily": 1, "weekdays": 3, "monthly": 31}.get(c, 7 if c.startswith("weekly:") else None)


def money(s):
    try:
        return float((s or "").replace(",", "").strip() or 0)
    except ValueError:
        return None


def read_jobs(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = [{(k or "").strip().lower(): (v or "").strip() for k, v in r.items()} for r in csv.DictReader(f)]
    need = {"name", "cadence", "kind", "owner", "output", "approver"}
    if not rows or not need <= set(rows[0]):
        raise ValueError("the job list needs at least: " + ", ".join(sorted(need)))
    return rows


def lint(jobs):
    problems = []
    names = [j["name"] for j in jobs]
    for n in {x for x in names if names.count(x) > 1}:
        problems.append(f"{n}: the name is used twice; hand-offs and the run log need unique names")
    for j in jobs:
        n, kind, out = j["name"] or "(no name)", j.get("kind", "").lower(), j.get("output", "").lower()
        if kind not in KINDS:
            problems.append(f"{n}: kind '{j.get('kind')}' is not one of {', '.join(sorted(KINDS))}")
            continue
        if not cadence_ok(j.get("cadence")):
            problems.append(f"{n}: cadence '{j.get('cadence')}' is not daily, weekdays, weekly:Day, monthly or cron")
        if not person(j.get("owner")):
            problems.append(f"{n}: owner must be a named person")
        if out not in ("review", "report"):
            problems.append(f"{n}: output must be review or report")
        if kind in ("writes", "gate", "paid"):
            if out != "review":
                problems.append(f"{n}: a {kind} job's output waits for review, not straight out")
            if not person(j.get("approver")):
                problems.append(f"{n}: a {kind} job needs a named approver")
        if kind == "network" and not person(j.get("approver")):
            problems.append(f"{n}: a network job needs a named approver")
        cap = money(j.get("budget_cap"))
        if kind == "paid" and not (cap and cap > 0):
            problems.append(f"{n}: a paid job needs a budget_cap above 0 per run")
    byname = {j["name"]: j for j in jobs}
    for n, j in byname.items():
        up = j.get("after", "")
        if not up:
            continue
        if up not in byname:
            problems.append(f"{n}: hands off from '{up}', which is not in the list")
            continue
        wu, wd = window_days(byname[up].get("cadence")), window_days(j.get("cadence"))
        if wu and wd and wu > wd:
            problems.append(f"{n}: runs more often than '{up}', so most runs get no new hand-off")
        seen, cur = {n}, up
        while cur in byname and byname[cur].get("after"):
            cur = byname[cur]["after"]
            if cur in seen:
                problems.append(f"{n}: the hand-offs loop back to it")
                break
            seen.add(cur)
    return problems


def cmd_lint(a):
    jobs = read_jobs(a.jobs)
    problems = lint(jobs)
    print(f"{len(jobs)} scheduled job(s); {len(problems)} problem(s)")
    for p in problems:
        print("  PROBLEM " + p)
    if not problems:
        print("Each job has a named owner, an approver where needed, a cap on spend and output that waits for a person.")
    return 1 if problems else 0


def cmd_log(a):
    ts = a.ts or datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    datetime.fromisoformat(ts)
    rec = {"ts": ts, "job": a.job, "exit": a.exit, "blocked": bool(a.blocked)}
    if a.cost is not None:
        rec["cost"] = a.cost
    p = Path(a.log)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec) + "\n")
    print(f"logged {a.job}: exit {a.exit}{' (blocked)' if a.blocked else ''}")
    return 0


def day(e):
    return datetime.fromisoformat(e["ts"]).date()


def cmd_report(a):
    p = Path(a.log)
    if not p.exists():
        print(f"no run log at {p}", file=sys.stderr)
        return 2
    runs = defaultdict(list)
    for line in p.read_text(encoding="utf-8").splitlines():
        if line.strip():
            e = json.loads(line)
            runs[e["job"]].append(e)
    today = date.fromisoformat(a.today) if a.today else date.today()
    bad = 0
    print(f"{'job':32} {'runs':>5} {'failed':>7} {'blocked':>8}  last run")
    for job, es in sorted(runs.items()):
        failed = sum(1 for e in es if e.get("exit") not in (0, None) and not e.get("blocked"))
        blocked = sum(1 for e in es if e.get("blocked"))
        bad += 1 if failed or blocked else 0
        print(f"{job[:32]:32} {len(es):>5} {failed:>7} {blocked:>8}  {max(e['ts'] for e in es)}")
    for job, es in sorted(runs.items()):
        last2 = sorted(es, key=lambda e: e["ts"])[-2:]
        if len(last2) == 2 and all(e.get("exit") not in (0, None) and not e.get("blocked") for e in last2):
            bad += 1
            print(f"  STOP {job}: failed twice in a row; a person looks before it runs again")
    if a.jobs:
        jobs = read_jobs(a.jobs)
        byname = {j["name"]: j for j in jobs}
        for n, j in byname.items():
            w = window_days(j.get("cadence"))
            last = max((day(e) for e in runs.get(n, [])), default=None)
            if w and (last is None or today - last > timedelta(days=w)):
                bad += 1
                print(f"  MISSED {n}: {j['cadence']} job, last ran {last or 'never'}")
            cap = money(j.get("budget_cap"))
            for e in runs.get(n, []):
                if cap and e.get("cost") is not None and e["cost"] > cap:
                    bad += 1
                    print(f"  OVER BUDGET {n} on {day(e)}: cost {e['cost']} against a cap of {cap}")
            up = byname.get(j.get("after", ""))
            if up:
                bad_days = {day(e) for e in runs.get(up["name"], []) if e.get("blocked") or e.get("exit") not in (0, None)}
                for d in sorted(bad_days & {day(e) for e in runs.get(n, [])}):
                    bad += 1
                    print(f"  HAND-OFF {n} ran on {d} after '{up['name']}' failed or was blocked that day")
    print("All runs ok." if not bad else f"{bad} item(s) need a look: failed, blocked, missed, stopped, over budget or broken hand-off.")
    return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("lint")
    p.add_argument("--jobs", required=True)
    p = sp.add_parser("log")
    p.add_argument("--log", required=True)
    p.add_argument("--job", required=True)
    p.add_argument("--exit", type=int, required=True)
    p.add_argument("--blocked", action="store_true")
    p.add_argument("--cost", type=float)
    p.add_argument("--ts")
    p = sp.add_parser("report")
    p.add_argument("--log", required=True)
    p.add_argument("--jobs")
    p.add_argument("--today")
    a = ap.parse_args()
    try:
        return {"lint": cmd_lint, "log": cmd_log, "report": cmd_report}[a.cmd](a)
    except (OSError, ValueError, KeyError) as e:
        print(f"bad input: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
