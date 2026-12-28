#!/usr/bin/env python3
"""The files that pass between modules keep their columns.

.github/schemas.json says which columns each shared file has, who makes it and which script reads it. A renamed
column in one module would otherwise break another without a word. This fails when:
  - a sample or template file misses a required column, or has one nobody has written down
  - a script that reads the file no longer mentions a required column
  - the brain folder no longer holds a file other modules read
  - a real hand-off fails: signal_queue.py to export_linkedin.py to signal_score.py, and li_queue.py queue to handoff
  - SCHEMAS.md is out of date

  python3 .github/scripts/schema_check.py            # check
  python3 .github/scripts/schema_check.py --write    # write SCHEMAS.md, then check
Exit 0 when all agree, 1 when something doesn't. Standard library only.
"""
import csv
import json
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]


def markdown(spec):
    out = ["# Data formats between modules", "", "<!-- Written by .github/scripts/schema_check.py. Edit .github/schemas.json, then run it with --write. -->", "",
           "Modules hand work to each other as plain CSV and markdown files. These are the ones more than one skill or script relies on, with "
           "the columns that have to be there. Every script lists the rest under `--help`. Dates are `YYYY-MM-DD`, files are UTF-8, and a "
           "company is known by its bare domain (`acme.example`), because names are spelled in many ways.", "",
           "```", "company-brain ─ who, what we say, proof ──────────────► every module",
           "signal-engine ─ today.csv ─► export_linkedin.py ─ signal-evidence.csv ─► linkedin-outbound",
           "              └ holdout and play_id ──► assignments.csv ─► campaign-dashboard ◄─ touches.csv, deals.csv ─ your CRM",
           "never-contact.csv ─────────────────────────────────────► every module that writes to people", "```", "",
           "A CI check compares this page with the sample files and the scripts, and runs the hand-offs from start to end.", ""]
    for f in spec["files"]:
        out += [f"## {f['file']}", "", f["what"], ""]
        if f.get("one_of"):
            out.append(f"- **At least one of:** {', '.join(f'`{c}`' for c in f['one_of'])}")
        if f["required"]:
            out.append(f"- **Columns:** {', '.join(f'`{c}`' for c in f['required'])}")
        if f["optional"]:
            out.append("- **May also have:** " + ("anything else" if "*" in f["optional"] else ", ".join(f"`{c}`" for c in f["optional"])))
        out += [f"- **Made by:** {f['made_by']}", "- **Read by:** " + ", ".join(f"[{pathlib.Path(r).name}]({r})" for r in f["read_by"])]
        if f.get("note"):
            out.append(f"- **Good to know:** {f['note']}")
        out.append("")
    b = spec["brain"]
    out += ["## The company brain folder", "", b["about"], "", "| File in `context/` | Holds |", "|---|---|"]
    out += [f"| `{k}` | {v} |" for k, v in b["files"].items()]
    return "\n".join(out) + "\n"


def header(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return next(csv.reader(f), [])


def check_files(spec):
    bad = []
    for f in spec["files"]:
        known = set(f["required"]) | set(f["optional"]) | set(f.get("one_of", []))
        for pattern in f["samples"]:
            paths = sorted(ROOT.glob(pattern))
            if not paths:
                bad.append(f"{f['file']}: there is no sample at {pattern}")
            for p in paths:
                cols, where = header(p), p.relative_to(ROOT)
                bad += [f"{where}: no {c} column, which {f['file']} needs" for c in f["required"] if c not in cols]
                if "*" not in known:
                    bad += [f"{where}: {c} isn't in .github/schemas.json for {f['file']}" for c in cols if c not in known]
        for r in f["read_by"]:
            if not (ROOT / r).exists():
                bad.append(f"{f['file']}: {r} isn't there")
                continue
            text = (ROOT / r).read_text(encoding="utf-8")
            bad += [f"{r}: no longer mentions {c}, a column of {f['file']}" for c in f["required"] if c not in text]
    home = ROOT / spec["brain"]["home"]
    return bad + [f"{spec['brain']['home']}/{n} isn't there, and other modules read it" for n in spec["brain"]["files"] if not (home / n).exists()]


def check_handoffs():
    """Run the real scripts one after the other on the sample files."""
    signal, li = ROOT / "signal-engine", ROOT / "linkedin-outbound"
    s, q = signal / "skills/signal-engine/scripts", li / "skills/linkedin-outbound/scripts/li_queue.py"
    bad = []
    with tempfile.TemporaryDirectory() as tmp:
        t = pathlib.Path(tmp)
        steps = [
            ("signal_queue.py screen", [s / "signal_queue.py", "screen", signal / "examples/candidates.csv", "--today", "2026-12-14",
                                        "--exclusions", signal / "examples/exclusions.csv", "--contacted", signal / "examples/contacted.csv", "--out", t / "today.csv"], t / "today.csv"),
            ("export_linkedin.py on that file", [s / "export_linkedin.py", t / "today.csv", "--evidence-out", t / "evidence.csv", "--holdout-out", t / "holdout.csv"], t / "evidence.csv"),
            ("signal_score.py on that file", [li / "skills/linkedin-sdr-team/scripts/signal_score.py", t / "evidence.csv", "--as-of", "2026-12-14", "--out", t / "scored.csv"], t / "scored.csv"),
            ("li_queue.py queue", [q, "queue", li / "examples/prospects.csv", "--today", "2026-12-12", "--never", li / "examples/never-contact.csv", "--out", t / "queue.csv"], t / "queue.csv"),
            ("li_queue.py handoff on that file", [q, "handoff", t / "queue.csv", li / "examples/drafts.csv", "--never", li / "examples/never-contact.csv", "--out", t / "handoff.md"], t / "handoff.md"),
        ]
        for what, cmd, made in steps:
            r = subprocess.run([sys.executable, *map(str, cmd)], capture_output=True, text=True, timeout=60)
            rows = len(made.read_text(encoding="utf-8").splitlines()) if made.exists() else 0
            if r.returncode or rows < 2:
                last = (r.stderr or r.stdout).strip().splitlines()[-1:] or [""]
                bad.append(f"the hand-off breaks at {what}: exit {r.returncode}, {rows} lines. {last[0][:160]}")
                break
    return bad


def main():
    spec = json.loads((ROOT / ".github" / "schemas.json").read_text(encoding="utf-8"))
    page, text = ROOT / "SCHEMAS.md", markdown(spec)
    if "--write" in sys.argv[1:]:
        page.write_text(text, encoding="utf-8")
    bad = check_files(spec) + check_handoffs()
    if not page.exists() or page.read_text(encoding="utf-8") != text:
        bad.append("SCHEMAS.md is out of date. Run python3 .github/scripts/schema_check.py --write")
    for b in bad:
        print(b)
    print(f"{len(spec['files'])} shared files, {len(spec['brain']['files'])} brain files, 2 hand-offs run; {len(bad)} problem(s).")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
