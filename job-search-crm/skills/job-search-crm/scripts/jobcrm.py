#!/usr/bin/env python3
"""Job Search CRM in a spreadsheet: set up, check, plan follow-ups and measure.

For people who run the job search in Google Sheets, Excel or Notion instead of the
Supabase app. Each tab (or Notion database) is one CSV with the same columns as the
app's database, so a CSV export from the app works here too, and moving from a sheet
to the app later is an import.

Usage:
    python jobcrm.py init FOLDER                  # writes the six tables as CSV headers
    python jobcrm.py check FOLDER [--today DATE]  # problems to fix (reads only)
    python jobcrm.py plan FOLDER [--today DATE] [--out FILE]
                                                  # follow-up tasks the rules call for (reads only)
    python jobcrm.py metrics FOLDER               # funnel by source and time to first reply

Nothing here edits your files or any live sheet, and nothing contacts anyone.
Exit codes for check: 0 = no problems, 1 = problems to fix, 2 = a table or column is missing.
"""
import argparse
import csv
import datetime as dt
import os
import re
import statistics
import sys

STAGES = ["Target Company", "Referral Requested", "Applied", "Recruiter Screen",
          "Hiring Manager", "GTME Take-Home", "Final Round", "Offer", "Rejected"]
OPEN_STAGES = STAGES[1:7]           # past research, not yet closed
INTERVIEW_STAGES = ["Recruiter Screen", "Hiring Manager", "GTME Take-Home", "Final Round"]
FOLLOW_UP_STAGES = {"Applied", "Referral Requested"}
FOLLOW_UP_DAYS = 5
THANK_YOU_DAYS = 1
QUIET_DAYS = 7

TABLES = {
    "companies": ["id", "name", "website", "industry", "priority", "employees", "created_at"],
    "contacts": ["id", "company_id", "name", "role", "email", "linkedin_url", "source_note",
                 "do_not_contact", "notes", "created_at"],
    "applications": ["id", "company_id", "job_title", "job_url", "salary_range", "work_mode",
                     "visa_sponsorship", "gtm_tech_stack", "source", "stage", "stage_entered_at",
                     "applied_at", "last_contacted_at", "rejection_reason", "created_at",
                     "updated_at", "visa_status", "posted_on", "last_seen_open", "form_only",
                     "fit_score", "fit_reason", "draft", "draft_status", "notes"],
    "tasks": ["id", "application_id", "title", "due_at", "completed_at", "automated",
              "trigger_stage", "created_at"],
    "activity_log": ["id", "application_id", "company_id", "contact_id", "activity_type", "body",
                     "happened_at"],
    "application_stage_history": ["id", "application_id", "from_stage", "to_stage",
                                  "changed_at"],
}
# Columns a check cannot work without. The rest may be added later.
REQUIRED = {
    "companies": ["id", "name"],
    "contacts": ["id", "company_id", "name", "role"],
    "applications": ["id", "company_id", "job_title", "stage"],
    "tasks": ["id", "title", "due_at"],
}
OPTIONAL_TABLES = {"activity_log", "application_stage_history"}
ALLOWED = {
    ("companies", "priority"): {"", "low", "medium", "high"},
    ("contacts", "role"): {"Recruiter", "Hiring Manager", "Referral"},
    ("applications", "stage"): set(STAGES),
    ("applications", "work_mode"): {"", "Remote", "Hybrid", "Onsite"},
    ("applications", "source"): {"", "Referral", "Hiring Manager Outreach", "Recruiter Inbound",
                                 "Cold Apply", "Job Board", "Network", "Other"},
    ("applications", "rejection_reason"): {"", "No Response", "Rejected After Application",
                                           "Rejected After Interview", "Role Closed", "Withdrew",
                                           "Offer Declined", "Other"},
    ("applications", "visa_status"): {"", "Not stated", "Available", "Not available", "Not needed"},
    ("applications", "draft_status"): {"", "Draft", "Approved", "Sent"},
    ("activity_log", "activity_type"): {"note", "email", "call", "interview", "stage_change"},
}
DATE_COLS = {"created_at", "updated_at", "stage_entered_at", "applied_at", "last_contacted_at",
             "due_at", "completed_at", "happened_at", "changed_at", "posted_on", "last_seen_open"}
BOOL_COLS = {"do_not_contact", "visa_sponsorship", "automated", "form_only"}
TRUE = {"true", "t", "yes", "y", "1", "x", "checked"}      # "t"/"f": Postgres CSV export
FALSE = {"", "false", "f", "no", "n", "0", "unchecked"}
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}")


# ---------- helpers ----------

def norm_text(value):
    return re.sub(r"\s+", " ", (value or "").strip().lower())


def norm_company(name):
    """Company match key: case, spaces and common legal suffixes ignored."""
    key = norm_text(name)
    key = re.sub(r"[.,]", "", key)
    key = re.sub(r"\b(inc|ltd|llc|limited|pvt|private|gmbh|plc|co|corp|corporation)\b", "", key)
    return re.sub(r"\s+", " ", key).strip()


def norm_domain(url):
    value = norm_text(url)
    value = re.sub(r"^[a-z]+://", "", value)
    value = value.split("/")[0].split("?")[0].split("#")[0]
    return value[4:] if value.startswith("www.") else value


def norm_linkedin(url):
    value = norm_text(url)
    value = re.sub(r"^[a-z]+://", "", value)
    value = value[4:] if value.startswith("www.") else value
    return value.split("?")[0].rstrip("/")


def norm_job_url(url):
    value = norm_text(url)
    value = re.sub(r"^[a-z]+://", "", value)
    value = value[4:] if value.startswith("www.") else value
    return value.split("#")[0].split("?")[0].rstrip("/")


def as_date(value):
    value = (value or "").strip()
    if not DATE_RE.match(value):
        return None
    try:
        return dt.date.fromisoformat(value[:10])
    except ValueError:
        return None


def as_bool(value):
    return norm_text(value) in TRUE


def parse_today(value):
    if not value:
        return dt.date.today()
    day = as_date(value)
    if day is None:
        raise SystemExit(f"--today must be YYYY-MM-DD, got {value!r}")
    return day


def read_table(folder, name):
    path = os.path.join(folder, name + ".csv")
    if not os.path.exists(path):
        return None, None
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        rows = [{(k or "").strip(): (v or "").strip() for k, v in row.items()} for row in reader]
        cols = [(c or "").strip() for c in (reader.fieldnames or [])]
    return rows, cols


def load(folder):
    """Returns (tables, structural_problems)."""
    tables, problems = {}, []
    for name in TABLES:
        rows, cols = read_table(folder, name)
        if rows is None:
            if name in OPTIONAL_TABLES:
                tables[name] = []
                continue
            problems.append(f"missing table: {name}.csv")
            continue
        missing = [c for c in REQUIRED.get(name, []) if c not in cols]
        if missing:
            problems.append(f"{name}.csv is missing column(s): {', '.join(missing)}")
        tables[name] = rows
    return tables, problems


def stage_rank(stage):
    return STAGES.index(stage) if stage in STAGES and stage != "Rejected" else -1


def best_ranks(tables):
    """Furthest stage each application ever reached, from its history and current stage."""
    best = {}
    for app in tables["applications"]:
        best[app["id"]] = stage_rank(app.get("stage", ""))
    for row in tables.get("application_stage_history", []):
        app_id = row.get("application_id", "")
        if app_id in best:
            best[app_id] = max(best[app_id], stage_rank(row.get("to_stage", "")))
    for row in tables.get("activity_log", []):
        if row.get("activity_type") == "stage_change" and row.get("application_id") in best:
            # Sheet users may log a stage change as "From -> To"; take the stage after the arrow.
            to_stage = re.split(r"->|→", row.get("body", ""))[-1].strip()
            best[row["application_id"]] = max(best[row["application_id"]], stage_rank(to_stage))
    return best


def last_touch(app):
    for col in ("last_contacted_at", "applied_at", "stage_entered_at", "updated_at", "created_at"):
        day = as_date(app.get(col))
        if day:
            return day
    return None


# ---------- check ----------

def check(folder, today):
    tables, structural = load(folder)
    if structural:
        for p in structural:
            print(f"STRUCTURE  {p}")
        print("Run `jobcrm.py init` on an empty folder to see the expected tables and columns.")
        return 2

    problems = []

    def bad(table, row_no, msg):
        problems.append(f"{table} row {row_no}: {msg}")

    ids = {name: {} for name in TABLES}
    for name, rows in tables.items():
        for i, row in enumerate(rows, start=2):        # row 1 is the header
            rid = row.get("id", "")
            if not rid:
                bad(name, i, "has no id")
            elif rid in ids[name]:
                bad(name, i, f"id {rid} is used twice (rows {ids[name][rid]} and {i})")
            else:
                ids[name][rid] = i
            for (table, col), allowed in ALLOWED.items():
                if table == name and col in row and row[col] not in allowed:
                    bad(name, i, f"{col} '{row[col]}' is not one of: "
                                 f"{', '.join(sorted(v for v in allowed if v))}")
            for col in DATE_COLS:
                if row.get(col) and as_date(row[col]) is None:
                    bad(name, i, f"{col} '{row[col]}' is not a date (use YYYY-MM-DD)")
            for col in BOOL_COLS:
                if row.get(col) and norm_text(row[col]) not in TRUE | FALSE:
                    bad(name, i, f"{col} '{row[col]}' should be true or false")

    # Links between tables point at real rows.
    links = [("contacts", "company_id", "companies"), ("applications", "company_id", "companies"),
             ("tasks", "application_id", "applications"),
             ("activity_log", "application_id", "applications"),
             ("activity_log", "company_id", "companies"),
             ("activity_log", "contact_id", "contacts"),
             ("application_stage_history", "application_id", "applications")]
    for table, col, target in links:
        for i, row in enumerate(tables[table], start=2):
            if row.get(col) and row[col] not in ids[target]:
                bad(table, i, f"{col} {row[col]} has no matching row in {target}")

    # Likely duplicates: the same company, role or person entered twice.
    def dupes(table, key_fn, label):
        seen = {}
        for i, row in enumerate(tables[table], start=2):
            key = key_fn(row)
            if not key:
                continue
            if key in seen:
                bad(table, i, f"looks like a duplicate of row {seen[key]} (same {label}); merge them")
            else:
                seen[key] = i

    dupes("companies", lambda r: norm_company(r.get("name")), "company name")
    dupes("companies", lambda r: norm_domain(r.get("website")), "website domain")
    dupes("applications", lambda r: (r.get("company_id"), norm_text(r.get("job_title")))
          if r.get("job_title") else None, "company and job title")
    dupes("applications", lambda r: norm_job_url(r.get("job_url")), "job posting")
    dupes("contacts", lambda r: norm_text(r.get("email")), "email")
    dupes("contacts", lambda r: norm_linkedin(r.get("linkedin_url")), "LinkedIn profile")

    # Stage facts: each stage needs the facts that prove it happened.
    open_tasks = {}
    for t in tables["tasks"]:
        if t.get("application_id") and not t.get("completed_at"):
            open_tasks.setdefault(t["application_id"], []).append(t)
    contacts_by_company = {}
    for c in tables["contacts"]:
        contacts_by_company.setdefault(c.get("company_id"), []).append(c)
    for i, app in enumerate(tables["applications"], start=2):
        stage = app.get("stage", "")
        rank = stage_rank(stage)
        if rank >= STAGES.index("Applied") and "applied_at" in app and not app.get("applied_at"):
            bad("applications", i, f"is at {stage} but has no applied_at date")
        if rank >= STAGES.index("Applied") and not app.get("job_url") and not app.get("source"):
            bad("applications", i, f"is at {stage} with no job posting link and no source; add one")
        if stage == "Referral Requested" and not any(
                c.get("role") == "Referral" for c in contacts_by_company.get(app.get("company_id"), [])):
            bad("applications", i, "is at Referral Requested but the company has no Referral contact")
        if stage == "Rejected" and "rejection_reason" in app and not app.get("rejection_reason"):
            bad("applications", i, "is Rejected with no rejection_reason (needed for the funnel)")
        if stage != "Rejected" and app.get("rejection_reason"):
            bad("applications", i, f"has a rejection_reason but is at {stage}")
        if stage in OPEN_STAGES:
            touched = last_touch(app)
            quiet = (today - touched).days if touched else None
            if quiet is not None and quiet > QUIET_DAYS and not open_tasks.get(app.get("id")):
                bad("applications", i, f"quiet for {quiet} days with no open task; plan a follow-up or close it")

    # Tasks past their due date.
    for i, t in enumerate(tables["tasks"], start=2):
        due = as_date(t.get("due_at"))
        if due and not t.get("completed_at") and due < today:
            bad("tasks", i, f"'{t.get('title', '')}' was due {due.isoformat()}")

    # Do-not-contact people must not have planned outreach.
    blocked = {c["id"] for c in tables["contacts"] if as_bool(c.get("do_not_contact"))}
    for i, row in enumerate(tables.get("activity_log", []), start=2):
        if row.get("contact_id") in blocked and row.get("activity_type") in {"email", "call"}:
            day = as_date(row.get("happened_at"))
            if day and day > today:
                bad("activity_log", i, "plans contact with a person marked do_not_contact")

    for p in problems:
        print(p)
    counts = {name: len(rows) for name, rows in tables.items()}
    print(f"\nChecked {counts['companies']} companies, {counts['contacts']} contacts, "
          f"{counts['applications']} applications, {counts['tasks']} tasks. "
          f"{len(problems)} problem(s).")
    return 1 if problems else 0


# ---------- plan ----------

def plan(folder, today, out=None):
    """The follow-up tasks the rules call for that are not in the tasks table yet.

    Same rules as the app's database trigger, plus a thank-you after each interview:
    - Applied or Referral Requested: follow up five days after the stage began.
    - An interview stage: send a thank-you note the day after the stage began.
    - Any open stage quiet for more than seven days with no open task: decide on a nudge.
    Prints the tasks; with --out also writes them as tasks.csv rows to paste in.
    Never writes to your tables and never contacts anyone.
    """
    tables, structural = load(folder)
    if structural:
        for p in structural:
            print(f"STRUCTURE  {p}")
        return 2
    companies = {c["id"]: c.get("name", "") for c in tables["companies"]}
    open_by_app = {}
    for t in tables["tasks"]:
        if t.get("application_id") and not t.get("completed_at"):
            open_by_app.setdefault(t["application_id"], []).append(t)

    planned = []
    for app in tables["applications"]:
        if app.get("stage") not in OPEN_STAGES:
            continue
        if open_by_app.get(app.get("id")):
            continue                                # one open task per application at a time
        company = companies.get(app.get("company_id"), "the company")
        stage = app["stage"]
        started = as_date(app.get("stage_entered_at")) or (
            as_date(app.get("applied_at")) if stage == "Applied" else None) or last_touch(app) or today
        if stage in FOLLOW_UP_STAGES and as_bool(app.get("form_only")):
            continue                                # the ad asks people not to contact the team
        if stage in FOLLOW_UP_STAGES:
            due = started + dt.timedelta(days=FOLLOW_UP_DAYS)
            title = f"Follow up with {company} about {app.get('job_title', '')}"
        elif stage in INTERVIEW_STAGES:
            due = started + dt.timedelta(days=THANK_YOU_DAYS)
            title = f"Send a thank-you note to {company} after the {stage}"
        else:
            continue
        touched = last_touch(app)
        if touched and (today - touched).days > QUIET_DAYS:
            title = f"Decide: one last nudge to {company} about {app.get('job_title', '')}, or close it"
            due = today
        planned.append({"id": f"planned-{app['id']}", "application_id": app["id"], "title": title,
                        "due_at": max(due, today).isoformat(), "completed_at": "",
                        "automated": "true", "trigger_stage": stage,
                        "created_at": today.isoformat()})

    for t in sorted(planned, key=lambda r: r["due_at"]):
        print(f"{t['due_at']}  {t['title']}")
    print(f"\n{len(planned)} follow-up task(s) to add. Nothing was written or sent.")
    if out:
        with open(out, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=TABLES["tasks"])
            w.writeheader()
            w.writerows(planned)
        print(f"Wrote {out} (paste these rows into your tasks tab after you review them).")
    return 0


# ---------- metrics ----------

def metrics(folder):
    tables, structural = load(folder)
    if structural:
        for p in structural:
            print(f"STRUCTURE  {p}")
        return 2
    best = best_ranks(tables)
    rows = {}
    for app in tables["applications"]:
        src = app.get("source") or "Unknown"
        r = rows.setdefault(src, {"applications": 0, "applied": 0, "interview": 0,
                                  "final": 0, "offer": 0})
        rank = best.get(app["id"], -1)
        r["applications"] += 1
        r["applied"] += rank >= STAGES.index("Applied")
        r["interview"] += rank >= STAGES.index("Recruiter Screen")
        r["final"] += rank >= STAGES.index("Final Round")
        r["offer"] += rank >= STAGES.index("Offer")

    header = f"{'Source':<24}{'Apps':>6}{'Applied':>9}{'Interview':>11}{'Final':>7}{'Offer':>7}{'Interview rate':>16}"
    print(header)
    print("-" * len(header))
    total = {"applications": 0, "applied": 0, "interview": 0, "final": 0, "offer": 0}
    for src in sorted(rows, key=lambda s: -rows[s]["applications"]):
        r = rows[src]
        for k in total:
            total[k] += r[k]
        rate = f"{100 * r['interview'] / r['applied']:.0f}%" if r["applied"] else "n/a"
        print(f"{src:<24}{r['applications']:>6}{r['applied']:>9}{r['interview']:>11}"
              f"{r['final']:>7}{r['offer']:>7}{rate:>16}")
    rate = f"{100 * total['interview'] / total['applied']:.0f}%" if total["applied"] else "n/a"
    print(f"{'All':<24}{total['applications']:>6}{total['applied']:>9}{total['interview']:>11}"
          f"{total['final']:>7}{total['offer']:>7}{rate:>16}")

    # Days from applying to the first logged reply or interview.
    first_reply = {}
    for row in tables.get("activity_log", []):
        if row.get("activity_type") in {"call", "interview"} or (
                row.get("activity_type") == "email" and "reply" in norm_text(row.get("body"))):
            day = as_date(row.get("happened_at"))
            app_id = row.get("application_id")
            if day and app_id and (app_id not in first_reply or day < first_reply[app_id]):
                first_reply[app_id] = day
    waits = []
    for app in tables["applications"]:
        applied = as_date(app.get("applied_at"))
        replied = first_reply.get(app["id"])
        if applied and replied and replied >= applied:
            waits.append((replied - applied).days)
    if waits:
        print(f"\nMedian days from applying to first reply: {statistics.median(waits):g} "
              f"(from {len(waits)} application(s) with a logged reply).")
    else:
        print("\nNo replies logged yet. Log calls, interviews and emails that mention a reply "
              "in activity_log to see time to first reply.")
    small = total["applied"] < 20
    if small:
        print("Fewer than 20 applications have reached Applied, so rates by source are still "
              "noise. Read them as a direction, not a result.")
    return 0


# ---------- init ----------

def init(folder):
    os.makedirs(folder, exist_ok=True)
    for name, cols in TABLES.items():
        path = os.path.join(folder, name + ".csv")
        if os.path.exists(path):
            print(f"kept {path} (already there)")
            continue
        with open(path, "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow(cols)
        print(f"wrote {path}")
    print("Next: import each file as its own tab (Google Sheets, Excel) or database (Notion). "
          "Setup notes: templates/sheet-crm/README.md.")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["init", "check", "plan", "metrics"])
    ap.add_argument("folder")
    ap.add_argument("--today", help="YYYY-MM-DD; defaults to today (check and plan)")
    ap.add_argument("--out", help="plan only: also write the planned tasks to this CSV")
    args = ap.parse_args(argv)
    if args.command == "init":
        return init(args.folder)
    today = parse_today(args.today)
    if args.command == "check":
        return check(args.folder, today)
    if args.command == "plan":
        return plan(args.folder, today, args.out)
    return metrics(args.folder)


if __name__ == "__main__":
    sys.exit(main())
