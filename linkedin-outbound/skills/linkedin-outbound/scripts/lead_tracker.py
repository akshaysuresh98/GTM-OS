#!/usr/bin/env python3
"""Check the one lead table a team of outreach agents shares, and list who is due a follow-up.

Several agents working one list go wrong in the same few ways: two agents write to the same
person, a follow-up goes out after the person already answered, the same angle is used twice,
someone who asked us to stop is written to again, or a weak fit slips through to a draft. This
reads the shared table as a CSV, one row per lead, and lists every such problem. It sends
nothing, changes nothing and calls no tool.

  lead_tracker.py check --tracker leads.csv --never never.csv [--today YYYY-MM-DD]
                        [--wait 3] [--second-wait 5] [--min-score 70] [--max-follow-ups 2]
                        [--waits 3,4,7]
      leads.csv columns: name, company, profile, signal, signal_link, signal_date, score,
      status, last_message_date, follow_ups, angles_used (separated by ;), fit (optional:
      yes, no or missing).
      status is one of: found, researched, waiting for approval, sent, replied, booked,
      parked, do not contact. Each status has one owner, so one lead has one owner at a time:
      found (researcher), researched (opener), waiting for approval (a person), sent
      (follow-ups), replied (replier), booked (a person), parked and do not contact (nobody).
      never.csv: a profile, email, domain or company a row, with an optional "reason" column.
      Anyone on it may only be "do not contact". Required: the check stops without it. If nobody
      is on it yet, a person says so with one line: none,THEIR NAME,DATE

Problems: an unknown status; the same profile twice; someone on the never list in any other
status; a lead past "found" with no signal link or date; a lead at "researched" or later whose
score is under --min-score; more follow-ups than --max-follow-ups; an angle used twice with
one person; a booked lead whose fit isn't "yes".
Due list: "sent" leads whose last message is --wait days old (first follow-up), then
--second-wait days after that (second), and after the last follow-up, park. For another
rhythm give every gap at once: --waits 3,4,7 means follow-ups on day 3, 7 and 14 and sets the
maximum to three. A lead that replied is never due: a reply stops every follow-up.

Exit codes: 0 no problems (the due list may still have rows), 1 problems found, 2 bad input.
Standard library only.
"""
import argparse, csv, datetime as dt, pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import outreach_guard  # noqa: E402  (sibling script in this skill: the one reader of never-contact lists)

STATUSES = {"found": "researcher", "researched": "opener", "waiting for approval": "a person",
            "sent": "follow-ups", "replied": "replier", "booked": "a person",
            "parked": "nobody", "do not contact": "nobody"}
PAST_FOUND = {"researched", "waiting for approval", "sent", "replied", "booked"}
SCORED = {"researched", "waiting for approval", "sent"}


def day(v, who):
    try:
        return dt.date.fromisoformat((v or "").strip()[:10])
    except ValueError:
        raise ValueError(f"{who}: '{v}' is not a date (YYYY-MM-DD)")


def check(a):
    with open(a.tracker, newline="", encoding="utf-8-sig") as f:
        rows = [{(k or "").strip().lower(): (v or "").strip() for k, v in r.items()} for r in csv.DictReader(f)]
    need = {"name", "profile", "status", "signal_link", "signal_date", "score", "last_message_date", "follow_ups", "angles_used"}
    if not rows or need - set(rows[0]):
        raise ValueError("leads.csv needs columns: " + ", ".join(sorted(need)))
    never = outreach_guard.load_never(a.never)
    today = day(a.today, "--today") if a.today else dt.date.today()
    gaps = [a.wait, a.second_wait]
    if a.waits:
        try:
            gaps = [int(x) for x in a.waits.split(",")]
        except ValueError:
            raise ValueError(f"--waits '{a.waits}' should be whole days, for example 3,4,7")
        if a.max_follow_ups is None:
            a.max_follow_ups = len(gaps)
    if a.max_follow_ups is None:
        a.max_follow_ups = 2
    probs, due, seen, blind = [], [], {}, 0
    for i, r in enumerate(rows, start=2):
        who = f"row {i} {r['name'] or r['profile']}"
        st = r["status"].lower()
        if st not in STATUSES:
            probs.append(f"{who}: status '{r['status']}' is not one of {', '.join(STATUSES)}")
            continue
        p = r["profile"].lower()
        if p in seen:
            probs.append(f"{who}: same profile as row {seen[p]}; one lead, one row, one owner")
        seen[p] = i
        ids = outreach_guard.describe(r)
        barred = bool(never.hit(ids))
        blind += not never.comparable(ids)
        if barred and st != "do not contact":
            probs.append(f"{who}: on the never-contact list but status is '{st}'")
        if st in PAST_FOUND and not (r["signal_link"] and r["signal_date"]):
            probs.append(f"{who}: no signal link or date; it shouldn't have left 'found'")
        if st in SCORED:
            try:
                if float(r["score"] or 0) < a.min_score:
                    probs.append(f"{who}: score {r['score'] or 0} is under {a.min_score:g}; park it with the reason")
            except ValueError:
                raise ValueError(f"{who}: score '{r['score']}' is not a number")
        try:
            n = int(r["follow_ups"] or 0)
        except ValueError:
            raise ValueError(f"{who}: follow_ups '{r['follow_ups']}' is not a whole number")
        if n > a.max_follow_ups:
            probs.append(f"{who}: {n} follow-ups, more than {a.max_follow_ups}")
        angles = [x.strip().lower() for x in r["angles_used"].split(";") if x.strip()]
        for x in sorted({x for x in angles if angles.count(x) > 1}):
            probs.append(f"{who}: angle '{x}' used twice")
        if st == "booked" and "fit" in r and r["fit"].lower() != "yes":
            probs.append(f"{who}: booked but fit is '{r['fit'] or 'blank'}'; book only people who are interested and fit")
        if st == "sent" and r["last_message_date"] and not barred:
            quiet = (today - day(r["last_message_date"], who)).days
            gap = gaps[min(n, len(gaps) - 1)]
            if quiet >= gap:
                step = "park: no more follow-ups" if n >= a.max_follow_ups else f"follow-up {n + 1} due"
                due.append(f"{r['name'] or r['profile']:24} quiet {quiet} days · {step}")
    if blind:
        probs.append(f"{blind} lead(s) can't be compared with the never-contact list: it has only {', '.join(sorted(never.kinds))} entries. "
                     "Add a profile or company to each")
    if due:
        print("Due (drafts for a person to approve; nothing is sent from here):")
        for d in due:
            print("  " + d)
    for p in probs:
        print("  PROBLEM " + p)
    print(f"{len(rows)} lead(s); {len(due)} due; {len(probs)} problem(s).")
    return 1 if probs else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check")
    c.add_argument("--tracker", required=True)
    c.add_argument("--never", required=True, help="the never-contact list; there is no way to run without it")
    c.add_argument("--today")
    c.add_argument("--wait", type=int, default=3)
    c.add_argument("--second-wait", type=int, default=5)
    c.add_argument("--min-score", type=float, default=70)
    c.add_argument("--max-follow-ups", type=int)
    c.add_argument("--waits")
    a = ap.parse_args()
    try:
        return check(a)
    except (OSError, ValueError) as e:
        print(f"bad input: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
