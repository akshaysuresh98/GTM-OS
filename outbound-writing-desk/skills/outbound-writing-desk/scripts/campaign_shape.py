#!/usr/bin/env python3
"""Check the shape of an outbound campaign before anyone writes a word: channels, order, waits and stops.

  campaign_shape.py check plan.csv --people 140 [--connected]
      plan.csv columns: step, day (0 is the first), channel (email, linkedin, call), action (send for email,
      invite or message for linkedin, call for call), only_if (what has to be true to take this step, such as
      "invite accepted and no reply"), purpose (the one thing this step is for).
      --people: how many people get it. --connected: all of them are LinkedIn connections already.

It lists: a step that isn't stopped by a reply; a LinkedIn message to someone who hasn't accepted; emails under
three days apart; two messages on one day (an email after an unanswered call is fine); a step with no purpose, or
the same one twice; over three emails, two LinkedIn messages or five steps that ask for attention; a campaign
longer than 21 days; calls planned for more than 50 people; and a list over 200 that should be split.
These are starting rules. Where your own past campaigns say otherwise, follow them and write down why.

Exit codes: 0 the shape holds, 1 something to fix, 2 bad input. Standard library only. It sends nothing.
"""
import argparse, csv, math, re, sys

NEED = ["step", "day", "channel", "action", "only_if", "purpose"]
ACTIONS = {"email": {"send"}, "linkedin": {"invite", "message"}, "call": {"call"}}
WEEKLY_INVITES = 80     # the ceiling in compliance-and-safety.md


def read(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = [{(k or "").strip().lower(): (v or "").strip() for k, v in r.items() if not isinstance(v, list)} for r in csv.DictReader(f)]
    if not rows or set(NEED) - set(rows[0]):
        raise ValueError(f"{path} needs at least one row and the columns: {', '.join(NEED)}")
    last = 0
    for r in rows:
        r["channel"], r["action"] = r["channel"].lower(), r["action"].lower()
        if r["action"] not in ACTIONS.get(r["channel"], ()):
            raise ValueError(f"step {r['step']}: '{r['channel']} {r['action']}' isn't one of email send, linkedin invite, linkedin message, call call")
        if not r["day"].isdigit():
            raise ValueError(f"step {r['step']}: day has to be a whole number, not '{r['day']}'")
        r["day"] = int(r["day"])
        if r["day"] < last:
            raise ValueError(f"step {r['step']}: day {r['day']} comes before the step above it; put the steps in order")
        last = r["day"]
    return rows


def check(a):
    if a.people < 1:
        raise ValueError("--people has to be at least 1")
    rows, probs, purposes = read(a.plan), [], {}
    prev = prev_email = None
    invited = False
    for i, r in enumerate(rows):
        me, when = f"step {r['step']}", r["only_if"].lower()
        if i and "no reply" not in when:
            probs.append(f"{me}: only_if doesn't say \"no reply\"; an answer on any channel stops everything")
        if r["channel"] == "linkedin" and r["action"] == "message" and not a.connected:
            if not invited:
                probs.append(f"{me}: a LinkedIn message with no invite before it; only connections can get one")
            elif not re.search(r"(?<!not )\baccepted\b", when):
                probs.append(f"{me}: only_if has to say the invite was accepted")
        if r["channel"] == "email":
            if prev_email is not None and r["day"] - prev_email < 3:
                gap = r["day"] - prev_email
                probs.append(f"{me}: {gap} day{'' if gap == 1 else 's'} after the email before; leave at least three")
            prev_email = r["day"]
        if prev and r["day"] == prev["day"] and not (prev["channel"] == "call" and r["channel"] == "email"):
            probs.append(f"{me}: same day as step {prev['step']}; one channel a day")
        if not r["purpose"]:
            probs.append(f"{me}: no purpose; if you can't name one, drop the step")
        elif r["purpose"].lower() in purposes:
            probs.append(f"{me}: same purpose as step {purposes[r['purpose'].lower()]}; bring something new or drop it")
        else:
            purposes[r["purpose"].lower()] = r["step"]
        invited = invited or r["action"] == "invite"
        prev = r
    count = {k: sum(r["channel"] == c and r["action"] == x for r in rows) for k, c, x in
             (("emails", "email", "send"), ("LinkedIn messages", "linkedin", "message"), ("calls", "call", "call"))}
    if count["emails"] > 3:
        probs.append(f"{count['emails']} emails; three is the most, so make the ones you have better")
    if count["LinkedIn messages"] > 2:
        probs.append(f"{count['LinkedIn messages']} LinkedIn messages; two is the most")
    if sum(count.values()) > 5:
        probs.append(f"{sum(count.values())} steps ask for attention; five is the most")
    if rows[-1]["day"] > 21:
        probs.append(f"ends on day {rows[-1]['day']}; finish inside 21 and say you're stopping")
    if count["calls"] and a.people > 50:
        probs.append(f"calls planned for {a.people} people; keep them for the 50 or fewer worth the hours")
    if a.people > 200:
        probs.append(f"{a.people} people is more than one campaign; split by event, sector or size, so each reads as written for them")
    for p in probs:
        print("  FIX " + p)
    if invited:
        weeks = math.ceil(a.people / WEEKLY_INVITES)
        print(f"  NOTE {a.people} invites take {weeks} week{'' if weeks == 1 else 's'} at {WEEKLY_INVITES} a week per sender. Start people in batches, each on its own day 0.")
    print(f"{len(rows)} step(s) over {rows[-1]['day']} day(s) for {a.people} people: " +
          (f"{len(probs)} to fix before anyone writes." if probs else "the shape holds. A person picks who gets it and approves every message."))
    return 1 if probs else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = ap.add_subparsers(dest="cmd", required=True)
    p = s.add_parser("check"); p.add_argument("plan"); p.add_argument("--people", type=int, required=True); p.add_argument("--connected", action="store_true")
    a = ap.parse_args()
    try:
        return check(a)
    except (OSError, ValueError) as e:
        print(f"bad input: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
