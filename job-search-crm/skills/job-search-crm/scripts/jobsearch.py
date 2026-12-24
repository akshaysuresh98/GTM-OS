#!/usr/bin/env python3
"""Find, score, prepare and track job applications. The CRM is a folder of CSV files on your computer.

  python jobsearch.py start my-search                     # six tables, a profile to fill in, a list of job feeds
  python jobsearch.py find my-search                      # reads the public job feeds in feeds.csv, adds new roles once
  python jobsearch.py add my-search --company Acme --website acme.test --role "GTM Engineer" --link https://...
  python jobsearch.py score my-search                     # scores each role against profile.json, with the reason
  python jobsearch.py today my-search                     # what to work on, drafts waiting for you, follow-ups due
  python jobsearch.py draft my-search A3 --file a3.txt    # stores a draft and checks it. Nothing is sent
  python jobsearch.py approve my-search A3                # you type the id. Only a person at a keyboard can
  python jobsearch.py move my-search A3 Applied --source "Cold Apply"
  python jobsearch.py log my-search A3 email "Asked who decides"
  python jobsearch.py hubspot my-search                   # two CSV files HubSpot's importer can read
  python jobsearch.py serve my-search                     # the same CRM as a board in your browser
  python jobsearch.py practice my-practice                # a made-up search to learn on and to show people

It never applies, sends or contacts anyone. `find` reads only feeds that companies publish for this (Ashby, Lever,
Greenhouse), never LinkedIn or a page behind a sign-in. Rules match the database: see supabase/migrations/.
Standard library only.
"""
import argparse
import contextlib
import csv
import datetime as dt
import html
import http.server
import io
import json
import os
import pathlib
import re
import sys
import threading
import time
import urllib.error
import urllib.request
import webbrowser

import jobcrm

HERE = pathlib.Path(__file__).resolve()
FEEDS = {"ashby": "https://api.ashbyhq.com/posting-api/job-board/{}", "lever": "https://api.lever.co/v0/postings/{}?mode=json",
         "greenhouse": "https://boards-api.greenhouse.io/v1/boards/{}/jobs?content=true"}
FRESH_DAYS = 7
NEW_PROFILE = {
    "_note": "Your facts. Only what you can prove. The draft check refuses numbers and tools that aren't here.",
    "name": "", "titles": ["gtm engineer", "go-to-market engineer", "growth engineer", "revops engineer", "founding gtm"],
    "titles_no": ["senior", "staff", "head", "director", "principal", "vp"], "home_country": "", "home_places": [],
    "remote_ok": True, "abroad_with_visa": True, "max_years_asked": 3, "deal_breakers": ["commission only", "unpaid"],
    "tools": [], "facts": [{"text": "", "source": "", "link": ""}]}


def today():
    return dt.date.today()  # your computer's own date, never UTC


def site(value):
    return jobcrm.norm_domain(value)


class Crm:
    """Reads and writes the CSV tables, and does what the database triggers do in the Supabase version."""

    def __init__(self, folder):
        self.dir, self.rows, self.cols = pathlib.Path(folder), {}, {}
        if not (self.dir / "applications.csv").exists():
            sys.exit(f"No CRM in {folder}. Make one: python jobsearch.py start {folder}")
        for name, cols in jobcrm.TABLES.items():
            rows, have = jobcrm.read_table(self.dir, name)
            self.rows[name], self.cols[name] = rows or [], cols + [c for c in (have or []) if c not in cols]
        for a in self.rows["applications"]:  # v1.1 files only knew yes or no
            if not a.get("visa_status"):
                a["visa_status"] = "Available" if jobcrm.as_bool(a.get("visa_sponsorship")) else "Not stated"

    def save(self):
        for name, rows in self.rows.items():
            out = io.StringIO()
            w = csv.DictWriter(out, self.cols[name], restval="", extrasaction="ignore", lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
            tmp = self.dir / f".{name}.tmp"
            tmp.write_text(out.getvalue(), encoding="utf-8")
            os.replace(tmp, self.dir / f"{name}.csv")  # whole file or nothing

    def new(self, table, letter, **row):
        n = 1 + max([int(m[1]) for r in self.rows[table] if (m := re.fullmatch(r"[A-Za-z]+(\d+)", r["id"]))] or [0])
        row = {"id": f"{letter}{n}", "created_at": today().isoformat(), **row}
        self.rows[table].append(row)
        return row

    def get(self, table, i):
        return next((r for r in self.rows[table] if r["id"].lower() == str(i).lower()), None)

    def role(self, i):
        return self.get("applications", i) or sys.exit(f"No role called {i}.")

    def company_of(self, a):
        return self.get("companies", a["company_id"]) or {}

    def company(self, name, website="", **more):
        """One company per website, or per name when there's no website."""
        d = site(website)
        for c in self.rows["companies"]:
            if (d and site(c.get("website")) == d) or jobcrm.norm_company(c["name"]) == jobcrm.norm_company(name):
                for k, v in {"website": website, **more}.items():
                    if v and not c.get(k):
                        c[k] = v
                return c
        return self.new("companies", "C", name=name.strip(), website=website, priority="medium", **more)

    def add_role(self, company, website, title, link="", stage="Target Company", **more):
        """Returns (row, True) for a new role, (row, False) when it's already there."""
        c = self.company(company, website, **{k: more.pop(k) for k in ("industry", "employees") if k in more})
        for a in self.rows["applications"]:
            same_link = link and jobcrm.norm_job_url(a.get("job_url")) == jobcrm.norm_job_url(link)
            if same_link or (a["company_id"] == c["id"] and jobcrm.norm_text(a["job_title"]) == jobcrm.norm_text(title)):
                return a, False
        a = self.new("applications", "A", company_id=c["id"], job_title=title.strip(), job_url=link, work_mode=more.pop("work_mode", ""),
                     visa_status=more.pop("visa_status", "") or "Not stated", stage="", last_seen_open=more.pop("last_seen_open", "") or today().isoformat(), **more)
        self.move(a, stage)
        return a, True

    def move(self, a, stage, source="", reason=""):
        if stage not in jobcrm.STAGES:
            raise ValueError("Stages: " + ", ".join(jobcrm.STAGES))
        if stage == "Rejected" and not (reason or a.get("rejection_reason")):
            raise ValueError("Say why it closed: " + ", ".join(sorted(x for x in jobcrm.ALLOWED[("applications", "rejection_reason")] if x)))
        if source and source not in jobcrm.ALLOWED[("applications", "source")]:
            raise ValueError("Sources: " + ", ".join(sorted(x for x in jobcrm.ALLOWED[("applications", "source")] if x)))
        old, day = a.get("stage", ""), today().isoformat()
        a["source"] = source or a.get("source", "")
        a["rejection_reason"] = (reason or a.get("rejection_reason", "")) if stage == "Rejected" else ""
        if stage == old:
            return
        a.update(stage=stage, stage_entered_at=day, updated_at=day)
        if stage == "Applied" and not a.get("applied_at"):
            a["applied_at"] = day
        self.new("application_stage_history", "H", application_id=a["id"], from_stage=old, to_stage=stage, changed_at=day)
        waiting = [t for t in self.rows["tasks"] if t.get("application_id") == a["id"] and not t.get("completed_at") and jobcrm.as_bool(t.get("automated"))]
        if stage in jobcrm.FOLLOW_UP_STAGES and not waiting and not jobcrm.as_bool(a.get("form_only")):
            due = today() + dt.timedelta(days=jobcrm.FOLLOW_UP_DAYS)
            self.new("tasks", "T", application_id=a["id"], title=f"Follow up with {self.company_of(a).get('name', 'the company')} about {a['job_title']}", due_at=due.isoformat(), automated="true", trigger_stage=stage)
        if stage in ("Offer", "Rejected"):
            for t in waiting:
                t["completed_at"] = day

    def log(self, a, kind, body, when="", contact=""):
        if kind not in {"note", "email", "call", "interview"}:
            raise ValueError("Kinds: note, email, call, interview")
        person = self.get("contacts", contact) if contact else None
        if person and jobcrm.as_bool(person.get("do_not_contact")) and kind in ("email", "call"):
            raise ValueError(f"{person['name']} asked not to be contacted.")
        when = when or today().isoformat()
        self.new("activity_log", "L", application_id=a["id"], company_id=a["company_id"], contact_id=contact, activity_type=kind, body=body, happened_at=when)
        if kind != "note" and when > (a.get("last_contacted_at") or ""):
            a["last_contacted_at"] = when

    def profile(self):
        p = self.dir / "profile.json"
        return json.loads(p.read_text(encoding="utf-8")) if p.exists() else dict(NEW_PROFILE)

    def ad(self, a, text=None):
        p = self.dir / "ads" / f"{a['id']}.txt"
        if text is not None:
            p.parent.mkdir(exist_ok=True)
            p.write_text(text, encoding="utf-8")
        return p.read_text(encoding="utf-8") if p.exists() else ""


# ---------- find ----------

def words(value):
    value = re.sub(r"<(br|/p|/li|/div)[^>]*>", "\n", html.unescape(value or ""))
    return re.sub(r"[ \t]+", " ", re.sub(r"<[^>]+>", " ", value)).strip()


def jobs_from(kind, data):
    """The same six facts from three kinds of feed."""
    for j in (data if kind == "lever" else data.get("jobs", [])):
        if kind == "ashby":
            if j.get("isListed") is False:
                continue
            yield dict(title=j["title"], link=j.get("jobUrl", ""), place=j.get("location", ""), mode=j.get("workplaceType") or ("Remote" if j.get("isRemote") else ""), posted=(j.get("publishedAt") or "")[:10], text=j.get("descriptionPlain") or words(j.get("descriptionHtml")))
        elif kind == "lever":
            made = j.get("createdAt")
            lists = " ".join(f"{x.get('text', '')} {words(x.get('content'))}" for x in j.get("lists", []))
            yield dict(title=j["text"], link=j.get("hostedUrl", ""), place=(j.get("categories") or {}).get("location", ""), mode=j.get("workplaceType", ""), posted=dt.datetime.fromtimestamp(made / 1000).date().isoformat() if made else "", text=f"{j.get('descriptionPlain', '')} {lists} {j.get('additionalPlain', '')}")
        else:
            yield dict(title=j["title"], link=j.get("absolute_url", ""), place=(j.get("location") or {}).get("name", ""), mode="", posted=(j.get("first_published") or "")[:10], text=words(j.get("content")))


def fetch(kind, board, offline):
    if offline:
        text = (pathlib.Path(offline) / f"{kind}-{board}.json").read_text(encoding="utf-8")
        ago = lambda m: dt.datetime.combine(today() - dt.timedelta(days=int(m[1])), dt.time(12))
        # practice files say "@4" for four days ago, so they never go stale
        return json.loads(re.sub(r'"@(\d+)"', lambda m: str(int(ago(m).timestamp() * 1000)) if kind == "lever" else json.dumps(ago(m).isoformat()), text))
    req = urllib.request.Request(FEEDS[kind].format(board), headers={"User-Agent": "job-search-crm", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def has(word, text):
    return re.search(rf"(?<!\w){re.escape(word.lower())}(?!\w)", text.lower())


def find(crm, offline=""):
    p, added, seen, gone = crm.profile(), 0, 0, 0
    feeds = list(csv.DictReader(io.StringIO((crm.dir / "feeds.csv").read_text(encoding="utf-8-sig"))))
    if not feeds:
        sys.exit("feeds.csv is empty. Add one line per company: company,website,feed. A feed looks like ashby:acme, lever:acme or greenhouse:acme, from the address of its jobs page.")
    for f in feeds:
        kind, _, board = f["feed"].partition(":")
        if kind not in FEEDS or not re.fullmatch(r"[\w.-]+", board):
            print(f"  skipped {f['company']}: the feed must start with ashby:, lever: or greenhouse:")
            continue
        try:
            jobs = list(jobs_from(kind, fetch(kind, board, offline)))
        except (OSError, ValueError, KeyError) as e:
            print(f"  couldn't read {f['company']}: {e}. Nothing changed for it.")
            continue
        links = set()
        for j in jobs:
            links.add(jobcrm.norm_job_url(j["link"]))
            if not any(has(t, j["title"]) for t in p["titles"]):
                continue
            mode = {"remote": "Remote", "hybrid": "Hybrid", "onsite": "Onsite", "on-site": "Onsite"}.get(j["mode"].lower(), "")
            a, fresh = crm.add_role(f["company"], f["website"], j["title"], j["link"], work_mode=mode, posted_on=j["posted"])
            a["last_seen_open"], a["notes"] = today().isoformat(), a.get("notes") or j["place"]
            crm.ad(a, f"{j['title']}\n{j['place']} {j['mode']}\n\n{j['text']}")
            low = j["text"].lower()
            if re.search(r"only (accept )?applications? (through|via)|apply only|do not (contact|reach out|message)|please don.t (contact|message)", low):
                a["form_only"] = "true"
            if re.search(r"(no|not|cannot|can.t|unable to)[^.]{0,30}(sponsor|visa)", low):
                a["visa_status"] = "Not available"
            elif re.search(r"(we|will|can|do|happy to) (\w+ )?sponsor|visa sponsorship (is )?(available|offered)|sponsors? visas", low):
                a["visa_status"] = "Available"
            added, seen = added + fresh, seen + (not fresh)
        co = crm.company(f["company"], f["website"])
        for a in crm.rows["applications"]:
            if jobs and a["company_id"] == co["id"] and a["stage"] == "Target Company" and f"{kind}" in a.get("job_url", "") and jobcrm.norm_job_url(a["job_url"]) not in links:
                crm.move(a, "Rejected", reason="Role Closed")
                gone += 1
    print(f"{added} new, {seen} already known and still open, {gone} closed. From {len(feeds)} companies.")


# ---------- score ----------

def score_role(p, title, place, mode, visa, posted, text):
    """0 to 100, with the reason. 0 means a must-have fails."""
    t, all_text, why = title.lower(), f"{title}\n{place}\n{text}", []
    if stop := next((x for x in p.get("deal_breakers", []) if has(x, all_text)), ""):
        return 0, f"no: says \"{stop}\""
    if stop := next((x for x in p.get("titles_no", []) if has(x, t)), ""):
        return 0, f"no: the title says {stop}"
    pts = 30 if any(has(x, t) for x in p["titles"]) else 5
    why.append("title fits" if pts == 30 else "title is a stretch")
    home = [x for x in [p.get("home_country", ""), *p.get("home_places", [])] if x]
    if any(has(x, place) for x in home):
        pts += 25; why.append("in your country")
    elif mode == "Remote" and p.get("remote_ok") and any(re.search(rf"remote[^.\n]{{0,40}}{re.escape(x.lower())}|{re.escape(x.lower())}[^.\n]{{0,40}}remote|(anywhere|worldwide)", all_text.lower()) for x in home or ["anywhere"]):
        pts += 25; why.append("remote from where you are")
    elif visa == "Available" and p.get("abroad_with_visa"):
        pts += 20; why.append("abroad, visa offered")
    elif visa == "Not available":
        return 0, "no: abroad and no visa"
    else:
        pts += 5; why.append("ask about remote or a visa")
    years = [int(x) for x in re.findall(r"(\d{1,2})\s*(?:\+|or more|to \d+|-\s*\d+|–\s*\d+)?\s*years?", text.lower()) if int(x) < 20]
    asked = max(years) if years else -1
    if asked > p.get("max_years_asked", 3):
        why.append(f"asks for {asked} years")
    else:
        pts += 15; why.append("no years named" if asked < 0 else "open to starters" if asked == 0 else f"asks for {asked} year" + "s" * (asked > 1))
    hits = [x for x in p.get("tools", []) if has(x, all_text)]
    pts += min(20, 5 * len(hits))
    why.append("you know " + ", ".join(hits[:4]) if hits else "none of your tools named")
    age = (today() - d).days if (d := jobcrm.as_date(posted)) else None
    if age is not None and age <= 14:
        pts += 10; why.append(f"posted {age} days ago")
    elif age is not None:
        why.append(f"posted {age} days ago")
    return pts, "; ".join(why)


def score(crm):
    p, n = crm.profile(), 0
    for a in crm.rows["applications"]:
        if a["stage"] == "Target Company":
            a["fit_score"], a["fit_reason"] = score_role(p, a["job_title"], a.get("notes", ""), a.get("work_mode", ""), a.get("visa_status", ""), a.get("posted_on", ""), crm.ad(a))
            n += 1
    for a in sorted((a for a in crm.rows["applications"] if a["stage"] == "Target Company"), key=lambda a: -int(a["fit_score"])):
        print(f"  {a['fit_score']:>3}  {a['id']:<4} {crm.company_of(a)['name']}, {a['job_title']}. {a['fit_reason']}")
    print(f"{n} roles scored.")


# ---------- today ----------

def todays_list(crm, most=3):
    day, out = today(), []
    ready = sorted((a for a in crm.rows["applications"] if a["stage"] == "Target Company" and int(a.get("fit_score") or 0) >= 60), key=lambda a: -int(a["fit_score"]))
    old = [a for a in ready if (day - (jobcrm.as_date(a.get("last_seen_open")) or dt.date.min)).days > FRESH_DAYS]
    line = lambda a: f"{a['id']}  {crm.company_of(a)['name']}, {a['job_title']}"
    out.append("WORK ON")
    out += [f"  {line(a)} ({a['fit_score']}: {a['fit_reason']})" for a in ready if a not in old][:most] or ["  Nothing scores 60 or more. Run find and score."]
    if d := [a for a in crm.rows["applications"] if a.get("draft_status") in ("Draft", "Approved") and a["stage"] == "Target Company"]:
        out += ["WAITING FOR YOU"] + [f"  {line(a)}: " + ("read the draft, then approve it" if a["draft_status"] == "Draft" else "approved, so send it yourself and move it to Applied") for a in d]
    due = sorted((t for t in crm.rows["tasks"] if not t.get("completed_at") and (t.get("due_at") or "9") <= day.isoformat()), key=lambda t: t["due_at"])
    if due:
        out += ["FOLLOW UP"] + [f"  {t['id']}  {t['title']} (due {t['due_at']})" for t in due]
    if old:
        out += ["OPEN THE AD AGAIN, it was last seen over a week ago"] + [f"  {line(a)}" for a in old[:5]]
    return "\n".join(out)


# ---------- draft check ----------

TOOLS = "Clay HubSpot Salesforce n8n Make Zapier Python SQL Apollo Outreach Salesloft Snowflake BigQuery dbt Attio Segment Lemlist Instantly Smartlead Supabase PostHog".split()


def check_draft(p, company, ad, text):
    facts = " ".join(f"{f['text']} {f.get('link', '')}" for f in p.get("facts", []))
    links = [f["link"] for f in p.get("facts", []) if f.get("link")]
    body, bad, n = re.sub(r"https?://\S+", "", text), [], len(text.split())
    if not 40 <= n <= 180:
        bad.append(f"{n} words. Keep it between 40 and 180")
    if jobcrm.norm_company(company) not in jobcrm.norm_text(re.sub(r"[.,]", "", body)):
        bad.append(f"it never names {company}")
    if links and not any(x in text for x in links):
        bad.append("no link to something you built")
    for num in sorted(set(re.findall(r"\d[\d,.]*\d|\d", body))):
        if num not in facts and num not in ad:
            bad.append(f"the number {num} isn't in your facts or in the ad")
    mine = " ".join(p.get("tools", [])).lower().split()
    for tool in TOOLS:
        if re.search(rf"\bI\b[^.]*\b{tool}\b", body) and tool.lower() not in mine and not has(tool, facts):
            bad.append(f"it says you used {tool}, and that isn't in your profile")
    if m := re.search(r"\[[^\]]+\]|\{\{|XXX", text):
        bad.append(f"a blank is left in: {m[0]}")
    for x in ("passionate", "perfect fit", "hope this finds you", "dream job", "rockstar", "to whom it may concern"):
        if x in body.lower():
            bad.append(f"take out \"{x}\"")
    return bad


# ---------- browser ----------

def app_folder():
    for p in (HERE.parents[3] / "app" / "dist", HERE.parent / "app"):
        if (p / "index.html").exists():
            return p
    sys.exit("The browser app isn't built. In job-search-crm/app run: npm install && npm run build")


def api(crm, path, body):
    """One write per call. Every change goes through the same rules as the commands above."""
    a = crm.role(body["id"]) if path in ("role", "activity", "draft") and body.get("id") else None
    if path == "role":
        if not a:
            keep = {k: str(v) for k, v in body.items() if k in jobcrm.TABLES["applications"] and k not in ("id", "company_id", "job_title", "job_url", "stage") and v is not None}
            a, fresh = crm.add_role(body["company"], body.get("website", ""), body["job_title"], body.get("job_url", ""), body.get("stage") or "Target Company", **keep)
            if not fresh:
                raise ValueError("That role is already on your board.")
        else:
            for k in ("job_title", "job_url", "salary_range", "work_mode", "visa_status", "gtm_tech_stack", "posted_on", "last_seen_open", "form_only", "notes"):
                if k in body:
                    a[k] = "" if body[k] is None else str(body[k]).lower() if isinstance(body[k], bool) else str(body[k])
            if "draft" in body and body["draft"] != a.get("draft"):
                a["draft"], a["draft_status"] = body["draft"], "Draft" if body["draft"] else ""
            if body.get("stage") or body.get("source") or body.get("rejection_reason"):
                crm.move(a, body.get("stage") or a["stage"], body.get("source") or "", body.get("rejection_reason") or "")
            if a["stage"] == "Applied" and a.get("draft_status") == "Approved":
                a["draft_status"] = "Sent"
            a["updated_at"] = today().isoformat()
    elif path == "draft":
        bad = check_draft(crm.profile(), crm.company_of(a)["name"], crm.ad(a), a.get("draft", ""))
        if bad:
            raise ValueError("Not ready: " + "; ".join(bad))
        a["draft_status"] = "Approved"
    elif path == "activity":
        crm.log(a, body["activity_type"], body["body"], body.get("happened_at", ""), body.get("contact_id") or "")
    elif path == "company":
        c = crm.get("companies", body.get("id", "")) or crm.company(body["name"], body.get("website", ""))
        for k in ("name", "website", "industry", "priority", "employees"):
            if k in body:
                c[k] = str(body[k] or "")
    elif path == "contact":
        c = crm.get("contacts", body.get("id", "")) or crm.new("contacts", "P", company_id=body.get("company_id") or crm.company(body["company"])["id"])
        for k in ("name", "role", "email", "linkedin_url", "source_note", "notes", "do_not_contact"):
            if k in body:
                c[k] = str(body[k]).lower() if isinstance(body[k], bool) else str(body[k] or "")
    elif path == "task":
        t = crm.get("tasks", body.get("id", ""))
        if t:
            t["completed_at"] = today().isoformat() if body.get("done", True) else ""
        else:
            crm.new("tasks", "T", application_id=body.get("application_id", ""), title=body["title"], due_at=body["due_at"], automated="false")
    else:
        raise ValueError("Unknown request")


def serve(folder, port, open_browser=True):
    root, lock, host = app_folder(), threading.Lock(), f"localhost:{port}"
    kinds = {".html": "text/html; charset=utf-8", ".js": "text/javascript", ".css": "text/css"}

    class Handler(http.server.BaseHTTPRequestHandler):
        def log_message(self, *_): pass

        def answer(self, code, body, kind="application/json"):
            body = body if isinstance(body, bytes) else json.dumps(body).encode()
            self.send_response(code)
            for k, v in (("Content-Type", kind), ("Content-Length", str(len(body))), ("Cache-Control", "no-store"), ("X-Frame-Options", "DENY")):
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(body)

        def mine(self):  # another website can't read or write your CRM through your browser
            return self.headers.get("Host") in (host, f"127.0.0.1:{port}") and self.headers.get("Origin") in (None, f"http://{host}", f"http://127.0.0.1:{port}")

        def do_GET(self):
            if not self.mine():
                return self.answer(403, {"error": "local only"})
            if self.path == "/api/all":
                with lock:
                    return self.answer(200, Crm(folder).rows)
            p = (root / self.path.split("?")[0].lstrip("/")).resolve()
            if not p.is_relative_to(root.resolve()) or not p.is_file():
                p = root / "index.html"
            self.answer(200, p.read_bytes(), kinds.get(p.suffix, "application/octet-stream"))

        def do_POST(self):
            if not self.mine() or "application/json" not in self.headers.get("Content-Type", ""):
                return self.answer(403, {"error": "local only"})
            try:
                body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
                with lock:
                    crm = Crm(folder)
                    api(crm, self.path.removeprefix("/api/"), body)
                    crm.save()
                self.answer(200, crm.rows)
            except (ValueError, KeyError, SystemExit) as e:
                self.answer(400, {"error": str(e) if not isinstance(e, KeyError) else f"missing {e}"})

    s = http.server.ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"Your CRM is at http://{host}. Only this computer can open it. Press Ctrl and C to stop.")
    if open_browser:
        threading.Timer(.5, webbrowser.open, [f"http://{host}"]).start()
    try:
        s.serve_forever()
    except KeyboardInterrupt:
        print("Stopped.")


# ---------- commands ----------

def start(folder):
    d = pathlib.Path(folder)
    if (d / "applications.csv").exists():
        sys.exit("There's already a CRM there, and I won't write over it.")
    with contextlib.redirect_stdout(io.StringIO()):
        jobcrm.init(folder)
    if not (d / "profile.json").exists():
        (d / "profile.json").write_text(json.dumps(NEW_PROFILE, indent=2), encoding="utf-8")
    if not (d / "feeds.csv").exists():
        (d / "feeds.csv").write_text("company,website,feed\n", encoding="utf-8")
    (d / ".gitignore").write_text("*\n", encoding="utf-8")  # real names stay out of Git
    print(f"Made your CRM in {d}: six tables, profile.json and feeds.csv.")


def practice(folder):
    ex = HERE.parents[1] / "examples" / "practice"
    start(folder)
    for f in ("profile.json", "feeds.csv"):
        (pathlib.Path(folder) / f).write_text((ex / f).read_text(encoding="utf-8"), encoding="utf-8")
    crm = Crm(folder)
    find(crm, ex / "feeds")
    score(crm)
    crm.save()
    print("All made up. Look at it with: serve " + folder)


def hubspot(crm):
    order = lambda a: jobcrm.STAGES.index(a["stage"])
    for name, rows in (("hubspot-companies.csv", [{"Company name": c["name"], "Company domain name": site(c.get("website")), "Number of employees": c.get("employees", "")} for c in crm.rows["companies"]]),
                       ("hubspot-deals.csv", [{"Deal name": f"{crm.company_of(a)['name']}: {a['job_title']}", "Deal stage": a["stage"], "Company domain name": site(crm.company_of(a).get("website")), "Create date": a.get("created_at", "")[:10], "Job link": a.get("job_url", "")} for a in sorted(crm.rows["applications"], key=order)])):
        if rows:
            with open(crm.dir / name, "w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, list(rows[0]))
                w.writeheader()
                w.writerows(rows)
            print(f"wrote {crm.dir / name} ({len(rows)} rows)")
    print("In HubSpot make a deal pipeline with the nine stage names first, then import the companies, then the deals. People aren't exported.")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    cmd = {k: sub.add_parser(k) for k in "start find add score today draft approve move log hubspot serve practice".split()}
    for c in cmd.values():
        c.add_argument("folder")
    for k in "draft approve move log".split():
        cmd[k].add_argument("id")
    cmd["find"].add_argument("--offline", default="", help="read saved feed files from this folder instead of the web")
    for k, need in (("company", 1), ("role", 1), ("website", 0), ("link", 0), ("place", 0), ("posted", 0)):
        cmd["add"].add_argument("--" + k, required=bool(need), default="")
    cmd["add"].add_argument("--text", metavar="FILE", default="", help="a file with the ad's own text, so the score can read it")
    cmd["add"].add_argument("--mode", default="", choices=["", "Remote", "Hybrid", "Onsite"], help="leave out if the ad does not say")
    cmd["add"].add_argument("--visa", default="Not stated", choices=["Not stated", "Available", "Not available", "Not needed"])
    cmd["add"].add_argument("--form-only", action="store_true", help="the ad says to use the form and contact nobody")
    cmd["today"].add_argument("--slack", action="store_true", help="also post it to your own Slack, at SLACK_WEBHOOK_URL")
    cmd["draft"].add_argument("--file", required=True, help="a text file with the application")
    cmd["move"].add_argument("stage"); cmd["move"].add_argument("--source", default=""); cmd["move"].add_argument("--reason", default="")
    cmd["log"].add_argument("kind"); cmd["log"].add_argument("body")
    cmd["serve"].add_argument("--port", type=int, default=8800); cmd["serve"].add_argument("--no-browser", action="store_true")
    a = ap.parse_args(argv)
    if a.cmd == "start":
        return start(a.folder)
    if a.cmd == "practice":
        return practice(a.folder)
    if a.cmd == "serve":
        Crm(a.folder)
        return serve(a.folder, a.port, not a.no_browser)
    crm = Crm(a.folder)
    try:
        if a.cmd == "find": find(crm, a.offline)
        elif a.cmd == "score": score(crm)
        elif a.cmd == "hubspot": hubspot(crm)
        elif a.cmd == "add":
            r, fresh = crm.add_role(a.company, a.website, a.role, a.link, work_mode=a.mode, visa_status=a.visa, posted_on=a.posted, notes=a.place, form_only="true" if a.form_only else "")
            if a.text: crm.ad(r, pathlib.Path(a.text).read_text(encoding="utf-8"))
            print(f"Added as {r['id']}." if fresh else f"Already there as {r['id']}.")
        elif a.cmd == "today":
            text = todays_list(crm); print(text)
            if a.slack:
                url = os.environ.get("SLACK_WEBHOOK_URL", "")
                if not url.startswith("https://hooks.slack.com/"): sys.exit("Set SLACK_WEBHOOK_URL to your own Slack's webhook first.")
                urllib.request.urlopen(urllib.request.Request(url, json.dumps({"text": text}).encode(), {"Content-Type": "application/json"}), timeout=20)
        elif a.cmd == "draft":
            r = crm.role(a.id); r["draft"], r["draft_status"] = pathlib.Path(a.file).read_text(encoding="utf-8").strip(), "Draft"
            bad = check_draft(crm.profile(), crm.company_of(r)["name"], crm.ad(r), r["draft"])
            print("Saved as a draft. " + ("Ready for you to read." if not bad else "Fix before you approve it:\n" + "\n".join("  - " + b for b in bad)))
        elif a.cmd == "approve":
            r = crm.role(a.id)
            if bad := check_draft(crm.profile(), crm.company_of(r)["name"], crm.ad(r), r.get("draft", "")): sys.exit("Not ready:\n" + "\n".join("  - " + b for b in bad))
            if not sys.stdin.isatty(): sys.exit("A person approves this, by typing in a terminal or pressing the button on the board.")
            print(r["draft"])
            if input(f"\nRead it. Is every word true? Type {r['id']} to approve: ").strip().upper() != r["id"].upper(): sys.exit("Not approved.")
            r["draft_status"] = "Approved"; print("Approved. Send it yourself, then move it to Applied.")
        elif a.cmd == "move":
            r = crm.role(a.id)
            if a.stage == "Applied" and not (a.source or r.get("source")): sys.exit("Add --source, so you can compare which way in works.")
            crm.move(r, a.stage, a.source, a.reason)
            if a.stage == "Applied" and r.get("draft_status") == "Approved": r["draft_status"] = "Sent"
            print(f"{crm.company_of(r)['name']} is now at {r['stage']}.")
        elif a.cmd == "log":
            crm.log(crm.role(a.id), a.kind, a.body); print("Logged.")
    except FileNotFoundError as e:
        sys.exit(f"No file called {e.filename}. Save the text in a file first, then give its name.")
    except ValueError as e:
        sys.exit(str(e))
    crm.save()


if __name__ == "__main__":
    main()
