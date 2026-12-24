#!/usr/bin/env python3
"""Look things up in your records, and add to them once the person has said yes.

Look (changes nothing):
  gtm_db.py clients                                    everyone, with counts
  gtm_db.py client NAME                                one client: tiers, lists, campaigns, latest lessons and sessions
  gtm_db.py companies --client NAME [--tier T1] [--limit 20]
  gtm_db.py contacts --client NAME [--tier T1] [--title finance] [--limit 20]
  gtm_db.py campaigns --client NAME [--status live]
  gtm_db.py lessons --client NAME [--category angle] [--status proven]
  gtm_db.py sessions --client NAME

Add (shows it first, and writes only when run again with the code it prints):
  gtm_db.py add-client "Name" --website ... --offer ... --icp ... --approver ...
  gtm_db.py set-client NAME --status paused            also --website, --offer, --icp, --approver, --notes
  gtm_db.py add-campaign "Name" --client NAME --angle ... --audience ... --platform ...
  gtm_db.py set-campaign "Name" --client NAME --status live --approved-by ... --launched-on 2027-01-12
  gtm_db.py log-lesson --client NAME --category angle --label ... --lesson ... --contacted 450 --replies 19
  gtm_db.py log-session --client NAME --who ... --summary ...

A lesson starts as observed. It can be logged as validated from 2 campaigns or 500 people contacted, proven
from both, and disproven from 200 people. Rates are worked out from the counts, never typed in.
Records live in gtm-data/gtm.sqlite3 here, or in your own Supabase project: see store.py.
Exit codes: 0 done, 1 nothing written yet, 2 bad input. Standard library only.
"""
import argparse
import collections
import re
import sys

import store

CATEGORIES = ["angle", "subject", "segment", "persona", "timing", "offer", "ask"]
CLIENT_FIELDS = ["website", "offer", "icp", "approver", "notes"]
CAMPAIGN_FIELDS = ["status", "angle", "audience", "platform", "platform_id", "approved_by", "launched_on"]


def slug(name):
    s = re.sub(r"[^a-z0-9]+", "-", name.lower().replace("&", " and ").replace("'", "")).strip("-")
    return s or sys.exit("That name has no letters or digits in it.")


def find_client(db, name):
    rows = db.select("gtm_clients")
    hit = [c for c in rows if name.lower() in (c["name"], c["display_name"].lower())]
    if hit:
        return hit[0]
    near = [c["name"] for c in rows if name.lower() in c["display_name"].lower() or slug(name) in c["name"]]
    print(f"No client called \"{name}\". " + (f"Did you mean {' or '.join(near)}? Use the full name." if near else
          f"There {'is' if len(rows) == 1 else 'are'} {len(rows)}: {', '.join(c['name'] for c in rows) or 'none yet. Start with add-client'}."),
          file=sys.stderr)
    sys.exit(2)


def show(row, skip=("id", "client_id", "list_id", "created_at", "extra")):
    for k, v in row.items():
        if v not in (None, "") and k not in skip:
            print(f"  {k.replace('_', ' ')}: {v}")


def rate(part, whole):
    return f"{part / whole:.1%}" if part is not None and whole else "no rate"


def cmd_clients(db, a):
    rows = db.select("gtm_clients", order="display_name")
    if not rows:
        print("No clients yet. Start with add-client.")
    for c in rows:
        n = {t: db.count(f"gtm_{t}", [("client_id", "eq", c["id"])]) for t in ("companies", "contacts", "campaigns", "lessons")}
        print(f"{c['name']} ({c['status']}): " + ", ".join(f"{v:,} {k}" for k, v in n.items()))


def cmd_client(db, a):
    c = find_client(db, a.name)
    mine = [("client_id", "eq", c["id"])]
    print(c["display_name"])
    show(c, skip=("id", "display_name", "created_at"))
    for t in ("companies", "contacts"):
        tiers = collections.Counter(r["tier"] or "no tier" for r in db.select(f"gtm_{t}", mine))
        print(f"{t}: {sum(tiers.values()):,}" + "".join(f" · {k} {v:,}" for k, v in sorted(tiers.items())))
    for r in db.select("gtm_lists", mine, "-created_at", 5):
        print(f"list: {r['name']} ({r['kind']}, {r['row_count']:,} rows, {r['created_at'][:10]})")
    for r in db.select("gtm_campaigns", mine, "-created_at", 5):
        print(f"campaign: {r['name']} ({r['status']})" + (f", {r['angle']}" if r["angle"] else ""))
    for r in db.select("gtm_lessons", mine, "-created_at", 5):
        print(f"lesson ({r['status']}): {r['label']}")
    for r in db.select("gtm_sessions", mine, "-created_at", 3):
        print(f"session {r['created_at'][:10]}, {r['who']}: {r['summary']}")


def table(db, a, name, filters, order, line):
    c = find_client(db, a.client)
    where = [("client_id", "eq", c["id"]), *[f for f in filters if f[2]]]
    total, rows = db.count(name, where), db.select(name, where, order, a.limit)
    print(f"{c['display_name']}: {len(rows)} of {total:,}")
    for r in rows:
        print("  " + " | ".join(str(x) if x not in (None, "") else "-" for x in line(r)))


def cmd_companies(db, a):
    table(db, a, "gtm_companies", [("tier", "eq", a.tier)], "-score",
          lambda r: (r["company_name"], r["domain"], r["tier"], r["score"], r["industry"], r["employee_count"]))


def cmd_contacts(db, a):
    table(db, a, "gtm_contacts", [("tier", "eq", a.tier), ("title", "like", a.title)], "company_name",
          lambda r: (r["full_name"], r["title"], r["company_name"], r["email"], r["email_status"], r["tier"]))


def cmd_campaigns(db, a):
    table(db, a, "gtm_campaigns", [("status", "eq", a.status)], "-created_at",
          lambda r: (r["name"], r["status"], r["platform"], r["angle"], r["launched_on"], r["approved_by"]))


def cmd_lessons(db, a):
    table(db, a, "gtm_lessons", [("status", "eq", a.status), ("category", "eq", a.category)], "-created_at",
          lambda r: (f"[{r['status']}] {r['category']}: {r['label']}", r["lesson"],
                     f"{rate(r['replies'], r['contacted'])} replied of {r['contacted']}" if r["contacted"] else "no numbers",
                     r["next_step"]))


def cmd_sessions(db, a):
    table(db, a, "gtm_sessions", [], "-created_at", lambda r: (r["created_at"][:10], r["who"], r["summary"], r["files"]))


def write(db, a, head, name, row, row_id=None):
    print(f"{head}, in {db.place}:")
    show(row)
    if not store.agreed(db, a.yes, name, row_id, row):
        return 1
    if row_id:
        db.update(name, row_id, row)
    else:
        db.insert(name, [row])
    print("\nWritten.")
    return 0


def picked(a, names):
    return {n: getattr(a, n) for n in names if getattr(a, n) is not None}


def cmd_add_client(db, a):
    row = {"name": slug(a.name), "display_name": a.name.strip(), "status": "active", **picked(a, CLIENT_FIELDS)}
    if db.count("gtm_clients", [("name", "eq", row["name"])]):
        sys.exit(f"{row['name']} is there already. Use set-client to change it.")
    return write(db, a, "New client", "gtm_clients", row)


def cmd_set_client(db, a):
    c, row = find_client(db, a.name), picked(a, ["status", *CLIENT_FIELDS])
    row or sys.exit("Say what to change, for example --status paused.")
    return write(db, a, f"Change {c['display_name']}", "gtm_clients", row, c["id"])


def cmd_add_campaign(db, a):
    c = find_client(db, a.client)
    if db.count("gtm_campaigns", [("client_id", "eq", c["id"]), ("name", "eq", a.name)]):
        sys.exit("That campaign is there already. Use set-campaign to change it.")
    row = {"client_id": c["id"], "name": a.name, "status": "draft", **picked(a, CAMPAIGN_FIELDS)}
    return write(db, a, f"New campaign for {c['display_name']}", "gtm_campaigns", row) if approved(row) else 2


def cmd_set_campaign(db, a):
    c = find_client(db, a.client)
    old = db.select("gtm_campaigns", [("client_id", "eq", c["id"]), ("name", "eq", a.name)])
    old or sys.exit(f"{c['display_name']} has no campaign called \"{a.name}\".")
    row = picked(a, CAMPAIGN_FIELDS)
    row or sys.exit("Say what to change, for example --status paused.")
    return write(db, a, f"Change {a.name}", "gtm_campaigns", row, old[0]["id"]) if approved({**old[0], **row}) else 2


def approved(row):
    if row["status"] == "live" and not row.get("approved_by"):
        print("A live campaign needs --approved-by with the name of the person who said yes to the launch.", file=sys.stderr)
        return False
    return True


def cmd_log_lesson(db, a):
    c = find_client(db, a.client)
    many, runs = (a.contacted or 0) >= 500, a.campaigns >= 2
    enough = {"observed": True, "validated": many or runs, "proven": many and runs, "disproven": (a.contacted or 0) >= 200}
    if not enough[a.status]:
        sys.exit(f"Not enough behind it for \"{a.status}\": {a.campaigns} campaign(s), {a.contacted or 0} people contacted. "
                 "Validated needs 2 campaigns or 500 people, proven needs both, disproven needs 200 people. Log it as observed.")
    for part in ("replies", "positive_replies", "meetings"):
        if (getattr(a, part) or 0) > (a.contacted or 0):
            sys.exit(f"{part.replace('_', ' ')} is more than the people contacted. Check the numbers.")
    row = {"client_id": c["id"], "campaigns": a.campaigns, "status": a.status,
           **picked(a, ["category", "label", "lesson", "contacted", "replies", "positive_replies", "meetings", "next_step", "logged_by"])}
    if a.replies is not None and a.contacted:
        print(f"Reply rate: {rate(a.replies, a.contacted)}" +
              (f", positive {rate(a.positive_replies, a.contacted)}" if a.positive_replies is not None else ""))
    return write(db, a, f"New lesson for {c['display_name']}", "gtm_lessons", row)


def cmd_log_session(db, a):
    c = find_client(db, a.client)
    return write(db, a, f"Work log for {c['display_name']}", "gtm_sessions",
                 {"client_id": c["id"], **picked(a, ["who", "summary", "files"])})


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    def add(name, run, client=True, writes=False, limit=False, **flags):
        p = sub.add_parser(name)
        if client:
            p.add_argument("--client", required=True)
        if limit:
            p.add_argument("--limit", type=int, default=20)
        if writes:
            p.add_argument("--yes", metavar="CODE", help="the code the preview printed, once the person has said yes to it")
        for f, kw in flags.items():
            p.add_argument("--" + f.replace("_", "-"), **kw)
        p.set_defaults(run=run)
        return p

    text, count = {}, {"type": int}
    add("clients", cmd_clients, client=False)
    add("client", cmd_client, client=False).add_argument("name")
    add("companies", cmd_companies, limit=True, tier=text)
    add("contacts", cmd_contacts, limit=True, tier=text, title=text)
    add("campaigns", cmd_campaigns, limit=True, status=text)
    add("lessons", cmd_lessons, limit=True, status=text, category={"choices": CATEGORIES})
    add("sessions", cmd_sessions, limit=True)
    client_flags = {f: text for f in CLIENT_FIELDS}
    campaign_flags = {**{f: text for f in CAMPAIGN_FIELDS}, "status": {"choices": ["draft", "review", "live", "paused", "done"]}}
    add("add-client", cmd_add_client, client=False, writes=True, **client_flags).add_argument("name")
    add("set-client", cmd_set_client, client=False, writes=True, status={"choices": ["active", "paused", "ended"]},
        **client_flags).add_argument("name")
    add("add-campaign", cmd_add_campaign, writes=True, **campaign_flags).add_argument("name")
    add("set-campaign", cmd_set_campaign, writes=True, **campaign_flags).add_argument("name")
    add("log-lesson", cmd_log_lesson, writes=True, category={"choices": CATEGORIES, "required": True}, label={"required": True},
        lesson={"required": True}, status={"choices": ["observed", "validated", "proven", "disproven"], "default": "observed"},
        campaigns={"type": int, "default": 1}, contacted=count, replies=count, positive_replies=count, meetings=count,
        next_step=text, logged_by=text)
    add("log-session", cmd_log_session, writes=True, who={"required": True}, summary={"required": True}, files=text)
    a = ap.parse_args(argv)
    return a.run(store.connect(), a) or 0


if __name__ == "__main__":
    sys.exit(main())
