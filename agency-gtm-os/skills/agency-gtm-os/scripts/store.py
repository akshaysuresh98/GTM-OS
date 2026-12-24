#!/usr/bin/env python3
"""Where the records live: a file on this computer, or your own Supabase project.

  store.py schema            print the SQL for a new Supabase project (the same as templates/schema.sql)

The other scripts use this one. They pick the store like this:
  (nothing set)              gtm-data/gtm.sqlite3 in the folder you run from; GTM_DB names another file
  GTM_STORE=supabase         SUPABASE_URL and SUPABASE_KEY, from the environment or a .env file here

SUPABASE_KEY is the project's secret key. It opens every row, so it stays on this computer. The tables have
row security on and no policies: the public key reads nothing.

Every write is shown first. Nothing changes until the same command runs again with the code it printed, and
the code only fits that exact change in that exact place. Standard library only.
"""
import base64
import datetime
import hashlib
import json
import os
import pathlib
import re
import sqlite3
import sys
import urllib.error
import urllib.parse
import urllib.request
import uuid

REF = "uuid references gtm_clients(id) on delete cascade not null"
TABLES = {
    "gtm_clients": ("one row per company you run outbound for", {
        "name": "text not null unique", "display_name": "text not null", "status": "text default 'active'", "website": "text",
        "offer": "text", "icp": "text", "approver": "text", "notes": "text"}),
    "gtm_lists": ("one row per file loaded", {
        "client_id": REF, "name": "text not null", "kind": "text not null", "source": "text", "row_count": "integer default 0",
        "loaded_by": "text"}),
    "gtm_companies": ("scored companies", {
        "client_id": REF, "list_id": "uuid references gtm_lists(id) on delete set null", "company_name": "text", "domain": "text",
        "company_linkedin_url": "text", "industry": "text", "employee_count": "integer", "revenue": "text", "location": "text",
        "country": "text", "founded_year": "integer", "funding_stage": "text", "description": "text", "score": "numeric",
        "tier": "text", "score_reason": "text", "scoring_model": "text", "source": "text", "extra": "jsonb"}),
    "gtm_contacts": ("people at those companies", {
        "client_id": REF, "list_id": "uuid references gtm_lists(id) on delete set null", "full_name": "text", "first_name": "text",
        "last_name": "text", "title": "text", "seniority": "text", "department": "text", "linkedin_url": "text", "email": "text",
        "email_status": "text", "phone": "text", "location": "text", "country": "text", "company_name": "text",
        "company_domain": "text", "company_linkedin_url": "text", "persona": "text", "tier": "text", "source": "text",
        "extra": "jsonb"}),
    "gtm_campaigns": ("what was sent to whom, and why", {
        "client_id": REF, "name": "text not null", "status": "text default 'draft'", "angle": "text", "audience": "text",
        "platform": "text", "platform_id": "text", "approved_by": "text", "launched_on": "date"}),
    "gtm_lessons": ("what worked and what didn't, with the numbers behind it", {
        "client_id": REF, "category": "text not null", "label": "text not null", "lesson": "text not null",
        "status": "text default 'observed'", "campaigns": "integer default 1", "contacted": "integer", "replies": "integer",
        "positive_replies": "integer", "meetings": "integer", "next_step": "text", "logged_by": "text"}),
    "gtm_sessions": ("who did what, when", {
        "client_id": REF, "who": "text not null", "summary": "text not null", "files": "text"}),
}
STAMP = "created_at"


def types(table):
    return TABLES[table][1]


def postgres_schema():
    out = ["-- Tables for the agency-gtm-os skill. Run once in the SQL editor of a new Supabase project.",
           "-- Row security is on and there are no policies, so the public key can read and write nothing.",
           "-- The scripts use the secret key, which skips row security. Keep it on your own computer.",
           "-- Made by: python3 scripts/store.py schema", ""]
    for t, (note, cols) in TABLES.items():
        body = ",\n".join(["  id uuid primary key default gen_random_uuid()"] + [f"  {c} {kind}" for c, kind in cols.items()]
                          + [f"  {STAMP} timestamptz not null default now()"])
        out += [f"-- {note}", f"create table {t} (\n{body}\n);", f"alter table {t} enable row level security;",
                f"revoke all on {t} from anon, authenticated;", f"grant select, insert, update on {t} to service_role;"]
        if "client_id" in cols:
            out.append(f"create index on {t} (client_id);")
        out.append("")
    return "\n".join(out)


def load_env(path=".env"):
    """Fill in what the environment lacks from a .env file here. Values are never printed."""
    f = pathlib.Path(path)
    if f.is_file():
        for line in f.read_text(encoding="utf-8").splitlines():
            m = re.match(r"\s*(?:export\s+)?([A-Z][A-Z0-9_]*)\s*=\s*(.*?)\s*$", line)
            if m and not m.group(2).startswith("#"):
                quoted = re.match(r"([\"'])(.*?)\1\s*(#.*)?$", m.group(2))
                v = quoted.group(2) if quoted else re.split(r"\s+#", m.group(2))[0]
                if v:
                    os.environ.setdefault(m.group(1), v)


class Local:
    """A SQLite file. Filters are (column, operator, value) with eq, gte or like (contains)."""

    def __init__(self, path):
        self.path = pathlib.Path(path)
        self.place = f"{self.path} on this computer"
        self.new = not self.path.exists()
        if self.new:                                          # a read or a preview must not leave a file behind
            self.db = sqlite3.connect(":memory:")
            self._create()
        else:
            self.db = sqlite3.connect(self.path)
        self.db.row_factory = sqlite3.Row
        self.db.execute("pragma foreign_keys = on")

    def _create(self):
        for t, (_, cols) in TABLES.items():
            body = [f"{c} {re.sub(r'^(uuid|jsonb|date)', 'text', k)}" for c, k in cols.items()]
            self.db.execute(f"create table if not exists {t} (id text primary key, {', '.join(body)}, {STAMP} text not null)")
        self.db.commit()

    def _open_for_writing(self):
        if self.new:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self.db = sqlite3.connect(self.path)
            self.db.row_factory = sqlite3.Row
            self.db.execute("pragma foreign_keys = on")
            self._create()
            self.new = False

    @staticmethod
    def _where(where):
        ops = {"eq": "{} = ?", "gte": "{} >= ?", "like": "lower({}) like '%' || lower(?) || '%'"}
        sql = " and ".join(ops[op].format(c) for c, op, _ in where)
        return (f" where {sql}" if sql else ""), [v for *_, v in where]

    def select(self, table, where=(), order=None, limit=None):
        sql, args = self._where(where)
        q = f"select * from {table}{sql}"
        if order:
            q += f" order by {order.lstrip('-')} {'desc' if order[0] == '-' else 'asc'}"
        if limit:
            q += f" limit {int(limit)}"
        rows = [dict(r) for r in self.db.execute(q, args)]
        for r in rows:
            if r.get("extra"):
                r["extra"] = json.loads(r["extra"])
        return rows

    def count(self, table, where=()):
        sql, args = self._where(where)
        return self.db.execute(f"select count(*) from {table}{sql}", args).fetchone()[0]

    def insert(self, table, rows):
        self._open_for_writing()
        now, ids = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), []
        with self.db:                                         # all of them or none
            for r in rows:
                r = {**{c: v for c, v in r.items() if v not in (None, "")}, "id": str(uuid.uuid4()), STAMP: now}
                if "extra" in r:
                    r["extra"] = json.dumps(r["extra"], ensure_ascii=False)
                self.db.execute(f"insert into {table} ({', '.join(r)}) values ({', '.join('?' * len(r))})", list(r.values()))
                ids.append(r["id"])
        return ids

    def update(self, table, row_id, values):
        self._open_for_writing()
        with self.db:
            self.db.execute(f"update {table} set {', '.join(f'{c} = ?' for c in values)} where id = ?", [*values.values(), row_id])


class Supabase:
    """The same calls over Supabase's REST API."""
    PAGE = 1000

    def __init__(self, url, secret):
        if not re.match(r"https://|http://(localhost|127\.0\.0\.1)[:/]", url):
            raise SystemExit("SUPABASE_URL must start with https://")
        if secret.startswith("sb_publishable_") or self._role(secret) in ("anon", "authenticated"):
            raise SystemExit("SUPABASE_KEY is the public key. Use the project's secret key, on this computer only. "
                             "With this schema the public key can read nothing, and that is on purpose.")
        self.base, self.place = url.rstrip("/") + "/rest/v1/", f"Supabase at {urllib.parse.urlsplit(url).hostname}"
        self.headers = {"apikey": secret, "Content-Type": "application/json"}
        if not secret.startswith("sb_"):                      # an older key is a JWT and goes in both headers
            self.headers["Authorization"] = f"Bearer {secret}"

    @staticmethod
    def _role(secret):
        try:
            body = secret.split(".")[1]
            return json.loads(base64.urlsafe_b64decode(body + "=" * (-len(body) % 4))).get("role")
        except (IndexError, ValueError):
            return None

    def _call(self, method, path, body=None, prefer=None):
        headers = {**self.headers, **({"Prefer": prefer} if prefer else {})}
        req = urllib.request.Request(self.base + path, method=method, headers=headers,
                                     data=None if body is None else json.dumps(body).encode())
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                text = r.read().decode()
                return (json.loads(text) if text else None), r.headers
        except urllib.error.HTTPError as e:
            raise SystemExit(f"Supabase answered {e.code}: {e.read().decode()[:300]}")
        except urllib.error.URLError as e:
            raise SystemExit(f"Can't reach {self.place}: {e.reason}")

    @staticmethod
    def _where(where):
        out = []
        for c, op, v in where:
            if op == "like":
                op, v = "ilike", f"*{re.sub(r'[*%]', '', str(v))}*"
            out.append((c, f"{op}.{v}"))
        return out

    def select(self, table, where=(), order=None, limit=None):
        q = [("select", "*"), *self._where(where)]
        q.append(("order", f"{order.lstrip('-')}.{'desc.nullslast' if order[0] == '-' else 'asc'},id" if order else "id"))
        rows = []
        while True:                                           # Supabase hands back 1,000 rows at most per call
            page = min(self.PAGE, limit - len(rows)) if limit else self.PAGE
            got, _ = self._call("GET", f"{table}?" + urllib.parse.urlencode(q + [("limit", page), ("offset", len(rows))]))
            rows += got
            if len(got) < page or (limit and len(rows) >= limit):
                return rows

    def count(self, table, where=()):
        q = urllib.parse.urlencode([("select", "id"), *self._where(where), ("limit", 1)])
        _, headers = self._call("GET", f"{table}?{q}", prefer="count=exact")
        return int(headers["Content-Range"].split("/")[1])

    def insert(self, table, rows):
        cols = [c for c in types(table) if any(r.get(c) not in (None, "") for r in rows)]
        ids = []
        for i in range(0, len(rows), 500):
            batch = [{c: r[c] for c in cols if r.get(c) not in (None, "")} for r in rows[i:i + 500]]
            try:
                got, _ = self._call("POST", f"{table}?select=id&columns={','.join(cols)}", batch, "return=representation,missing=default")
            except SystemExit as e:
                raise SystemExit(f"{e}\n{len(ids)} of {len(rows)} rows were saved before this. Run the command again: it skips those.")
            ids += [r["id"] for r in got]
        return ids

    def update(self, table, row_id, values):
        self._call("PATCH", f"{table}?id=eq.{row_id}", values, "return=minimal")


def connect():
    load_env()
    if os.environ.get("GTM_STORE", "local") == "supabase":
        url, secret = os.environ.get("SUPABASE_URL", ""), os.environ.get("SUPABASE_KEY", "")
        if not url or not secret:
            raise SystemExit("GTM_STORE is supabase, but SUPABASE_URL or SUPABASE_KEY is missing. Put them in .env here, "
                             "or unset GTM_STORE to use a file on this computer.")
        return Supabase(url, secret)
    return Local(os.environ.get("GTM_DB") or pathlib.Path("gtm-data") / "gtm.sqlite3")


def code_for(place, *what):
    return hashlib.sha256(json.dumps([place, what], sort_keys=True, default=str).encode()).hexdigest()[:8]


def agreed(db, yes, *what):
    """True when the person's yes was for exactly this. Otherwise say how to go on, and write nothing."""
    code = code_for(db.place, *what)
    if yes == code:
        return True
    if yes:
        print(f"\nThe code {yes} was for something else, so nothing was written. What you see above is new.")
    print(f"\nNothing has been written. Show this to the person. If they say yes to it, run the same command with --yes {code}")
    return False


if __name__ == "__main__":
    if sys.argv[1:] == ["schema"]:
        print(postgres_schema(), end="")
    else:
        print(__doc__)
