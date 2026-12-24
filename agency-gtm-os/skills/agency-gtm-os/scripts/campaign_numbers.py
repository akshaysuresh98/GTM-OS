#!/usr/bin/env python3
"""Read campaign results, keep a dated copy, and say how each campaign is moving.

  campaign_numbers.py pull --client tallowmere --platform instantly     read-only, from the sending tool
  campaign_numbers.py add export.csv --client tallowmere --platform emailbison --date 2027-01-18
                                                                        the same from a file you exported
  campaign_numbers.py trend --client tallowmere [--limits limits.json]  the latest numbers, what moved, what to look at

pull works with instantly, lemlist and smartlead. It only reads. The key comes from the environment or a .env
file here: INSTANTLY_API_KEY_TALLOWMERE first, then INSTANTLY_API_KEY. Keys are never printed or saved.
add takes any CSV with a campaign column and at least one of: contacted, sent, replies, positive, bounced,
unsubscribed. Both write one small CSV per day under clients/<client>/reports/numbers/ and nothing else.

Reply rate is people who replied out of people contacted, without automatic replies where the tool says so.
trend proposes: too early, look now, stop, keep or scale. It changes nothing; pausing is a person's click.
--limits is a JSON file with any of: enough 200, bounce_max 0.03, optout_max 0.02, positive_stop 0.01,
stop_after 500, positive_scale 0.05 (the starting values).
Exit codes: 0 done, 1 trend found something to look at now, 2 bad input or the tool said no. Standard library only.
"""
import argparse
import base64
import datetime
import json
import os
import pathlib
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

import fields
import store

COLUMNS = ["date", "platform", "campaign_id", "campaign", "status", "contacted", "sent", "replies", "positive", "bounced", "unsubscribed"]
COUNTS = COLUMNS[5:]
NAMES = {"campaign": ["campaign", "campaign name", "name"], "campaign_id": ["campaign id", "id"], "status": ["status", "campaign status"],
         "contacted": ["contacted", "leads contacted", "total leads contacted", "contacted count", "people contacted"],
         "sent": ["sent", "emails sent", "emails sent count"], "replies": ["replies", "replied", "unique replies", "unique replies per contact", "reply count"],
         "positive": ["positive", "positive replies", "interested"], "bounced": ["bounced", "bounces", "bounced count"],
         "unsubscribed": ["unsubscribed", "unsubscribes", "opt outs", "unsubscribed count"]}
LIMITS = {"enough": 200, "bounce_max": 0.03, "optout_max": 0.02, "positive_stop": 0.01, "stop_after": 500, "positive_scale": 0.05}
STATUS = {"instantly": {0: "draft", 1: "active", 2: "paused", 3: "completed", 4: "running subsequences", -1: "accounts unhealthy",
                        -2: "bounce protect", -99: "account suspended"}}


def whole(v):
    n = fields.number(v)
    return int(n) if n is not None else 0


class Stay(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a):
        return None                                           # a key never follows a redirect to another address


def get(url, headers=None):
    """One read. The address can hold a key, so an error never repeats it."""
    host = urllib.parse.urlsplit(url).hostname
    req = urllib.request.Request(url, headers={"User-Agent": "campaign-numbers/1.0", **(headers or {})})
    try:
        with urllib.request.build_opener(Stay).open(req, timeout=30) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        hint = {401: ": the key isn't valid", 402: ": the plan has lapsed", 403: ": the key may not read this", 429: ": too many calls, try later"}
        raise SystemExit(f"{host} answered {e.code}{hint.get(e.code, '')}. Nothing was saved.")
    except (urllib.error.URLError, TimeoutError, ValueError) as e:
        raise SystemExit(f"No usable answer from {host} ({type(e).__name__}). Nothing was saved.")


def instantly(key, days):
    for c in get("https://api.instantly.ai/api/v2/campaigns/analytics", {"Authorization": f"Bearer {key}"}):
        yield {"campaign_id": c.get("campaign_id"), "campaign": c.get("campaign_name"),
               "status": STATUS["instantly"].get(c.get("campaign_status"), c.get("campaign_status")), "contacted": c.get("contacted_count"),
               "sent": c.get("emails_sent_count"), "replies": c.get("reply_count_unique"), "positive": c.get("total_opportunities"),
               "bounced": c.get("bounced_count"), "unsubscribed": c.get("unsubscribed_count")}


def lemlist(key, days):
    head = {"Authorization": "Basic " + base64.b64encode(f":{key}".encode()).decode()}
    now = datetime.datetime.now(datetime.timezone.utc)
    window = urllib.parse.urlencode({"startDate": (now - datetime.timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%S.000Z"),
                                     "endDate": now.strftime("%Y-%m-%dT%H:%M:%S.000Z")})
    got = get("https://api.lemlist.com/api/campaigns?version=v2&limit=100&sortBy=createdAt&sortOrder=desc", head)
    if len(got) == 100:
        print("Lemlist hands over 100 campaigns at a time. These are the newest 100; older ones aren't here.")
    for c in got:
        s = get(f"https://api.lemlist.com/api/v2/campaigns/{c['_id']}/stats?{window}", head)
        yield {"campaign_id": c["_id"], "campaign": c.get("name"), "status": c.get("status"), "contacted": s.get("nbLeadsReached"),
               "sent": s.get("messagesSent"), "replies": s.get("nbLeadsAnswered"), "positive": s.get("nbLeadsInterested"),
               "bounced": s.get("messagesBounced"), "unsubscribed": s.get("nbLeadsUnsubscribed")}


def smartlead(key, days):
    base, q = "https://server.smartlead.ai/api/v1/campaigns", "?" + urllib.parse.urlencode({"api_key": key})
    for c in get(base + q):
        s = get(f"{base}/{int(c['id'])}/analytics{q}")
        if s:
            yield {"campaign_id": c["id"], "campaign": c.get("name"), "status": c.get("status"), "contacted": s.get("unique_sent_count"),
                   "sent": s.get("sent_count"), "replies": s.get("reply_count"), "positive": (s.get("campaign_lead_stats") or {}).get("interested"),
                   "bounced": s.get("bounce_count"), "unsubscribed": s.get("unsubscribed_count")}


PLATFORMS = {"instantly": instantly, "lemlist": lemlist, "smartlead": smartlead}


def folder(client):
    re.fullmatch(r"[a-z0-9][a-z0-9-]*", client) or sys.exit("Give the client's folder name, such as tallowmere.")
    return pathlib.Path("clients") / client / "reports" / "numbers"


def save(client, platform, date, rows):
    rows = [{**{c: r.get(c) if r.get(c) is not None else "" for c in COLUMNS}, "date": date, "platform": platform,
             **{c: whole(r[c]) if r.get(c) not in (None, "") else "" for c in COUNTS}} for r in rows]
    if not rows:
        print("No campaigns came back, so nothing was saved.")
        return 0
    where = folder(client)
    where.mkdir(parents=True, exist_ok=True)
    f = where / f"{date}-{platform}.csv"
    fields.write_csv(f, rows, COLUMNS)
    print(f"{len(rows)} campaigns saved in {f}.")
    return 0


def cmd_pull(a):
    store.load_env()
    names = [f"{a.platform.upper()}_API_KEY_{re.sub(r'[^A-Z0-9]', '_', a.client.upper())}", f"{a.platform.upper()}_API_KEY"]
    name = next((n for n in names if os.environ.get(n)), None)
    if not name:
        print(f"No key found. Put {names[0]} in .env here, or export the numbers from the tool and use add.", file=sys.stderr)
        return 2
    print(f"Reading {a.platform} with {name}.")
    if name == names[1]:
        print(f"That key isn't named for {a.client}: check that these are their campaigns.")
    return save(a.client, a.platform, a.date, list(PLATFORMS[a.platform](os.environ[name], a.days)))


def cmd_add(a):
    raw, headers = fields.read_csv(a.csv)
    theirs = {fields.key(h): h for h in headers}
    mapping = {ours: next((theirs[n] for n in names if n in theirs), None) for ours, names in NAMES.items()}
    if not mapping["campaign"] or not any(mapping[c] for c in COUNTS):
        print(f"{a.csv} needs a campaign column and at least one of: {', '.join(COUNTS)}.", file=sys.stderr)
        return 2
    return save(a.client, a.platform, a.date, [{ours: r.get(h) for ours, h in mapping.items() if h} for r in raw])


def verdict(r, limits):
    n = r["contacted"]
    if n == "":
        return "can't tell", "the file doesn't say how many people were contacted"
    if n < limits["enough"]:
        return "too early", f"{n} contacted; wait for {limits['enough']}"
    if r["bounced"] != "" and r["bounced"] / n > limits["bounce_max"]:
        return "look now", f"{r['bounced'] / n:.1%} bounced, over {limits['bounce_max']:.0%}: pause it and check the list"
    if r["unsubscribed"] != "" and r["unsubscribed"] / n > limits["optout_max"]:
        return "look now", f"{r['unsubscribed'] / n:.1%} opted out, over {limits['optout_max']:.0%}: wrong people or wrong message"
    if r["positive"] == "":
        return "keep", "positive replies aren't in the file, so this can't say stop or scale"
    p = r["positive"] / n
    if p < limits["positive_stop"] and n < limits["stop_after"]:
        return "keep", f"{p:.1%} positive so far, which is low; decide at {limits['stop_after']} contacted"
    if p < limits["positive_stop"]:
        return "stop", f"{p:.1%} positive, under {limits['positive_stop']:.0%}"
    if p > limits["positive_scale"]:
        return "scale", f"{p:.1%} positive, over {limits['positive_scale']:.0%}"
    return "keep", f"{p:.1%} positive"


def cmd_trend(a):
    limits = dict(LIMITS)
    if a.limits:
        mine = json.loads(pathlib.Path(a.limits).read_text(encoding="utf-8"))
        set(mine) <= set(LIMITS) or sys.exit("Limits can be: " + ", ".join(LIMITS))
        limits.update(mine)
    seen = {}
    for f in sorted(folder(a.client).glob("*.csv")):
        for r in fields.read_csv(f)[0]:
            r.update({c: int(r[c]) if r.get(c) else "" for c in COUNTS})
            seen.setdefault((r["platform"], r["campaign_id"] or r["campaign"]), {})[r["date"]] = r
    if not seen:
        print(f"No numbers for {a.client} yet. Use pull, or add with an export.", file=sys.stderr)
        return 2
    look = 0
    for days in seen.values():
        dates = sorted(days)
        now, before = days[dates[-1]], days[dates[-2]] if len(dates) > 1 else None
        call, why = verdict(now, limits)
        look += call in ("look now", "stop")
        rate = f", {now['replies'] / now['contacted']:.1%} replied" if now["replies"] != "" and now["contacted"] else ""
        print(f"{now['campaign']} ({now['platform']}, {now['status'] or 'status unknown'}, {now['date']})")
        print(f"  {now['contacted'] if now['contacted'] != '' else '?'} contacted{rate}. {call.capitalize()}: {why}.")
        if before:
            moved = [f"{c} {now[c] - before[c]:+,}" for c in COUNTS if now[c] != "" and before[c] != "" and now[c] != before[c]]
            print(f"  Since {dates[-2]}: " + (", ".join(moved) or "nothing moved"))
    print("\nThese limits are starting points. Set them from the client's own past campaigns, and let a person pause or scale.")
    return 1 if look else 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    today = datetime.date.today().isoformat()
    for name, run in (("pull", cmd_pull), ("add", cmd_add), ("trend", cmd_trend)):
        p = sub.add_parser(name)
        p.add_argument("--client", required=True, help="the client's folder name")
        p.set_defaults(run=run)
        if name == "trend":
            p.add_argument("--limits")
            continue
        if name == "add":
            p.add_argument("csv")
        else:
            p.add_argument("--days", type=int, default=365, help="how far back lemlist counts")
        p.add_argument("--platform", required=True, **({"choices": sorted(PLATFORMS)} if name == "pull" else {}))
        p.add_argument("--date", default=today, type=lambda d: datetime.date.fromisoformat(d).isoformat())
    a = ap.parse_args(argv)
    try:
        return a.run(a) or 0
    except (OSError, ValueError) as e:
        print(f"Can't go on: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
