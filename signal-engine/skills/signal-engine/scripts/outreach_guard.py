#!/usr/bin/env python3
"""The last check before anyone outside your company is written to.

  outreach_guard.py contacts people.csv --never never-contact.csv [--out cleared.csv]
        holds back anyone on the never-contact list, anyone the file itself marks as opted out, and anyone
        who can't be compared with the list. --out gets only the people who are clear.
  outreach_guard.py email first-email.txt --name "Sam Reed" --company Tallowmere --address "12 Mill Lane" [--footer footer.txt]
        checks a cold email as it will be sent: who is writing, which company, where it is, a way to say no,
        and an honest subject. --footer is the signature the sending tool adds.

people.csv: any export with a column for an email, a website or domain, a LinkedIn address or a company.
never-contact.csv: one person or company a row. An email, a domain, a LinkedIn address or a company name, with
or without a header row; put the reason in a "reason" column. Customers, open deals, partners and competitors
belong on it too. If nobody is on it yet, a person says so with one line: none,THEIR NAME,DATE

There is no way to run this without the list: a list that is missing, empty or unreadable stops the run and
nothing is written. It reads and writes files on this computer. It sends nothing and contacts nobody.
Exit codes: 0 everyone is clear or the email is complete, 1 someone is held back or something is missing from
the email, 2 bad input, nothing written. Standard library only.
"""
import argparse
import csv
import pathlib
import re
import sys

EMAIL = re.compile(r"[^@\s<>,;]+@[^@\s<>,;]+\.[^@\s<>,;]+")
HOST = re.compile(r"@?(?:[a-z][a-z0-9+.-]*://)?((?:[a-z0-9_-]+\.)+[a-z][a-z0-9-]+)(?::\d+)?(?:[/?#].*)?", re.I)
LINKEDIN = re.compile(r"(?:.*linkedin\.com/|li/|/)?(in|pub|company|school|showcase)/([^/?#\s]+).*", re.I)
SUFFIX = {"ltd", "limited", "inc", "incorporated", "llc", "llp", "plc", "gmbh", "ag", "corp", "corporation", "co",
          "company", "sa", "sas", "sarl", "srl", "spa", "bv", "nv", "ab", "as", "aps", "oy", "pty", "pvt", "pte"}
COMPANY = {"company", "company name", "firm", "account", "account name", "organisation", "organization", "employer", "profile or company"}
PERSON = {"name", "full name", "person", "contact", "contact name", "first name", "last name", "who"}
NOTES = {"reason", "note", "notes", "date", "added", "added on", "added by", "source", "channel", "status", "type", "owner", "last touch"}
IDS = {"email", "email address", "work email", "domain", "website", "url", "profile", "profile url", "linkedin",
       "linkedin url", "company domain", "company website", "company linkedin url"}
YES = {"y", "yes", "true", "1", "x"}
FLAGS = {"excluded", "opted out", "opt out", "optout", "unsubscribed", "do not contact", "dnc", "never contact", "suppressed"}
STOPPED = {"do not contact", "do not send", "never contact", "not interested", "opted out", "unsubscribed", "complaint", "bounced"}


class ListProblem(ValueError):
    """The never-contact list can't be relied on, so nobody can be cleared."""


def words(header):
    return re.sub(r"[\s_-]+", " ", (header or "").strip().lower())


def company_key(name):
    parts = re.sub(r"[^\w\s]", "", (name or "").lower().replace("&", " and ")).split()
    while len(parts) > 1 and parts[-1] in SUFFIX:
        parts.pop()
    return " ".join(parts)


def host(value):
    m = HOST.fullmatch((value or "").strip().lower())
    return re.sub(r"^www\.", "", m.group(1)) if m else ""


def identify(value):
    """(kind, key) for one cell: an email, a domain, a LinkedIn person or page. None for anything else."""
    v = (value or "").strip().lower()
    if not v:
        return None
    if EMAIL.fullmatch(v):
        return "email", v
    m = LINKEDIN.fullmatch(v)
    if m:
        return ("person" if m.group(1) in ("in", "pub") else "page"), m.group(2)
    if v.startswith("li/"):
        return "person", v[3:].strip("/")
    d = host(v)
    return ("domain", d) if d and d != "linkedin.com" and not d.endswith(".linkedin.com") else None


class NeverList:
    def __init__(self):
        self.why, self.kinds, self.confirmed = {}, set(), ""

    def add(self, kind, key, reason):
        self.why.setdefault((kind, key), reason or "never contact")
        self.kinds.add(kind)

    def note(self):
        """What a person should know about how good the list is."""
        if self.confirmed:
            return f"The list is empty, as confirmed by {self.confirmed}."
        named = sum(kind == "company" for kind, _ in self.why)
        return (f"{named} of {len(self.why)} entries are a company name only. Those match on the same spelling, so add a domain."
                if named else "")

    def hit(self, found):
        """The reason one of these (kind, key) pairs is on the list, or None."""
        for kind, key in found:
            if (kind, key) in self.why:
                return self.why[kind, key]
            if kind in ("email", "domain"):                 # sub.acme.com is still acme.com
                parts = key.split("@")[-1].split(".")
                for i in range(len(parts) - 1):
                    if ("domain", ".".join(parts[i:])) in self.why:
                        return self.why["domain", ".".join(parts[i:])]
        return None

    def comparable(self, found):
        """False when the list holds only kinds of address this person doesn't have, so a match can't show."""
        have = {k for k, _ in found} | ({"domain"} if any(k == "email" for k, _ in found) else set())
        return not self.kinds or bool(have & self.kinds)


def separator(f):
    """Comma, semicolon or tab, from the first line. Read with the wrong one, a list matches nobody."""
    first = f.readline()
    f.seek(0)
    return max(",;\t", key=first.count)


def read_rows(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return [[c.strip() for c in r] for r in csv.reader(f, delimiter=separator(f))]


def load_never(path):
    if not path:
        raise ListProblem("No never-contact list was given")
    try:
        rows = [(i, r) for i, r in enumerate(read_rows(path), 1) if any(r)]
    except OSError as e:
        raise ListProblem(f"Can't open the never-contact list {path}: {e.strerror}") from e
    head = [words(c) for c in rows[0][1]] if rows else []
    known = COMPANY | PERSON | NOTES | IDS
    has_header = bool(head) and not any(identify(c) for c in rows[0][1]) and any(h in known for h in head)
    if has_header:
        rows = rows[1:]
    else:
        head = []
    if not rows:
        raise ListProblem(f"{path} has nobody on it. If a person says that's right, give it one line: none,THEIR NAME,DATE")
    never = NeverList()
    if len(rows) == 1 and rows[0][1][0].lower() == "none":
        never.confirmed = ", ".join(c for c in rows[0][1][1:] if c)
        if not never.confirmed:
            raise ListProblem(f"{path} says none, but not who said so. Write: none,THEIR NAME,DATE")
        return never
    for line, r in rows:
        cols = [(head[i] if i < len(head) else ("" if head or i else "company"), c) for i, c in enumerate(r) if c]
        reason = next((c for h, c in cols if h == "reason"), "")
        got = []
        for h, c in cols:
            if h in NOTES:
                continue
            found = identify(c)
            if found:
                got.append(found)
            elif h in COMPANY or (h == "profile" and not found):
                got.append(("company", company_key(c)))
        got = [(k, v) for k, v in got if v]
        if any(k != "company" for k, _ in got):             # one person who said stop doesn't close their whole company
            got = [(k, v) for k, v in got if k != "company"]
        if not got:
            raise ListProblem(f"{path}, line {line}: no email, domain, LinkedIn address or company, so it would protect nobody. "
                              "Add one, then run this again")
        for kind, key in got:
            never.add(kind, key, reason)
    return never


def describe(row):
    """Every (kind, key) a contact row can be matched on. Links to news, jobs and sources don't count."""
    found = []
    for h, v in row.items():
        name = words(h)
        if not isinstance(v, str) or not v.strip() or re.search(r"\b(signal|source|status|evidence|news|note|notes)\b", name):
            continue
        if name in COMPANY:
            got = identify(v) or ("company", company_key(v))
            found.append(got)
        elif name in ("url", "company url") or re.search(r"\b(email|emails|mail|domain|website|linkedin|profile)\b", name):
            found += [x for x in (identify(p) for p in re.split(r"[\s,;]+", v.strip())) if x]
    return [(k, v) for k, v in dict.fromkeys(found) if v]


def opted_out(row):
    for h, v in row.items():
        name, val = words(h), words(v) if isinstance(v, str) else ""
        if name in FLAGS and val in YES:
            return f"marked {name} in the file"
        if name in ("status", "outcome", "email status") and val in STOPPED:
            return f"{name} is '{val}'"
    return None


def held_back(row, never):
    """Why this row can't be written to, or None."""
    found = describe(row)
    why = never.hit(found)
    if why:
        return f"on the never-contact list ({why})"
    if opted_out(row):
        return opted_out(row)
    if not found:
        return "can't be checked: no email, domain, LinkedIn address or company"
    if not never.comparable(found):
        return f"can't be checked: the list has only {', '.join(sorted(never.kinds))} entries and this row has none"
    return None


def cmd_contacts(a):
    never = load_never(a.never)
    with open(a.contacts, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f, delimiter=separator(f))
        rows, cols = list(reader), reader.fieldnames or []
    if not rows:
        raise ListProblem(f"{a.contacts} has no rows")
    if a.out and pathlib.Path(a.out).resolve() in (pathlib.Path(a.contacts).resolve(), pathlib.Path(a.never).resolve()):
        raise ListProblem("--out can't be one of the files being read")
    clear, held = [], []
    for i, r in enumerate(rows, 2):
        why = held_back(r, never)
        if why:
            held.append((i, why))
        else:
            clear.append(r)
    if a.out:
        with open(a.out, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
            w.writeheader()
            w.writerows(clear)
    print(f"{len(rows)} rows: {len(clear)} clear, {len(held)} held back."
          + (f" Clear rows are in {a.out}." if a.out else ""))
    if never.note():
        print(never.note())
    for line, why in held:
        print(f"  line {line}: {why}")
    print("Nothing was sent. A person approves each message.")
    return 1 if held else 0


OPT_OUT = re.compile(r"\bunsubscribe|\bopt(ing|ed)?[ -]?out\b|\{\{[^}]*unsub[^}]*\}\}|"
                     r"\b(won't|will not|i'll stop|we'll stop|no longer)\b[^.\n]{0,40}\b(write|email|contact|follow up|message|again)\b|"
                     r"\b(reply|say|tell|let)\b[^.\n]{0,40}\b(stop|no thanks|not interested|rather not)\b", re.I)


def plain(s):
    return re.sub(r"[^\w]+", " ", s.lower()).strip()


def check_email(text, footer, name, company, address):
    whole = text + "\n" + footer
    subject = next((l[8:].strip() for l in text.splitlines() if l.lower().startswith("subject:")), None)
    out = []
    if subject is None:
        out.append("no subject line, so nobody can check that it's honest. Start the file with Subject:")
    elif re.match(r"(re|fw|fwd)\s*:", subject, re.I):
        out.append(f"the subject pretends to be a reply or a forward ({subject.split(':')[0]}:)")
    for what, value in (("sender's name", name), ("company", company), ("postal address", address)):
        if not plain(value):
            out.append(f"no {what} was given to check for")
        elif plain(value) not in plain(whole):
            out.append(f"the {what} ({value}) isn't in it")
    if not OPT_OUT.search(whole):
        out.append("no way to say no. Add an unsubscribe link, or a line such as \"Tell me to stop and I won't write again.\"")
    return out


def cmd_email(a):
    text = pathlib.Path(a.file).read_text(encoding="utf-8-sig")
    footer = pathlib.Path(a.footer).read_text(encoding="utf-8-sig") if a.footer else ""
    problems = check_email(text, footer, a.name, a.company, a.address)
    for p in problems:
        print(f"- {p}")
    print(f"{a.file}: " + (f"{len(problems)} to fix before it goes to anyone." if problems else "names the sender and offers a way to say no."))
    return 1 if problems else 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("contacts", help="hold back anyone who mustn't be written to")
    c.add_argument("contacts")
    c.add_argument("--never", required=True, help="the never-contact list; there is no way to run without one")
    c.add_argument("--out", help="write the people who are clear to this file")
    c.set_defaults(run=cmd_contacts)
    e = sub.add_parser("email", help="check that a cold email says who is writing and how to say no")
    e.add_argument("file")
    e.add_argument("--name", required=True)
    e.add_argument("--company", required=True)
    e.add_argument("--address", required=True)
    e.add_argument("--footer")
    e.set_defaults(run=cmd_email)
    a = ap.parse_args(argv)
    try:
        return a.run(a)
    except (OSError, ListProblem, UnicodeDecodeError, csv.Error) as err:
        where = f"Can't open {err.filename}: {err.strerror}" if isinstance(err, OSError) else str(err)
        print(f"Stopped, nothing written. {where}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
