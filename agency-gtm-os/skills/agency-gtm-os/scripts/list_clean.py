#!/usr/bin/env python3
"""Clean contact lists before you pay to enrich them, and check them before anyone is written to.

  list_clean.py combine apollo.csv clay.csv --out contacts.csv
        one row per person across exports. The same LinkedIn profile or email is one person, and a blank
        in one export is filled from the other. A checked email beats an unchecked one, and keeps its own status.
  list_clean.py match contacts.csv --companies scored.csv --tiers T1,T2 --out matched.csv
        keep people at companies in those tiers of your scored list, and carry the tier across.
  list_clean.py ready matched.csv --never-contact opt-outs.csv --cap 5 --needs first_name,company_name --out ready.csv
        the last check before a person uploads the file to a sending tool. Drops, with the reason: anyone
        on the never-contact list, no email, an email that isn't verified, a missing merge field, a second
        row for the same person, and more people per company than the cap (the most senior stay).
        Without the never-contact list nothing is written. If nobody is on it yet, a person says so with
        one line in it: none,THEIR NAME,DATE

It reads and writes files on this computer. It sends nothing and loads nothing into any tool.
Exit codes: 0 done, 1 `ready` left nobody, 2 bad input. Standard library only.
"""
import argparse
import collections
import re
import sys

import fields
import outreach_guard

OK_EMAIL = {"verified", "valid", "deliverable", "ok", "safe"}
CATCH_ALL = {"catch-all", "catch all", "catchall", "accept-all", "accept all", "risky"}
SENIOR = [(1, r"\b(founder|owner|chief|c[a-z]o|president|partner|managing director)\b"), (2, r"\b([se]?vp|vice president)\b"),
          (3, r"\b(director|head of|head)\b"), (4, r"\b(manager|lead)\b")]


def seniority(title):
    t = (title or "").lower()
    if re.search(r"\bvice president\b", t):
        return 2
    return next((rank for rank, pat in SENIOR if re.search(pat, t)), 5)


def checked(row):
    s = (row.get("email_status") or "").lower()
    return 2 if s in OK_EMAIL else 1 if s in CATCH_ALL else 0


def merge(rows, kind="contacts"):
    """One row per record; blanks filled from later copies. Returns rows and how many copies went."""
    seen, out, dupes = {}, [], 0
    for r in rows:
        keys = fields.same_record(r, kind)
        first = next((seen[k] for k in keys if k in seen), None)
        if first and kind == "contacts" and r.get("linkedin_url") and first.get("linkedin_url") not in (None, "", r["linkedin_url"]):
            first = None                                      # a shared inbox: two profiles are two people
        if first is None:
            first = dict(r)
            out.append(first)
        else:
            dupes += 1
            r = dict(r)
            if kind == "contacts" and r.get("email"):
                two = {first.get("email"), r["email"]} - {None, ""}
                if not first.get("email") or checked(r) > checked(first):
                    first["email"], first["email_status"] = r["email"], r.get("email_status", "")
                for other in two - {first["email"]}:          # they may have opted out with the one we don't use
                    had = first.setdefault("extra", {}).get("Other emails", "").split()
                    first["extra"] = {**first["extra"], "Other emails": " ".join(dict.fromkeys(had + [other]))}
            r.pop("email_status", None)
            for k, v in r.items():
                if v and k == "extra":
                    first["extra"] = {**v, **first.get("extra", {})}
                elif v and k == "source" and v not in str(first.get("source", "")).split(" + "):
                    first["source"] = " + ".join(x for x in (first.get("source"), v) if x)
                elif v and not first.get(k):
                    first[k] = v
        for k in keys + fields.same_record(first, kind):
            seen.setdefault(k, first)
    return out, dupes


def columns(rows, first):
    names = list(first) + [k for r in rows for k in r if k != "extra"]
    extra = [k for r in rows for k in r.get("extra", {})]
    return list(dict.fromkeys(names)), [e for e in dict.fromkeys(extra) if e not in names]


def save(path, rows, first=()):
    cols, extra = columns(rows, first)
    fields.write_csv(path, [{**r.get("extra", {}), **r} for r in rows], cols + extra)


def cmd_combine(a):
    rows, raw = [], 0
    for path in a.files:
        got, mapping, _ = fields.read_rows(path, "contacts")
        if not {"linkedin_url", "email", "full_name", "first_name"} & set(mapping):
            sys.exit(f"{path}: no column for a LinkedIn URL, an email or a name. Its headers aren't ones this script knows.")
        for r in got:
            r["source"] = r.get("source") or path.replace("\\", "/").split("/")[-1].rsplit(".", 1)[0]
        raw += len(got)
        rows += got
    out, dupes = merge(rows)
    save(a.out, out, ["full_name", "title", "company_name", "company_domain", "linkedin_url", "email", "email_status", "source"])
    nothing = sum(1 for r in out if not r.get("linkedin_url") and not r.get("email"))
    print(f"{raw} rows in, {dupes} repeats merged, {len(out)} people in {a.out}.")
    if nothing:
        print(f"{nothing} have no LinkedIn URL and no email, so a repeat of them could still be in there.")


def cmd_match(a):
    companies, _, _ = fields.read_rows(a.companies, "companies")
    tier = {k: c.get("tier", "") for c in companies for k in fields.same_record(c, "companies")}
    names = collections.Counter((c.get("company_name") or "").lower() for c in companies)
    by_name = {n: c.get("tier", "") for c in companies if names[n := (c.get("company_name") or "").lower()] == 1 and n}
    on_name, tiers = 0, {t.strip() for t in (a.tiers or "").split(",") if t.strip()}
    people, _, _ = fields.read_rows(a.contacts, "contacts")
    out, away = [], collections.Counter()
    for p in people:
        c = {"domain": p.get("company_domain"), "company_linkedin_url": p.get("company_linkedin_url")}
        name = (p.get("company_name") or "").lower()
        t = next((tier[k] for k in fields.same_record(c, "companies") if k in tier), None)
        if t is None and not any(c.values()) and name in by_name:
            t, on_name = by_name[name], on_name + 1
        if t is None:
            away["company isn't on the list"] += 1
        elif t in ("Low", "DQ", "Check") or (tiers and t not in tiers):
            away[f"company tier is {t}"] += 1
        else:
            out.append({**p, "tier": t})
    out.sort(key=lambda r: (r["tier"] or "T9", (r.get("company_name") or "").lower(), seniority(r.get("title"))))
    save(a.out, out)
    print(f"{len(people)} people in, {len(out)} kept in {a.out}.")
    for why, n in away.most_common():
        print(f"  {n:4} dropped: {why}")
    if on_name:
        print(f"{on_name} matched on the company's name alone, because they had no domain or company page. Look at those.")


def never_contact(path):
    people, companies = set(), set()
    cells = [c for c in outreach_guard.read_rows(path) if any(c)]
    said_none = [c for c in cells if c[0].lower() == "none"]
    if said_none or len(cells) < 2:                       # one reader decides what an empty list may look like
        try:
            who = outreach_guard.load_never(path).confirmed
        except outreach_guard.ListProblem as e:
            sys.exit(str(e))
        if who:
            print(f"The never-contact list is empty, as confirmed by {who}.")
            return people, companies
    rows, headers = fields.read_csv(path)
    if not headers:
        sys.exit(f"{path} has no header row. It needs a column of emails, domains or LinkedIn URLs.")
    unread = 0
    for r in rows:
        found = False
        for v in r.values():
            v = (v or "").strip().lower() if isinstance(v, str) else ""
            if "linkedin.com/in/" in v:
                people.add(fields.linkedin(v))
            elif "linkedin.com/company/" in v:
                companies.add(fields.linkedin(v))
            elif re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", v):
                people.add(v)
            elif re.fullmatch(r"@?(https?://)?[a-z0-9-]+(\.[a-z0-9-]+)+/?", v):
                companies.add(fields.domain(v))
            else:
                continue
            found = True
        unread += not found
    if unread:
        sys.exit(f"{path}: {unread} of {len(rows)} rows have no email, domain or LinkedIn URL, so those people could still be written to. "
                 "Add one to each row before going on.")
    return people, companies


def cmd_ready(a):
    people, _, _ = fields.read_rows(a.contacts, "contacts")
    if not a.never_contact:
        sys.exit("No never-contact list was given, so nothing was written. Opt-outs, customers and open deals could be in this file: "
                 "ask for that list. \"There is none\" has to come from a person, as one line in the file: none,THEIR NAME,DATE")
    gone, gone_companies = never_contact(a.never_contact)
    needs = [n.strip() for n in a.needs.split(",") if n.strip()]
    dropped, keep, kept_keys = [], [], set()

    def drop(p, why):
        dropped.append({"full_name": p.get("full_name"), "company_name": p.get("company_name"), "reason": why})

    for p in people:
        mail, status = p.get("email") or "", (p.get("email_status") or "").lower()
        keys = [v for _, v in fields.same_record(p, "contacts")]
        at = {fields.domain(mail), p.get("company_domain") or "", fields.linkedin(p.get("company_linkedin_url"))} - {""}
        missing = [n for n in needs if not (p.get(n) or p["extra"].get(n))]
        also = set(p["extra"].get("Other emails", "").split())
        if {mail, fields.linkedin(p.get("linkedin_url")), *also} - {""} & gone or at & gone_companies:
            drop(p, "on the never-contact list")
        elif not mail:
            drop(p, "no email")
        elif status in CATCH_ALL and not a.catch_all:
            drop(p, "catch-all address (--catch-all keeps these)")
        elif status not in OK_EMAIL | CATCH_ALL:
            drop(p, f"email isn't verified ({status or 'no status'})")
        elif missing:
            drop(p, "missing " + ", ".join(missing))
        elif kept_keys & set(keys):
            drop(p, "same person as another row")
        else:
            kept_keys |= set(keys)
            keep.append(p)
    by_company = collections.defaultdict(list)
    for p in keep:
        by_company[p.get("company_domain") or fields.domain(p["email"])].append(p)
    ready = []
    for group in by_company.values():
        group.sort(key=lambda p: seniority(p.get("title")))
        ready += group[:a.cap]
        for p in group[a.cap:]:
            drop(p, f"over the cap of {a.cap} per company")
    save(a.out, ready)
    print(f"{len(people)} people in, {len(ready)} ready in {a.out}, at {len(by_company)} companies.")
    for why, n in collections.Counter(d["reason"] for d in dropped).most_common():
        print(f"  {n:4} dropped: {why}")
    if a.dropped:
        fields.write_csv(a.dropped, dropped, ["full_name", "company_name", "reason"])
        print(f"Names and reasons are in {a.dropped}.")
    print("Nothing was uploaded. A person checks 20 rows, then uploads the file and launches.")
    return 0 if ready else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("combine")
    p.add_argument("files", nargs="+")
    p.add_argument("--out", required=True)
    p.set_defaults(run=cmd_combine)
    p = sub.add_parser("match")
    p.add_argument("contacts")
    p.add_argument("--companies", required=True)
    p.add_argument("--tiers", help="only these, such as T1,T2")
    p.add_argument("--out", required=True)
    p.set_defaults(run=cmd_match)
    p = sub.add_parser("ready")
    p.add_argument("contacts")
    p.add_argument("--never-contact")
    p.add_argument("--cap", type=int, default=5)
    p.add_argument("--needs", default="first_name,company_name")
    p.add_argument("--catch-all", action="store_true", help="keep catch-all addresses, which can't be verified")
    p.add_argument("--dropped", help="write who was dropped, and why, to this file")
    p.add_argument("--out", required=True)
    p.set_defaults(run=cmd_ready)
    a = ap.parse_args(argv)
    try:
        return a.run(a) or 0
    except SystemExit as e:                               # a message means bad input: say it, and exit 2, not 1
        if not isinstance(e.code, str):
            raise
        print(e.code, file=sys.stderr)
        return 2
    except OSError as e:
        print(f"Can't open {e.filename}: {e.strerror}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
