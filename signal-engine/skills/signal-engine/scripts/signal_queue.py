#!/usr/bin/env python3
"""Screen accounts with buying signals into a short, clean daily list.

Before anyone researches or writes, this drops accounts that should never be
worked, keeps one row per company, ranks by signal and fit, caps the day, and
holds a share back so you can prove later whether the play works.

  python3 signal_queue.py screen candidates.csv --today 2026-12-14 \
      --worked accounts.csv --exclusions exclusions.csv --contacted contacted.csv \
      --max 5 --holdout 0.15 --play-id P-signal-engine --out today.csv
  python3 signal_queue.py windows                   # signal types and fresh windows

candidates.csv columns: company, website, signal_type (funding, new_leader,
hiring, other), signal (one line), signal_date (YYYY-MM-DD), signal_link, fit
(strong, good, weak), tier (1, 2, 3; optional).
accounts.csv: rows already on your board (website, signal_link), so a rerun
never adds the same account and signal twice.
exclusions.csv: domain, reason (customers, open deals, partners, competitors,
anyone who asked to stop). A company name works too. Required: without it, or when
a row in it can't be matched to anyone, the run stops and writes nothing. If nobody is
on it yet, a person says so with one line: none,THEIR NAME,DATE
contacted.csv: domain, last_touch (YYYY-MM-DD, or blank for never). A date that can't be read
stops the run.
Without this file the cooldown isn't checked, and the report says so.

Output columns: the input columns plus domain, freshness, group (work or
holdout) and play_id. Every drop is printed with its reason. The holdout is
decided by a hash of the domain, so an account always lands in the same group.
Exit codes: 0 done, 2 bad input, nothing written. Standard library only. It reads and
writes CSV files; it contacts nobody.
"""
import argparse
import csv
import datetime as dt
import hashlib
import pathlib
import re
import sys
from urllib.parse import urlsplit

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import outreach_guard  # noqa: E402  (sibling script in this skill: the one reader of never-contact lists)

WINDOWS = {"funding": 60, "new_leader": 90, "hiring": 30, "other": 30}
TYPE_RANK = {"funding": 0, "new_leader": 0, "hiring": 1, "other": 2}
FIT_RANK = {"strong": 0, "good": 1, "weak": 2}
# Two-part public suffixes seen often in B2B lists. Use a full public suffix
# list library in production if your accounts span many countries.
TWO_PART = {"co.uk", "org.uk", "ac.uk", "com.au", "net.au", "co.nz", "co.in",
            "co.jp", "com.br", "com.mx", "co.za", "com.sg", "com.hk"}


def domain_of(url):
    d = (url or "").strip().lower()
    d = re.sub(r"^[a-z]+://", "", d)
    d = d.split("/")[0].split("?")[0].split("#")[0].split(":")[0]
    if d.startswith("www."):
        d = d[4:]
    parts = [p for p in d.split(".") if p]
    if len(parts) >= 3 and ".".join(parts[-2:]) in TWO_PART:
        return ".".join(parts[-3:])
    return ".".join(parts[-2:]) if len(parts) >= 2 else d


def valid_http_url(value):
    """Accept only absolute HTTP(S) source links with a host."""
    try:
        parsed = urlsplit((value or "").strip())
        return parsed.scheme.lower() in {"http", "https"} and bool(parsed.netloc and parsed.hostname)
    except ValueError:
        return False


def read_csv(path):
    if not path:
        return []
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def stop(why):
    print(f"Stopped, nothing written. {why}", file=sys.stderr)
    return 2


def last_touches(path):
    """Domain to last touch. A row that can't be read stops the run: it would look like nobody was contacted."""
    out = {}
    for line, raw in enumerate(read_csv(path), 2):
        r = {(k or "").strip().lower(): v for k, v in raw.items() if isinstance(v, str)}
        d, when = domain_of(r.get("domain") or r.get("website")), parse_date(r.get("last_touch"))
        if d and (r.get("last_touch", "x") or "").strip() == "":
            continue                                        # on file, never contacted
        if not d or not when:
            raise ValueError(f"{path}, line {line}: needs a domain and a last_touch date as YYYY-MM-DD")
        if d not in out or when > out[d]:
            out[d] = when
    return out


def parse_date(s):
    try:
        return dt.date.fromisoformat((s or "").strip())
    except ValueError:
        return None


def in_holdout(domain, share):
    if share <= 0:
        return False
    h = int(hashlib.sha256(domain.encode()).hexdigest()[:8], 16)
    return (h % 10000) / 10000 < share


def screen(a):
    if a.max < 1:
        sys.exit("--max must be at least 1")
    if a.cooldown < 0:
        sys.exit("--cooldown must be zero or greater")
    if not 0 <= a.holdout <= 1:
        sys.exit("--holdout must be between 0 and 1")
    today = parse_date(a.today) if a.today else dt.date.today()
    if today is None:
        sys.exit("--today must be YYYY-MM-DD")
    windows = dict(WINDOWS)
    for item in a.window or []:
        k, _, v = item.partition("=")
        windows[k.strip()] = int(v)
    try:
        never = outreach_guard.load_never(a.exclusions)
        if never.kinds and not never.kinds & {"domain", "company"}:
            raise ValueError(f"{a.exclusions} has no domain or company in it, so it can't be compared with companies")
        contacted = last_touches(a.contacted)
    except (OSError, ValueError) as e:
        return stop(e)
    excluded = {(kind, domain_of(key) if kind == "domain" else key): why for (kind, key), why in never.why.items()}
    worked = {(domain_of(r.get("website") or r.get("domain")), (r.get("signal_link") or "").strip())
              for r in read_csv(a.worked)}
    worked_domains = {d for d, _ in worked}

    drops, best = [], {}
    rows = read_csv(a.candidates)
    for r in rows:
        name = r.get("company") or r.get("website") or "?"
        d = domain_of(r.get("website"))
        st = (r.get("signal_type") or "other").strip().lower()
        when = parse_date(r.get("signal_date"))
        link = (r.get("signal_link") or "").strip()
        fit = (r.get("fit") or "").strip().lower()
        tier = (r.get("tier") or "").strip()
        reason = None
        if not d:
            reason = "no website"
        elif not valid_http_url(link):
            reason = "invalid signal link (use an absolute http:// or https:// URL)"
        elif when is None:
            reason = "no signal date"
        elif when > today:
            reason = "signal date is in the future"
        elif (today - when).days > windows.get(st, windows["other"]):
            reason = f"{st} signal is {(today - when).days} days old (window {windows.get(st, windows['other'])})"
        elif ("domain", d) in excluded or ("company", outreach_guard.company_key(r.get("company"))) in excluded:
            why = excluded.get(("domain", d)) or excluded["company", outreach_guard.company_key(r.get("company"))]
            reason = f"on the exclusion list ({why})"
        elif d in contacted and (today - contacted[d]).days < a.cooldown:
            reason = f"contacted {(today - contacted[d]).days} days ago (cooldown {a.cooldown})"
        elif (d, link) in worked:
            reason = "already on the board with this signal"
        elif fit == "weak":
            reason = "weak fit"
        elif tier == "3" and not a.include_tier3:
            reason = "tier 3 (not worked by the daily run)"
        if reason:
            drops.append((name, reason))
            continue
        age = (today - when).days
        half = max(1, windows.get(st, windows["other"]) / 2)
        r = dict(r, domain=d, freshness=f"{0.5 ** (age / half):.2f}",
                 note="new signal for an account already on the board" if d in worked_domains else "")
        key = (TYPE_RANK.get(st, 2), FIT_RANK.get(fit, 1), -when.toordinal())
        if d in best:
            prev_key, prev = best[d]
            loser = r if key >= prev_key else prev
            drops.append((loser.get("company") or d, "duplicate of the same company (kept the better signal)"))
            if key >= prev_key:
                continue
        best[d] = (key, r)

    ranked = [r for _, r in sorted(best.values(), key=lambda kv: kv[0])]
    out, work, held = [], 0, 0
    for r in ranked:
        group = "holdout" if in_holdout(r["domain"], a.holdout) else "work"
        if group == "work" and work >= a.max:
            drops.append((r.get("company") or r["domain"], f"over today's work cap of {a.max} (try again tomorrow)"))
            continue
        # Keep every deterministically assigned holdout row. The daily cap limits
        # active work, not the control population used to measure the play.
        work += group == "work"
        held += group == "holdout"
        out.append(dict(r, group=group, play_id=a.play_id))

    cols = list(rows[0].keys()) if rows else []
    for c in ["domain", "freshness", "note", "group", "play_id"]:
        if c not in cols:
            cols.append(c)
    f = open(a.out, "w", newline="", encoding="utf-8") if a.out else sys.stdout
    w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
    w.writeheader()
    w.writerows(out)
    if a.out:
        f.close()
    print(f"Screened {len(rows)}: {work} to work today, {held} held back, {len(drops)} dropped.",
          file=sys.stderr)
    if never.note():
        print(f"  Exclusions: {never.note()}", file=sys.stderr)
    if not a.contacted:
        print("  WARNING: no --contacted file, so the cooldown wasn't checked. Someone here may have been written to lately.",
              file=sys.stderr)
    for name, reason in drops:
        print(f"  dropped {name}: {reason}", file=sys.stderr)
    return 0


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("screen", help="build today's list")
    s.add_argument("candidates")
    s.add_argument("--today")
    s.add_argument("--worked", help="accounts already on the board")
    s.add_argument("--exclusions", required=True, help="who must never be worked; there is no way to run without it")
    s.add_argument("--contacted")
    s.add_argument("--cooldown", type=int, default=90, help="days since last touch (default 90)")
    s.add_argument("--max", type=int, default=5, help="accounts to work per day (default 5)")
    s.add_argument("--holdout", type=float, default=0.15, help="share held back (default 0.15)")
    s.add_argument("--play-id", default="P-signal-engine")
    s.add_argument("--window", action="append", help="change a window, e.g. hiring=45")
    s.add_argument("--include-tier3", action="store_true")
    s.add_argument("--out")
    sub.add_parser("windows", help="print the signal types and fresh windows")
    a = p.parse_args()
    if a.cmd == "windows":
        for k, v in WINDOWS.items():
            print(f"{k}: fresh for {v} days")
        return 0
    return screen(a)


if __name__ == "__main__":
    sys.exit(main())
