#!/usr/bin/env python3
"""Column names and clean-up shared by the other scripts here. Nothing to run on its own.

Exports from Apollo, Clay, a data provider or a person's own sheet name the same thing differently.
read_rows() maps their headers to one set of names and tidies each value, so two exports can be compared.
"""
import csv
import re

COMPANY = {
    "company_name": ["company name", "company", "organization name", "organization", "account name", "name"],
    "domain": ["domain", "company domain", "website", "company website", "url"],
    "company_linkedin_url": ["company linkedin url", "linkedin url", "linkedin", "company linkedin"],
    "industry": ["industry", "sector", "vertical"],
    "employee_count": ["employee count", "employees", "# employees", "number of employees", "headcount", "company headcount"],
    "revenue": ["revenue", "annual revenue", "estimated revenue", "revenue range"],
    "location": ["location", "hq location", "headquarters", "city", "state"],
    "country": ["country", "hq country", "company country"],
    "founded_year": ["founded year", "year founded", "founded"],
    "funding_stage": ["funding stage", "last funding round", "latest funding", "funding type"],
    "description": ["description", "short description", "company description"],
    "score": ["score", "total score", "fit score", "lead score"],
    "tier": ["tier", "company tier"],
    "score_reason": ["score reason", "tier reason"],
    "scoring_model": ["scoring model"],
    "source": ["source", "lead source", "data source"],
}
CONTACT = {
    "full_name": ["full name", "name", "contact name", "person"],
    "first_name": ["first name", "given name", "firstname"],
    "last_name": ["last name", "surname", "family name", "lastname"],
    "title": ["title", "job title", "current title", "position", "role"],
    "seniority": ["seniority", "level"],
    "department": ["department", "function"],
    "linkedin_url": ["linkedin url", "person linkedin url", "personal linkedin url", "contact linkedin", "linkedin profile", "linkedin"],
    "email": ["email", "work email", "email address", "business email", "final email", "verified email"],
    "email_status": ["email status", "verification status", "email validation", "validation status"],
    "phone": ["phone", "phone number", "work phone", "direct phone", "mobile phone", "mobile"],
    "location": ["location", "person location", "contact location", "city"],
    "country": ["country", "person country", "contact country"],
    "company_name": ["company name", "company", "organization", "organization name", "employer"],
    "company_domain": ["company domain", "domain", "website", "company website"],
    "company_linkedin_url": ["company linkedin url", "company linkedin"],
    "persona": ["persona", "buyer persona", "persona code"],
    "tier": ["tier", "company tier"],
    "source": ["source", "lead source", "data source"],
}
MAPS = {"companies": COMPANY, "contacts": CONTACT}
WHOLE = {"employee_count", "founded_year"}


def linkedin(url):
    """https://www.linkedin.com/in/JaneSmith/?locale=en and uk.linkedin.com/in/janesmith are one person."""
    u = re.sub(r"^https?://", "", (url or "").strip().lower())
    u = re.split(r"[?#]", u)[0].rstrip("/")
    return re.sub(r"^(www\.|[a-z]{2}\.|m\.)(?=linkedin\.com)", "", u)


def domain(value):
    """A bare domain from a website, a URL or an email address."""
    v = (value or "").strip().lower().split("@")[-1]
    v = re.split(r"[/?#:]", re.sub(r"^https?://", "", v))[0]
    return re.sub(r"^www\.", "", v).strip(".")


def number(value):
    """'1,200', '1200+', '$25M' and '51-200' (the low end) as a number, or None."""
    m = re.match(r"\s*[^\d-]{0,3}(\d[\d,]*\.?\d*)(?:\s*(k|mn?|bn?|thousand|million|billion)\b)?", str(value if value is not None else "").lower())
    if not m:
        return None
    return float(m.group(1).replace(",", "")) * {"k": 1e3, "t": 1e3, "m": 1e6, "b": 1e9}.get((m.group(2) or " ")[0], 1)


def key(header):
    return re.sub(r"[\s_]+", " ", header).strip().lower()


def map_headers(headers, kind):
    """{our name: their header}, plus the headers nothing claimed."""
    theirs, out = {key(h): h for h in headers if h}, {}
    for ours, names in MAPS[kind].items():
        for n in names:
            if n in theirs and theirs[n] not in out.values():
                out[ours] = theirs[n]
                break
    return out, [h for h in headers if h and h not in out.values()]


def tidy(name, value):
    v = (value or "").strip()
    if not v:
        return ""
    if name in ("linkedin_url", "company_linkedin_url"):
        u = linkedin(v)
        return f"https://www.{u}" if u.startswith("linkedin.com/") else ""
    if name in ("domain", "company_domain"):
        return domain(v)
    if name == "email":
        return v.lower() if re.fullmatch(r"[^@\s,;]+@[^@\s,;]+\.[^@\s,;]+", v) else ""
    if name in WHOLE:
        n = number(v)
        return int(n) if n is not None else ""
    return v


def read_csv(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        r = csv.DictReader(f)
        return list(r), [h for h in (r.fieldnames or []) if h]


def read_rows(path, kind):
    """Rows with our names, the mapping used, and each row's leftover columns under "extra"."""
    raw, headers = read_csv(path)
    mapping, left = map_headers(headers, kind)
    rows = []
    for r in raw:
        row = {ours: tidy(ours, r.get(theirs)) for ours, theirs in mapping.items()}
        if kind == "contacts":
            name = str(row.get("full_name") or "").split()
            row["first_name"] = row.get("first_name") or (name[0] if name else "")
            row["last_name"] = row.get("last_name") or " ".join(name[1:])
            row["full_name"] = row.get("full_name") or f"{row['first_name']} {row['last_name']}".strip()
        row["extra"] = {h: r[h].strip() for h in left if (r.get(h) or "").strip()}
        rows.append(row)
    return rows, mapping, left


def same_record(row, kind):
    """Every way this row can be recognised as one we already have, strongest first."""
    if kind == "companies":
        keys = [("domain", row.get("domain")), ("linkedin", linkedin(row.get("company_linkedin_url")))]
        if not any(v for _, v in keys):                       # a name alone is weak: only when there is nothing else
            keys.append(("name", (row.get("company_name") or "").lower()))
    else:
        keys = [("linkedin", linkedin(row.get("linkedin_url"))), ("email", row.get("email"))]
        if not any(v for _, v in keys):
            who = f"{row.get('full_name') or ''}|{row.get('company_domain') or row.get('company_name') or ''}".lower()
            keys.append(("name", who if not who.startswith("|") and not who.endswith("|") else ""))
    return [(k, v) for k, v in keys if v]


def write_csv(path, rows, columns):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=columns, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
