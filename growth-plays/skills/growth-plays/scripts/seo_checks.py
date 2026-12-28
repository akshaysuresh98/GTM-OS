#!/usr/bin/env python3
"""Search and AI-search checks that need numbers, not judgement. Reads exports, changes nothing.

Each check reads a CSV exported from a search console, a crawler or a rank tool and prints
what needs a person's decision. Nothing here edits a page, a redirect or robots.txt.

  seo_checks.py decay --pages pages.csv [--drop 0.2] [--min-clicks 50]
      pages.csv: page, clicks_now, clicks_before, impressions_now, impressions_before,
      position_now, position_before, [clicks_last_year]. "now" and "before" are two equal
      windows (28 days each is the usual pair). Flags pages whose clicks fell by --drop or
      more, names the likely cause (lost rank, lost demand, or fewer clicks at the same rank)
      and marks it seasonal when the same window a year ago was just as low.
  seo_checks.py ctr --pages pages.csv
      pages.csv: page, position, impressions, clicks. Builds your own site's click rate for
      each position band (1-3, 4-6, 7-10) and lists pages in the top 10 that sit under it:
      title and description candidates. Your own average, not an industry benchmark.
  seo_checks.py cannibal --pairs pairs.csv [--min-impressions 50]
      pairs.csv: query, page, clicks, impressions, position. Lists queries on which several
      of your pages draw impressions, proposes the page with the most clicks as the keeper,
      and marks pairs where both rank on page one as "check intent first" (they may serve
      different intents and be fine).
  seo_checks.py clusters --serps serps.csv [--overlap 4]
      serps.csv: keyword, volume, url (one row per result in the top 10). Keywords that share
      at least --overlap result URLs belong on one page; each group is named after its
      highest-volume keyword.
  seo_checks.py titles --crawl crawl.csv
      crawl.csv: url, title, meta, indexable (yes/no). Missing or duplicate titles and
      descriptions on indexable pages, and lengths outside about 30-65 (title) and 70-160
      (description) characters.
  seo_checks.py linkgap --links links.csv --us yoursite.com --competitors a.com,b.com [--min 2] [--no-links-yet]
      links.csv: site, links_to, page, [about]. One row per link, from a link tool's export for you
      and for each competitor: the site that links, the domain it links to, and the page the link is
      on. Lists sites that link to --min competitors or more and not to you. It stops when your own
      links or a named competitor's aren't in the file, because the list would be wrong without them.
  seo_checks.py robots --robots robots.txt [--path /]
      For each AI crawler name in the list below, whether robots.txt lets it fetch --path,
      and which group of rules decided. Separates bots that answer users from bots that
      gather training data, because blocking the first kind removes you from AI answers.
      A "user" bot fetches a page because a person asked for it, and OpenAI and Perplexity say
      theirs may ignore robots.txt, so a block there may do nothing. Google-Extended covers
      Gemini, not Google Search, AI Overviews or AI Mode.
      Crawler names change: check each vendor's current list before acting. A CDN or
      firewall can still block a bot robots.txt allows, so test with a live fetch too.

Exit codes: 0 nothing flagged, 1 something flagged, 2 bad input. Standard library only.
"""
import argparse, csv, sys
from collections import defaultdict

AI_BOTS = [("GPTBot", "training"), ("OAI-SearchBot", "answers"), ("ChatGPT-User", "user"),
           ("ClaudeBot", "training"), ("Claude-SearchBot", "answers"), ("Claude-User", "user"),
           ("PerplexityBot", "answers"), ("Perplexity-User", "user"),
           ("Google-Extended", "training"), ("Bingbot", "answers"), ("CCBot", "training")]


def rows(path, need):
    with open(path, newline="", encoding="utf-8") as f:
        r = [{(k or "").strip().lower(): (v or "").strip() for k, v in x.items()} for x in csv.DictReader(f)]
    if not r or set(need) - set(r[0]):
        raise ValueError(f"{path} needs columns: {', '.join(need)}")
    return r


def num(v, who):
    try:
        return float(str(v).replace(",", "").rstrip("%") or 0)
    except ValueError:
        raise ValueError(f"{who}: '{v}' is not a number")


def decay(a):
    flagged = 0
    for r in rows(a.pages, ["page", "clicks_now", "clicks_before", "impressions_now", "impressions_before", "position_now", "position_before"]):
        p = r["page"]
        cn, cb = num(r["clicks_now"], p), num(r["clicks_before"], p)
        if cb < a.min_clicks or cb == 0 or (cb - cn) / cb < a.drop:
            continue
        flagged += 1
        inow, ibef = num(r["impressions_now"], p), num(r["impressions_before"], p)
        pnow, pbef = num(r["position_now"], p), num(r["position_before"], p)
        if pnow - pbef >= 1:
            cause = f"lost rank ({pbef:g} to {pnow:g})"
        elif ibef and (ibef - inow) / ibef >= a.drop:
            cause = f"less demand or lost queries (impressions {ibef:g} to {inow:g})"
        else:
            cause = "fewer clicks at the same rank (title, or an answer box above it)"
        seasonal = ""
        if r.get("clicks_last_year"):
            ly = num(r["clicks_last_year"], p)
            seasonal = " · seasonal: likely" if ly and ly <= cn * 1.1 else " · seasonal: no"
        print(f"  DECAY {p}: clicks {cb:g} to {cn:g} (-{(cb - cn) / cb:.0%}) · cause: {cause}{seasonal}")
    print(f"{flagged} page(s) losing clicks. Refresh only the part that aged; re-read in one window.")
    return 1 if flagged else 0


def band(pos):
    return "1-3" if pos <= 3 else "4-6" if pos <= 6 else "7-10" if pos <= 10 else None


def ctr(a):
    rs = rows(a.pages, ["page", "position", "impressions", "clicks"])
    agg = defaultdict(lambda: [0.0, 0.0])
    for r in rs:
        b = band(num(r["position"], r["page"]))
        if b:
            agg[b][0] += num(r["clicks"], r["page"]); agg[b][1] += num(r["impressions"], r["page"])
    avg = {b: (c / i if i else 0) for b, (c, i) in agg.items()}
    print("Your own click rate by position: " + ", ".join(f"{b}: {avg[b]:.1%}" for b in sorted(avg)))
    flagged = 0
    for r in rs:
        b = band(num(r["position"], r["page"]))
        imp = num(r["impressions"], r["page"])
        if not b or not imp:
            continue
        rate = num(r["clicks"], r["page"]) / imp
        if rate < avg[b] * 0.8:
            flagged += 1
            print(f"  LOW CTR {r['page']}: {rate:.1%} at position {r['position']} (your average {avg[b]:.1%}); rewrite title and description only")
    return 1 if flagged else 0


def cannibal(a):
    byq = defaultdict(list)
    for r in rows(a.pairs, ["query", "page", "clicks", "impressions", "position"]):
        if num(r["impressions"], r["query"]) >= a.min_impressions:
            byq[r["query"].lower()].append(r)
    flagged = 0
    for q, ps in sorted(byq.items()):
        if len({p["page"] for p in ps}) < 2:
            continue
        flagged += 1
        ps.sort(key=lambda p: -num(p["clicks"], q))
        keep, others = ps[0], ps[1:]
        both_top = all(num(p["position"], q) <= 10 for p in ps)
        note = " · both on page one: check intent first" if both_top else ""
        print(f"  QUERY \"{q}\": {len(ps)} pages{note}")
        print(f"    keep {keep['page']} (clicks {keep['clicks']}, position {keep['position']})")
        for o in others:
            print(f"    other {o['page']} (clicks {o['clicks']}, position {o['position']}): merge and redirect, re-aim, or leave")
    print(f"{flagged} query(ies) with competing pages. Every redirect or noindex waits for a yes.")
    return 1 if flagged else 0


def clusters(a):
    urls, vol = defaultdict(set), {}
    for r in rows(a.serps, ["keyword", "volume", "url"]):
        k = r["keyword"].lower()
        urls[k].add(r["url"].rstrip("/").lower())
        vol[k] = num(r["volume"], k)
    keys = sorted(urls)
    parent = {k: k for k in keys}

    def find(k):
        while parent[k] != k:
            parent[k] = parent[parent[k]]; k = parent[k]
        return k
    for i, x in enumerate(keys):
        for y in keys[i + 1:]:
            if len(urls[x] & urls[y]) >= a.overlap:
                parent[find(x)] = find(y)
    groups = defaultdict(list)
    for k in keys:
        groups[find(k)].append(k)
    out = sorted(groups.values(), key=lambda g: -sum(vol[k] for k in g))
    for g in out:
        head = max(g, key=lambda k: vol[k])
        print(f"  CLUSTER \"{head}\": {len(g)} keyword(s), volume {sum(vol[k] for k in g):g}: {', '.join(sorted(g))}")
    print(f"{len(out)} page(s) for {len(keys)} keyword(s) at an overlap of {a.overlap} shared results.")
    return 0


def titles(a):
    rs = [r for r in rows(a.crawl, ["url", "title", "meta", "indexable"]) if r["indexable"].lower() in ("yes", "y", "true", "1")]
    probs = []
    for field, lo, hi in (("title", 30, 65), ("meta", 70, 160)):
        seen = defaultdict(list)
        for r in rs:
            v = r[field]
            if not v:
                probs.append(f"{r['url']}: no {field}")
                continue
            seen[v.lower()].append(r["url"])
            if not lo <= len(v) <= hi:
                probs.append(f"{r['url']}: {field} is {len(v)} characters (aim for {lo}-{hi})")
        for v, us in seen.items():
            if len(us) > 1:
                probs.append(f"same {field} on {len(us)} pages: {', '.join(us)}")
    for p in probs:
        print("  PROBLEM " + p)
    print(f"{len(rs)} indexable page(s); {len(probs)} problem(s).")
    return 1 if probs else 0


def host(v):
    """A bare host name, so https://www.site.com/page and site.com are one site."""
    h = v.strip().lower().split("://", 1)[-1].split("/", 1)[0].split("?", 1)[0].split(":", 1)[0].strip(".")
    return h[4:] if h.startswith("www.") else h


def linkgap(a):
    us, rivals = host(a.us), sorted({host(c) for c in a.competitors.split(",") if c.strip()})

    def within(h, owner):
        return h == owner or h.endswith("." + owner)
    sites, ours, seen = {}, set(), set()
    for r in rows(a.links, ["site", "links_to", "page"]):
        site, to = host(r["site"]), host(r["links_to"])
        if not site or not to:
            raise ValueError("every row needs a site and links_to")
        if within(to, us):
            ours.add(site)
        for c in rivals:
            if within(to, c):
                seen.add(c)
                sites.setdefault(site, {}).setdefault(c, (r["page"], r.get("about", "")))
    if not ours and not a.no_links_yet:
        raise ValueError(f"{a.links} has no link to {us}, so every site would look like a gap. Add your own export, or pass --no-links-yet if you have none")
    if set(rivals) - seen:
        raise ValueError(f"{a.links} has no link to {', '.join(sorted(set(rivals) - seen))}. Add that export, or leave the name out")
    gaps = [(s, to) for s, to in sites.items() if len(to) >= a.min and s not in ours and not any(within(s, o) for o in (us, *rivals))]
    for s, to in sorted(gaps, key=lambda g: (-len(g[1]), g[0])):
        print(f"  SITE {s}: links to {len(to)} ({', '.join(sorted(to))})")
        for page, about in sorted(set(to.values())):
            print(f"    {page}{' · ' + about if about else ''}")
    print(f"{len(gaps)} site(s) link to {a.min} or more of {len(rivals)} competitor(s) and not to you. Open each page before you decide it's worth a pitch.")
    return 1 if gaps else 0


def robots(a):
    groups, cur, last_ua = [], None, False
    with open(a.robots, encoding="utf-8") as f:
        for raw in f:
            line = raw.split("#", 1)[0].strip()
            if ":" not in line:
                continue
            k, v = (s.strip() for s in line.split(":", 1))
            k = k.lower()
            if k == "user-agent":
                if not last_ua:
                    cur = {"agents": [], "rules": []}; groups.append(cur)
                cur["agents"].append(v.lower()); last_ua = True
            elif k in ("allow", "disallow") and cur is not None:
                cur["rules"].append((k, v)); last_ua = False
            else:
                last_ua = False

    def allowed(bot):
        g = [x for x in groups if bot.lower() in x["agents"]] or [x for x in groups if "*" in x["agents"]]
        if not g:
            return True, "no rule applies"
        best = None
        for x in g:
            for k, v in x["rules"]:
                if v and a.path.startswith(v.rstrip("*").rstrip("$")) and (best is None or len(v) > len(best[1]) or (len(v) == len(best[1]) and k == "allow")):
                    best = (k, v)
        who = "own group" if bot.lower() in g[0]["agents"] else "the * group"
        if best is None:
            return True, f"{who}, nothing matches {a.path}"
        return best[0] == "allow", f"{who}: {best[0].title()}: {best[1]}"
    blocked_answers = 0
    for bot, kind in AI_BOTS:
        ok, why = allowed(bot)
        if not ok and kind != "training":
            blocked_answers += 1
        print(f"  {bot:18} {kind:9} {'allowed' if ok else 'BLOCKED'} ({why})")
    print("Keeping training crawlers out is your call; keeping answer crawlers out means AI answers can't cite you. Edit robots.txt only on a yes.")
    return 1 if blocked_answers else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = ap.add_subparsers(dest="cmd", required=True)
    p = s.add_parser("decay"); p.add_argument("--pages", required=True); p.add_argument("--drop", type=float, default=0.2); p.add_argument("--min-clicks", type=float, default=50)
    p = s.add_parser("ctr"); p.add_argument("--pages", required=True)
    p = s.add_parser("cannibal"); p.add_argument("--pairs", required=True); p.add_argument("--min-impressions", type=float, default=50)
    p = s.add_parser("clusters"); p.add_argument("--serps", required=True); p.add_argument("--overlap", type=int, default=4)
    p = s.add_parser("titles"); p.add_argument("--crawl", required=True)
    p = s.add_parser("linkgap"); p.add_argument("--links", required=True); p.add_argument("--us", required=True); p.add_argument("--competitors", required=True); p.add_argument("--min", type=int, default=2); p.add_argument("--no-links-yet", action="store_true")
    p = s.add_parser("robots"); p.add_argument("--robots", required=True); p.add_argument("--path", default="/")
    a = ap.parse_args()
    try:
        return {"decay": decay, "ctr": ctr, "cannibal": cannibal, "clusters": clusters, "titles": titles, "linkgap": linkgap, "robots": robots}[a.cmd](a)
    except (OSError, ValueError) as e:
        print(f"bad input: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
