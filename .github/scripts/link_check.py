#!/usr/bin/env python3
"""Every link inside the repo goes somewhere, and every script a README tells people to run is there.

Checks, in every markdown file: relative links and images, #headings in them, and any .py, .sh, .toml, .sql or .csv
path that starts with a module's folder name. Web links are left alone, because a site being down shouldn't fail a build.

  python3 .github/scripts/link_check.py
Exit 0 when all of them resolve, 1 when one doesn't. Standard library only.
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
SKIP = {".git", "node_modules", "dist", "out", "runs"}
LINK = re.compile(r"!?\[[^\]]*\]\(\s*<?([^)\s>]+)>?[^)]*\)")
FENCE = re.compile(r"^(```|~~~).*?^\1", re.S | re.M)
CODE = re.compile(r"`[^`\n]*`")


def anchors(text):
    """The #ids GitHub gives the headings of a page."""
    seen, out = {}, set()
    for h in re.findall(r"^#{1,6}\s+(.+?)\s*#*$", FENCE.sub("", text), re.M):
        h = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", h).replace("`", "").replace("*", "")
        slug = re.sub(r"[^\w\- ]", "", h.strip().lower()).replace(" ", "-")
        n = seen.get(slug, 0)
        seen[slug] = n + 1
        out.add(f"{slug}-{n}" if n else slug)
    return out | set(re.findall(r"<a (?:id|name)=\"([^\"]+)\"", text))


def check(root):
    pages = [p for p in sorted(root.rglob("*.md")) if not SKIP & set(p.relative_to(root).parts)]
    modules = sorted(p.parent.name for p in root.glob("*/README.md"))
    paths = re.compile(r"(?<![\w./$-])((?:" + "|".join(map(re.escape, modules)) + r")/[\w./-]+\.(?:py|sh|toml|sql|csv))\b") if modules else None
    bad, links = [], 0
    for p in pages:
        here, text = p.relative_to(root), p.read_text(encoding="utf-8")
        for m in LINK.finditer(CODE.sub("", FENCE.sub("", text))):
            target = m.group(1)
            if re.match(r"[a-z][a-z0-9+.-]*:|//", target, re.I):
                continue
            links += 1
            path, _, heading = target.partition("#")
            to = (p.parent / path).resolve() if path else p
            if not to.is_relative_to(root.resolve()) or not to.exists():
                bad.append(f"{here}: links to {target}, which isn't there")
            elif heading and to.suffix == ".md" and heading.lower() not in anchors(to.read_text(encoding="utf-8")):
                bad.append(f"{here}: links to {target}, and that page has no such heading")
        for m in paths.finditer(text) if paths else ():
            if not (root / m.group(1)).exists() and "/out/" not in m.group(1):
                bad.append(f"{here}: names {m.group(1)}, which isn't there")
    return pages, links, bad


def main():
    pages, links, bad = check(ROOT)
    for b in bad:
        print(b)
    print(f"{len(pages)} pages, {links} links inside the repo; {len(bad)} broken.")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
