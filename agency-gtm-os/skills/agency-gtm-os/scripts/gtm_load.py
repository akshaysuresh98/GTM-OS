#!/usr/bin/env python3
"""Load a CSV of companies or contacts into your records, after showing exactly what would go in.

  gtm_load.py companies scored.csv --client NAME --list "Tier list, January"
  gtm_load.py contacts ready.csv --client NAME --list "Finance leads, January"

The first run writes nothing. It shows which columns it recognised, which it keeps as extras, three sample
rows, and how many rows are new. When the person has said yes, run it again with --yes and the code it printed.
Rows you already have for this client (same domain, LinkedIn URL or email) are skipped, so a file can be
loaded twice without harm. Works with exports from Apollo, Clay, a data provider or a sheet.
This fills your own records. It puts nobody into a sending tool.
Exit codes: 0 loaded or nothing new, 1 nothing written yet, 2 bad input. Standard library only.
"""
import argparse
import sys

import fields
import store
from gtm_db import find_client
from list_clean import merge

NEED = {"companies": ("company_name", "domain", "company_linkedin_url"), "contacts": ("full_name", "email", "linkedin_url", "first_name")}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("kind", choices=["companies", "contacts"])
    ap.add_argument("csv")
    ap.add_argument("--client", required=True)
    ap.add_argument("--list", required=True, help="a name for this batch")
    ap.add_argument("--source", help="where it came from, when the file has no source column")
    ap.add_argument("--by", help="who is loading it")
    ap.add_argument("--yes", metavar="CODE", help="the code the preview printed, once the person has said yes to it")
    a = ap.parse_args(argv)
    try:
        rows, mapping, left = fields.read_rows(a.csv, a.kind)
    except OSError as e:
        print(f"Can't open {a.csv}: {e.strerror}", file=sys.stderr)
        return 2
    if not set(NEED[a.kind]) & set(mapping):
        print(f"{a.csv} has none of the columns {a.kind} need ({', '.join(NEED[a.kind])}). Is it the right file?", file=sys.stderr)
        return 2
    db = store.connect()
    client, table = find_client(db, a.client), f"gtm_{a.kind}"
    here = {k for r in db.select(table, [("client_id", "eq", client["id"])]) for k in fields.same_record(r, a.kind)}
    total = len(rows)
    blank = [r for r in rows if not fields.same_record(r, a.kind)]
    rows, twice = merge([r for r in rows if fields.same_record(r, a.kind)], a.kind)
    fresh = [r for r in rows if not here & set(fields.same_record(r, a.kind))]
    keep = store.types(table)
    out = []
    for r in fresh:
        extra = {**r.get("extra", {}), **{k: v for k, v in r.items() if k not in keep and k != "extra" and v}}
        out.append({**{k: v for k, v in r.items() if k in keep and v not in (None, "")}, "client_id": client["id"],
                    **({"source": r.get("source") or a.source} if r.get("source") or a.source else {}), **({"extra": extra} if extra else {})})

    print(f"{a.csv} into {a.kind} for {client['display_name']}, in {db.place}, as the list \"{a.list}\"\n")
    for ours, theirs in mapping.items():
        print(f"  {theirs} -> {ours}")
    if left:
        print("  kept as extras: " + ", ".join(left))
    print(f"\n{total:,} rows: {len(out):,} new, {len(rows) - len(fresh):,} you have already, {twice:,} repeated in the file, "
          f"{len(blank):,} with nothing to tell them apart (left out)")
    for r in out[:3]:
        print("  sample: " + " | ".join(str(v) for k, v in r.items() if k not in ("client_id", "extra", "score_reason"))[:200])
    if a.kind == "companies" and out and not any(r.get("tier") for r in out):
        print("None of them has a tier yet. Score them first (score_companies.py), or the tiers stay empty.")
    if not out:
        print("Nothing new to load.")
        return 0
    if not store.agreed(db, a.yes, table, a.list, out):
        return 1
    list_id = db.insert("gtm_lists", [{"client_id": client["id"], "name": a.list, "kind": a.kind, "source": a.source,
                                       "row_count": len(out), "loaded_by": a.by}])[0]
    db.insert(table, [{**r, "list_id": list_id} for r in out])
    print(f"\nLoaded {len(out):,} {a.kind}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
