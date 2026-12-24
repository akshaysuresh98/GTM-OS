#!/usr/bin/env python3
"""Set up a folder to work in, add clients to it, and check it before anything is committed.

  workspace.py start DIR              a new workspace: instructions for the agent, commands, a client template
  workspace.py client DIR "Name"      a folder for one client, from the template
  workspace.py check DIR              what git would share: client files, exports, records, keys

start and client never overwrite a file. Client folders, records and keys are in the workspace's .gitignore
from the first minute. check looks at every file git tracks or is about to, and exits 1 when one of them is
client data or holds something that looks like a key. It changes nothing and installs nothing.
Exit codes: 0 fine, 1 check found something, 2 bad input. Standard library only.
"""
import argparse
import pathlib
import re
import shutil
import subprocess
import sys

from gtm_db import slug

TEMPLATE = pathlib.Path(__file__).resolve().parents[1] / "templates" / "workspace"
PLACES = {"AGENTS.md": "AGENTS.md", "CLAUDE.md": "CLAUDE.md", "gitignore": ".gitignore", "env.example": ".env.example",
          "client/context.md": "clients/_template/context.md"}
FOLDERS = ["research", "lists", "campaigns", "reports", "calls"]
KEYS = re.compile(r"\b\d{1,6}\|[A-Za-z0-9]{32,}|\bsb_secret_\w{10,}|\bsk-[\w-]{20,}|\beyJ[\w-]{15,}\.[\w-]{15,}\.[\w-]{10,}"
                  r"|\bgh[pousr]_[A-Za-z0-9]{30,}|\bxox[abprs]-[\w-]{10,}|\bAKIA[0-9A-Z]{16}\b|\bpat[A-Za-z0-9]{14}\.[a-f0-9]{40,}"
                  r"|(?:api[_-]?key|secret|token|password)[\"']?\s*[:=]\s*[\"']?(?=[\w+/=-]*\d)[A-Za-z0-9_+/=-]{24,}", re.I)
PRIVATE = re.compile(r"^clients/(?!_template/)|^gtm-(data|answers)/|(^|/)\.env(?!\.example$)|\.(csv|xlsx?|sqlite3?|db)$")


def place(src, dst):
    if dst.exists():
        print(f"  kept {dst} (it was there already)")
        return
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, dst)
    print(f"  made {dst}")


def cmd_start(a):
    home = pathlib.Path(a.dir)
    for src, dst in PLACES.items():
        place(TEMPLATE / src, home / dst)
    for f in sorted((TEMPLATE / "commands").glob("*.md")):
        place(f, home / ".claude" / "commands" / f.name)
    print(f"\nThe workspace is in {home}. Next: workspace.py client {home} \"Client name\", then fill its context.md with them.")


def cmd_client(a):
    home = pathlib.Path(a.dir)
    template = home / "clients" / "_template" / "context.md"
    if not template.is_file():
        print(f"{home} isn't a workspace yet. Run: workspace.py start {home}", file=sys.stderr)
        return 2
    mine = home / "clients" / slug(a.name)
    if (mine / "context.md").exists():
        print(f"{mine} is there already. Nothing was changed.")
        return 0
    for f in FOLDERS:
        (mine / f).mkdir(parents=True, exist_ok=True)
    text = template.read_text(encoding="utf-8").replace("{client}", a.name.strip())
    (mine / "context.md").write_text(text, encoding="utf-8")
    print(f"Made {mine} with context.md and {', '.join(FOLDERS)}. Fill context.md with the client before any other work.")


def cmd_check(a):
    home = pathlib.Path(a.dir)

    def git(*args):
        return subprocess.run(["git", "-C", str(home), *args], capture_output=True, text=True)
    if git("rev-parse", "--is-inside-work-tree").returncode:
        print(f"{home} isn't in a git repository, so git shares nothing from it.")
        return 0
    names = [n for n in git("ls-files", "-z", "--cached", "--others", "--exclude-standard", ".").stdout.split("\0") if n]
    bad = []
    for n in names:
        f = home / n
        if PRIVATE.search(n):
            bad.append(f"{n}: client data, records or keys belong outside git")
        elif f.is_file() and f.stat().st_size < 2_000_000:
            for i, line in enumerate(f.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
                if KEYS.search(line):
                    bad.append(f"{n}, line {i}: looks like a key. Take it out, and replace the key if it was ever pushed")
    for b in bad:
        print("  " + b)
    print(f"{len(names)} files are in git's reach, {len(bad)} to fix first." if bad else f"{len(names)} files are in git's reach and none looks private.")
    remote = git("remote", "-v").stdout.split()
    if len(remote) > 1:
        print(f"This repository pushes to {re.sub('//[^@/]*@', '//', remote[1])}. Is it private? A client's name in a public one can't be taken back.")
    return 1 if bad else 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name, run in (("start", cmd_start), ("client", cmd_client), ("check", cmd_check)):
        p = sub.add_parser(name)
        p.add_argument("dir")
        if name == "client":
            p.add_argument("name")
        p.set_defaults(run=run)
    a = ap.parse_args(argv)
    return a.run(a) or 0


if __name__ == "__main__":
    sys.exit(main())
