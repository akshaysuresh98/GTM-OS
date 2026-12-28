#!/usr/bin/env python3
"""Nothing private in the repo: no keys, no webhook addresses, no real email addresses, no real exports.

GTM-OS promises that it is free of personal and company data. This reads every file git tracks and fails on:
  - anything shaped like a key, a token, a private key or a webhook address
  - an email address on a domain that somebody could own (samples use .example, .test or example.com)
  - an .env file, a database, or a CSV or spreadsheet outside the sample folders

  python3 .github/scripts/private_data_check.py              # the files as they are now
  python3 .github/scripts/private_data_check.py --history    # keys in every commit too, because a deleted key is still public
It prints the place, never the value. Exit 0 when clean, 1 when something was found. Standard library only.
"""
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
KEYS = [(what, re.compile(pat)) for what, pat in (
    ("an OpenAI or Anthropic key", r"\bsk-[A-Za-z0-9_-]{20,}"),
    ("a Supabase secret key", r"\bsb_secret_(?!made_up)[A-Za-z0-9_-]{10,}"),
    ("a signed token", r"\beyJ[A-Za-z0-9_-]{15,}\.[A-Za-z0-9_-]{15,}\.[A-Za-z0-9_-]{10,}"),
    ("a GitHub token", r"\bgh[pousr]_[A-Za-z0-9]{30,}|\bgithub_pat_[A-Za-z0-9_]{20,}"),
    ("a Slack token", r"\bxox[abprs]-[A-Za-z0-9-]{10,}"),
    ("an AWS key", r"\bAKIA[0-9A-Z]{16}\b"),
    ("a Google key", r"\bAIza[0-9A-Za-z_-]{35}\b"),
    ("an Airtable token", r"\bpat[A-Za-z0-9]{14}\.[a-f0-9]{40,}"),
    ("a private key", r"BEGIN [A-Z ]*PRIVATE KEY"),
    ("a Slack webhook address", r"hooks\.slack\.com/services/[A-Z0-9]{8,}/"),
    ("a Make webhook address", r"hook\.[a-z]+[0-9]*\.make\.com/[a-z0-9]{16,}"),
    ("a real Google file", r"docs\.google\.com/(?:spreadsheets|document|presentation)/d/[A-Za-z0-9_-]{25,}"),
    ("a real Supabase project", r"\b[a-z]{20}\.supabase\.co\b"),
    ("a key or password with its value", r"(?i)\b(?:api[_-]?key|secret|token|password)[\"']?\s*[:=]\s*[\"']?(?=[\w+/=-]*\d)(?=[\w+/=-]*[A-Za-z])[A-Za-z0-9_+/=-]{24,}"),
)]
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@((?:[A-Za-z0-9-]+\.)+[A-Za-z]{2,})\b")
MADE_UP = re.compile(r"(?:^|\.)(?:example|test|invalid|localhost)$|(?:^|\.)example\.(?:com|org|net)$|^users\.noreply\.github\.com$", re.I)
PRIVATE_FILE = re.compile(r"(?:^|/)(?:\.env(?!.*\.example$)|config\.env$|pipeline\.toml$)|\.(?:sqlite3?|db|duckdb|xlsx?|pem|key)$")
SAMPLE = re.compile(r"/(?:examples|templates)/|^investor-outreach/config/sheet-schema\.csv$|^source-library/skills/source-library/sources\.csv$")
SKIP = {"job-search-crm/app/package-lock.json"}                     # checksums, not secrets


def look(line, emails=True):
    """What is wrong with one line of text."""
    found = [what for what, pat in KEYS if pat.search(line)]
    if emails and any(not MADE_UP.search(m.group(1)) for m in EMAIL.finditer(line)):
        found.append("an email address on a domain someone could own; use .example")
    return found


def look_at_name(name):
    if PRIVATE_FILE.search(name):
        return "a settings, key or data file that belongs outside git"
    if name.endswith((".csv", ".tsv")) and not SAMPLE.search("/" + name) and not SAMPLE.search(name):
        return "an export outside examples/ and templates/"
    return None


def git(*args):
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, check=True).stdout.decode("utf-8", "replace")


def main():
    bad, names = [], [n for n in git("ls-files", "-z").split("\0") if n]
    for n in names:
        why = look_at_name(n)
        if why:
            bad.append(f"{n}: {why}")
        path = ROOT / n
        if n in SKIP or not path.is_file():
            continue
        for i, line in enumerate(path.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
            bad += [f"{n}, line {i}: {w}" for w in look(line)]
    commits = 0
    if "--history" in sys.argv[1:]:
        commit = file = ""
        for line in git("log", "--all", "-p", "--no-color", "--format=commit:%h").splitlines():
            if line.startswith("commit:"):
                commit, commits = line[7:], commits + 1
            elif line.startswith("+++ "):
                file = line[6:]
            elif line.startswith("+") and file not in SKIP:
                bad += [f"commit {commit}, {file}: {w}" for w in look(line[1:], emails=False)]
    for b in dict.fromkeys(bad):
        print(b)
    print(f"{len(names)} files" + (f" and {commits} commits" if commits else "") + f": {len(set(bad))} problem(s).")
    if bad:
        print("A key that was ever pushed has to be replaced at its service. Deleting it here doesn't take it back.")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
