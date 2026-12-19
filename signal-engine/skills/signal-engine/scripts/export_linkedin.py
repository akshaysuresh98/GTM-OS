#!/usr/bin/env python3
"""Export Signal Engine account signals into LinkedIn SDR evidence intake.

This is an account-level hand-off, not a contact finder. It never invents a
person, LinkedIn profile, email address or evidence-confidence rating.

Usage:
  python export_linkedin.py today.csv --evidence-out linkedin-evidence.csv --holdout-out holdout.csv
"""
import argparse
import csv
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit

TYPE_MAP = {
    "funding": "New funding",
    "new_leader": "Leadership appointment",
    "hiring": "Relevant role opened",
}
EVIDENCE_FIELDS = [
    "prospect_id", "company", "signal_type", "signal_detail", "source_name",
    "source_url", "observed_at", "evidence_confidence", "analyst_note",
]
HOLDOUT_FIELDS = [
    "account_id", "company", "domain", "signal_type", "signal_detail",
    "source_url", "observed_at", "fit", "tier", "play_id", "group",
]


def valid_url(value):
    try:
        p = urlsplit((value or "").strip())
        return p.scheme.lower() in {"http", "https"} and bool(p.netloc and p.hostname)
    except ValueError:
        return False


def account_id(domain):
    return "account:" + (domain or "").strip().lower()


def convert(rows):
    evidence, holdout, skipped = [], [], []
    seen = set()
    for line, row in enumerate(rows, start=2):
        group = (row.get("group") or "").strip().lower()
        domain = (row.get("domain") or "").strip().lower()
        company = (row.get("company") or "").strip()
        source = (row.get("signal_link") or "").strip()
        event_date = (row.get("signal_date") or "").strip()[:10]
        signal = (row.get("signal") or "").strip()
        raw_type = (row.get("signal_type") or "").strip().lower()
        mapped = TYPE_MAP.get(raw_type)
        if group not in {"work", "holdout"}:
            skipped.append((line, "missing or invalid group; fail closed"))
            continue
        if not domain or not company or not valid_url(source) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", event_date):
            skipped.append((line, "missing account, valid source URL or ISO event date"))
            continue
        key = (domain, source, event_date)
        if key in seen:
            skipped.append((line, "duplicate account signal"))
            continue
        seen.add(key)
        if group == "holdout":
            holdout.append({
                "account_id": account_id(domain), "company": company, "domain": domain,
                "signal_type": raw_type, "signal_detail": signal, "source_url": source,
                "observed_at": event_date, "fit": row.get("fit", ""),
                "tier": row.get("tier", ""), "play_id": row.get("play_id", ""), "group": "holdout",
            })
            continue
        if not mapped:
            skipped.append((line, f"unmapped signal type '{raw_type}'; analyst must classify before LinkedIn scoring"))
            continue
        evidence.append({
            "prospect_id": account_id(domain), "company": company, "signal_type": mapped,
            "signal_detail": signal, "source_name": "", "source_url": source,
            "observed_at": event_date, "evidence_confidence": "",
            "analyst_note": "Account-level evidence imported from Signal Engine. Verify source/event and set High or Medium confidence; do not treat as a person-level signal.",
        })
    return evidence, holdout, skipped


def write_csv(path, fields, rows):
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input", help="Signal Engine today.csv from signal_queue.py")
    p.add_argument("--evidence-out", default="linkedin-signal-evidence.csv")
    p.add_argument("--holdout-out", default="linkedin-holdout.csv")
    a = p.parse_args()
    with open(a.input, newline="", encoding="utf-8-sig") as handle:
        evidence, holdout, skipped = convert(csv.DictReader(handle))
    write_csv(a.evidence_out, EVIDENCE_FIELDS, evidence)
    write_csv(a.holdout_out, HOLDOUT_FIELDS, holdout)
    print(f"LinkedIn work evidence: {len(evidence)} rows -> {Path(a.evidence_out)}")
    print(f"Holdout accounts: {len(holdout)} rows -> {Path(a.holdout_out)} (not eligible for outreach)")
    for line, reason in skipped:
        print(f"Skipped input line {line}: {reason}", file=sys.stderr)
    print(f"Skipped: {len(skipped)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
