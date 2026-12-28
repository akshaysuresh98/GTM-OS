#!/usr/bin/env python3
"""Write the module index: catalog.json for programs and agents, MODULES.md for people.

The folders stay flat, so every path people already use keeps working. The index gives them an order.
.github/module-groups.json holds what a person writes: the groups, and when to pick each module. Skills,
versions, scripts and shared files are read from the folders, so the index can't claim what isn't there.

  python3 .github/scripts/build_catalog.py            # write both files
  python3 .github/scripts/build_catalog.py --check    # exit 1 when something is missing or out of date (CI)

It also fails when a module is in no group or in two, when README.md doesn't link to it, or when a skill sends
people to a neighbour that doesn't exist. Standard library only.
"""
import collections
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
SITE = "https://github.com/akshaysuresh98/GTM-OS"
# Work inside a toolkit or an app beside them, so the skill folder alone isn't enough.
NEEDS_MODULE = {"investor-outreach", "job-search-crm"}
WORD = r"[a-z0-9]+(?:-[a-z0-9]+)+"
NOT_SKILLS = {"contact-data", "one-off", "set-up", "short-video", "twelve-role"}  # hyphenated words in those lines


def load(name):
    return json.loads((ROOT / ".github" / name).read_text(encoding="utf-8"))


def header(text, key):
    m = re.search(rf"^\s*{key}:\s*(.+)$", text.split("\n---", 1)[0], re.M)
    return m.group(1).strip().strip('"') if m else ""


def skill_entry(path, shared):
    text = path.read_text(encoding="utf-8")
    carried = shared["skills"].get(path.parent.name, [])
    own = sorted(p.name for p in path.parent.glob("scripts/*.py") if p.name not in carried and not p.name.startswith("test_"))
    return {"name": path.parent.name, "path": str(path.parent.relative_to(ROOT)), "version": header(text, "version"),
            "own_scripts": own, "shared_files": sorted(carried), "outreach_rules": "compliance-and-safety.md" in carried}


def catalog():
    groups, shared = load("module-groups.json")["groups"], load("shared-files.json")
    out = []
    for g in groups:
        mods = []
        for name, pick in g["modules"].items():
            home = ROOT / name
            mods.append({"name": name, "path": name, "pick_when": pick,
                         "works_alone": name not in NEEDS_MODULE,
                         "automations": any((home / "automations").glob("*.sh")),
                         "example": f"{name}/examples/run-example.sh" if (home / "examples" / "run-example.sh").exists() else None,
                         "skills": [skill_entry(p, shared) for p in sorted(home.glob("skills/*/SKILL.md"))]})
        out.append({"id": g["id"], "name": g["name"], "about": g["about"], "modules": mods})
    return {"_note": "Written by .github/scripts/build_catalog.py. Edit .github/module-groups.json, not this file.",
            "repository": SITE, "license": "GPL-3.0", "modules": sum(len(g["modules"]) for g in out),
            "skills": sum(len(m["skills"]) for g in out for m in g["modules"]), "groups": out}


def markdown(cat, shared):
    lines = ["# Module index", "",
             "<!-- Written by .github/scripts/build_catalog.py. Edit .github/module-groups.json, then run it. -->", "",
             f"{cat['modules']} modules and {cat['skills']} skills in {len(cat['groups'])} groups. The folders stay flat, so links and install "
             "commands keep working. [catalog.json](catalog.json) has the same index for programs and agents, and the "
             "[README](README.md) says more about each module.", "",
             "**Outreach rules** means that the skill writes to people outside your company, so it carries "
             "[COMPLIANCE_AND_SAFETY.md](COMPLIANCE_AND_SAFETY.md) and won't clear anyone without a never-contact list.", ""]
    for g in cat["groups"]:
        lines += [f"## {g['name']}", "", g["about"], "", "| Module | Pick it when | Skills | Outreach rules |", "|---|---|---|---|"]
        for m in g["modules"]:
            n = len(m["skills"])
            rules = sum(s["outreach_rules"] for s in m["skills"])
            say = "" if not rules else "yes" if n == 1 or m["name"] in NEEDS_MODULE else f"{rules} of {n} skills"
            lines.append(f"| [{m['name']}]({m['name']}/) | {m['pick_when']} | {n} | {say} |")
        lines.append("")
    users = collections.Counter(f for files in shared["skills"].values() for f in files)
    lines += ["## Shared rules and checks", "",
              "Each one has a single original. Skills carry an exact copy, so one folder can be installed alone, and a check fails when a copy "
              "differs. Change the original, then run `python3 .github/scripts/sync_shared.py`.", "",
              "| File | The original | Skills that carry a copy |", "|---|---|---|"]
    for f, src in sorted(shared["sources"].items(), key=lambda kv: (-users[kv[0]], kv[0])):
        lines.append(f"| `{f}` | [{src}]({src}) | {users[f]} |")
    lines += ["", "Facts about one company (ICP, voice, claims, proof, scoring) are never in this repo. They live in that company's own "
              "[company-brain](company-brain/) folder, or in the skill's `templates/context.md` once it is filled in, and every role reads them there.", ""]
    return "\n".join(lines)


def problems(cat):
    out = []
    placed = collections.Counter(m["name"] for g in cat["groups"] for m in g["modules"])
    folders = {p.parent.name for p in ROOT.glob("*/README.md")}
    out += [f"{n} is a module folder and is in no group in .github/module-groups.json" for n in sorted(folders - set(placed))]
    out += [f"{n} is in .github/module-groups.json, and there is no such folder" for n in sorted(set(placed) - folders)]
    out += [f"{n} is in {c} groups" for n, c in placed.items() if c > 1]
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    out += [f"README.md doesn't link to {n}" for n in sorted(folders) if f"]({n}/)" not in readme]
    known = folders | {p.parent.name for p in ROOT.glob("*/skills/*/SKILL.md")}
    for p in sorted(ROOT.glob("*/skills/*/SKILL.md")):
        text = p.read_text(encoding="utf-8")
        near = re.findall(r"\*\*Use another skill when:\*\*(.*)", text)
        names = set(re.findall(rf"\b{WORD}\b", " ".join(near))) | set(re.findall(rf"\buse ({WORD})\b", header(text, "description")))
        out += [f"{p.parent.name} sends people to {n}, which isn't here" for n in sorted(names - known - NOT_SKILLS)]
    return out


def main():
    cat, shared = catalog(), load("shared-files.json")
    files = {"catalog.json": json.dumps(cat, indent=2, ensure_ascii=False) + "\n", "MODULES.md": markdown(cat, shared)}
    probs = problems(cat)
    for name, text in files.items():
        path = ROOT / name
        if "--check" in sys.argv[1:]:
            if not path.exists() or path.read_text(encoding="utf-8") != text:
                probs.append(f"{name} is out of date. Run python3 .github/scripts/build_catalog.py")
        else:
            path.write_text(text, encoding="utf-8")
    for p in probs:
        print(p)
    print(f"{cat['modules']} modules, {cat['skills']} skills, {len(cat['groups'])} groups; {len(probs)} problem(s).")
    return 1 if probs else 0


if __name__ == "__main__":
    sys.exit(main())
