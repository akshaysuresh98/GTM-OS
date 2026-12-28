#!/usr/bin/env python3
"""Keep the copies of shared files inside each skill the same as their originals.

Many skills run the same few checks. Each skill carries its own copy, so that copying one skill folder
into .claude/skills is enough to use it. .github/shared-files.json lists which skill carries what.
Edit the original, never a copy, then run this.

  python3 .github/scripts/sync_shared.py            # write the copies
  python3 .github/scripts/sync_shared.py --check    # exit 1 if a copy is missing or differs (CI)
Standard library only.
"""
import json
import pathlib
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]


def pairs():
    m = json.loads((ROOT / ".github" / "shared-files.json").read_text(encoding="utf-8"))
    for skill, names in m["skills"].items():
        home = next(iter(ROOT.glob(f"*/skills/{skill}/SKILL.md")), None)
        if home is None:
            raise SystemExit(f"shared-files.json names {skill}, which is not a skill here")
        for n in names:
            yield ROOT / m["sources"][n], home.parent / ("references" if n.endswith(".md") else "scripts") / n
    for first, others in m.get("same", {}).items():     # not inside a skill, still one file in several places
        for o in others:
            yield ROOT / first, ROOT / o


def main():
    only_check = "--check" in sys.argv[1:]
    stale = n = 0
    for src, dst in pairs():
        n += 1
        if dst.exists() and dst.read_bytes() == src.read_bytes():
            continue
        stale += 1
        if only_check:
            print(f"differs from its original: {dst.relative_to(ROOT)} (original: {src.relative_to(ROOT)})")
        else:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dst)
    print(f"{n} copies; {stale} {'out of step' if only_check else 'written'}.")
    return 1 if only_check and stale else 0


if __name__ == "__main__":
    sys.exit(main())
