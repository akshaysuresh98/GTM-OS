#!/usr/bin/env python3
"""Check that every SKILL.md header (and any other markdown header) is valid YAML that skill loaders accept.

Why: Claude Code still loads a skill whose header fails to parse, but with no fields set, so its
description is lost and it stops triggering; claude.ai uploads and skill packagers refuse unknown keys.
A plain (unquoted) value that contains ": " or " #" is the usual cause. Quote such values.

Checks, standard library only (PyYAML is used as well when it is installed):
  - the header opens on line 1 with --- and closes with ---
  - SKILL.md uses only the Agent Skills keys: name, description, license, compatibility, metadata, allowed-tools
  - name matches the folder, lower case letters, digits and hyphens, 64 characters at most
  - description is present and 1,024 characters at most
  - no plain value contains ": " or " #" or starts with a YAML indicator character
  - every other markdown file that opens with a header parses the same way

  python3 .github/scripts/frontmatter_check.py .   # scan GTM-OS from its root
  python3 .github/scripts/frontmatter_check.py some/dir
Exit 0 when clean, 1 when a header is invalid.
"""
import json
import pathlib
import re
import sys

KEYS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
INDICATORS = set("-?:,[]{}#&*!|>'\"%@`")
SKIP = {".git", "node_modules", "__pycache__", "dist", "portable"}


def scalar_problem(value):
    v = value.strip()
    if not v:
        return None
    if v[0] == '"':
        try:
            json.loads(v)
            return None
        except ValueError:
            return "double-quoted value does not close or escape properly"
    if v[0] == "'":
        return None if len(v) > 1 and v.endswith("'") and "''" not in v[1:-1].replace("''", "") else "single-quoted value does not close"
    if re.fullmatch(r"\{[A-Za-z_][\w .-]*\}", v):
        return None  # a template placeholder such as {owner}, filled in before use
    if v[0] in INDICATORS and v not in ("|", ">", "|-", ">-"):
        return f"plain value starts with {v[0]!r}; quote it"
    if ": " in v or v.endswith(":"):
        return 'plain value contains ": "; quote it'
    if " #" in v:
        return 'plain value contains " #" (read as a comment); quote it'
    return None


def check_header(path, is_skill):
    text = path.read_text(encoding="utf-8", errors="replace")
    problems = []
    if not text.startswith("---\n"):
        return ["header must start on line 1 with ---"] if is_skill else []
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        return ["header has no closing ---"]
    block = m.group(1)
    fields = {}
    for line in block.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line[0] in " \t":
            if line.lstrip().startswith("- "):
                continue
            k, sep, v = line.strip().partition(":")
            if sep and v.strip():
                p = scalar_problem(v)
                if p:
                    problems.append(f"{k.strip()}: {p}")
            continue
        k, sep, v = line.partition(":")
        if not sep:
            problems.append(f"line is not key: value: {line[:60]}")
            continue
        k = k.strip()
        fields[k] = v.strip()
        p = scalar_problem(v)
        if p:
            problems.append(f"{k}: {p}")
    try:
        import yaml  # optional
        data = yaml.safe_load(re.sub(r":[ ]+(\{[A-Za-z_][\w .-]*\})[ ]*$", r": '\1'", block, flags=re.M))
        if not isinstance(data, dict):
            problems.append("header is not a key: value map")
    except ImportError:
        pass
    except Exception as e:  # yaml.YAMLError
        problems.append("YAML does not parse: " + str(e).splitlines()[0])
    if is_skill:
        for k in fields:
            if k not in KEYS:
                problems.append(f"key {k!r} is not an Agent Skills key (put it under metadata)")
        name = fields.get("name", "").strip("\"'")
        if name != path.parent.name:
            problems.append(f"name {name!r} does not match folder {path.parent.name!r}")
        if not re.fullmatch(r"[a-z0-9-]{1,64}", name or "-"):
            problems.append("name must be lower case letters, digits and hyphens, 64 at most")
        desc = fields.get("description", "")
        if desc.startswith('"'):
            try:
                desc = json.loads(desc)
            except ValueError:
                pass
        if not desc:
            problems.append("description is missing")
        elif len(desc) > 1024:
            problems.append(f"description is {len(desc)} characters (1,024 at most)")
    return problems


def main():
    root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parents[2])
    bad = 0
    n = 0
    for p in sorted(root.rglob("*.md")):
        parts = p.relative_to(root).parts
        if SKIP & set(parts) or (parts[0] == "examples" and "out" in parts):
            continue
        is_skill = p.name == "SKILL.md"
        probs = check_header(p, is_skill)
        n += is_skill
        for pr in probs:
            print(f"{p.relative_to(root)}: {pr}")
        bad += bool(probs)
    print(f"Checked {n} SKILL.md files and other headers: {bad} file(s) with problems.")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
