#!/usr/bin/env python3
"""Lay out a shared brain folder for one kind of go-to-market work, ready to fill.

A brain is the set of files people and agents read before they act and write to after.
Every kind below shares the same rules: one name per company everywhere (so a signal, a
person and a call can be joined), every fact has a source and a date, a person approves
anything that goes out, and a weekly upkeep pass keeps it current.

  brain_scaffold.py list
  brain_scaffold.py make --kind abm --out ./abm-brain [--force]
  brain_scaffold.py check --kind abm --dir ./abm-brain

Kinds: abm, sales, gtm, paid-ads, sale-season, brand, product-visuals, team-os.
`make` writes the folder (it refuses to write over an existing file unless --force).
`check` lists files that are missing or still hold "[fill in]" placeholders.

Exit codes: 0 ok, 1 check found missing or unfilled files, 2 bad input. Standard library only.
"""
import argparse, pathlib, sys

F = "[fill in]"
UPKEEP = """# Weekly upkeep

Run once a week. Propose each change with its source; a person approves before it is written.

1. Add what happened this week (calls, deals, tests, replies) to the right file, with date and source.
2. Mark facts older than 90 days that nobody has confirmed, and ask their owner.
3. List contradictions between files (two prices, two ICPs, a claim the proof file doesn't back).
4. Move anything settled into decisions, with the reason, so nobody reopens it without a new one.
5. Say which agent prompts read a file that changed, so their next run uses it.
"""


def md(title, *sections):
    out = [f"# {title}", ""]
    for s in sections:
        out += [f"## {s}", F, ""]
    return "\n".join(out)


KINDS = {
    "abm": {
        "about": "Account-based work on every target account, not only the top few: what won before, who is in each buying group, which pages went out and who passed them on, and which signals really led to meetings.",
        "files": {
            "deals/won-and-lost.md": md("Won and lost deals", "Won (deal, size, cycle length, why we won, source)", "Lost (deal, who we lost to, why, source)", "What the wins share"),
            "accounts/accounts.csv": "account,domain,tier,owner,decision_maker,champion,users,signals,last_touch\n",
            "pages/pages.csv": "account,page_url,recipient,date_sent,viewers,first_view,unknown_viewers,latest_view,who_next\n",
            "calls/call-notes.md": md("Call notes", "Call (date, account, who joined)", "What they said, in their words", "Questions left open"),
            "positioning/positioning.md": md("Positioning", "What we do in one line", "Case studies we may name", "Numbers for the value calculator, with their source"),
            "signals/signal-yield.csv": "account,signal,acted_on,meeting\n",
            "agents/agents.md": md("Agents that read this brain", "Intent reader: which accounts show a reason to act this week", "Brief writer: buying group, this year's goals, how we map to them", "Page writer: one page per account, for a person to review"),
        },
    },
    "sales": {
        "about": "Buyer finding, research and first drafts that all draw on one record of your ICP, every past conversation and your writing voice.",
        "files": {
            "icp/icp.md": md("Who we sell to", "Companies that fit", "Who we turn down", "Evidence from won deals"),
            "personas/personas.md": md("People in a deal", "Who decides and what they answer for", "Who feels the problem daily", "Who uses it"),
            "accounts/accounts.csv": "account,domain,stage,owner,last_touch,next_step\n",
            "calls/call-notes.md": md("Call notes", "Call (date, account, people)", "Their words", "Next step and owner"),
            "objections/objections.md": md("Objections", "What they say (exact words)", "What answers it, with proof"),
            "pipeline/pipeline.md": md("Pipeline", "Open deals and next steps", "Deals gone quiet"),
            "voice/voice.md": md("How we write", "Tone and length", "Words we never use", "Messages that got answers"),
            "competitors/competitors.md": md("Competitors", "Who we meet", "Why we win and lose, from real deals", "What to say and never say"),
        },
    },
    "gtm": {
        "about": "One shared memory for the whole go-to-market, where every file uses the same company name, so one account's signals, people and calls can be read together.",
        "files": {
            "accounts/companies.csv": "company,domain,owner,stage,last_touch\n",
            "accounts/call-notes.md": md("Call notes", "Call (date, company, people)", "What they said"),
            "graph/signals.md": md("Signals", "Hiring", "Funding", "Product use"),
            "graph/people.md": md("People", "Champions", "Buyers", "Blockers"),
            "positioning/value-prop.md": md("Value proposition", "The one line every team repeats", "Proof behind it"),
            "positioning/competitors.md": md("Competitors", "Who we lose to and why"),
            "principles/preferences.md": md("Preferences", "Company-wide rules", "Per-person rules"),
            "principles/lessons.md": md("Lessons", "On the ICP", "On outreach"),
            "skills/usage.md": md("Which skills get used", "Skill, how often, what it fed"),
        },
    },
    "paid-ads": {
        "about": "One feedback loop on every ad tested: what each ad was there to prove, what happened, why, and what buyers say in their own words.",
        "files": {
            "ads/tags.md": md("Ad tags", "Angle", "Format", "Audience", "Awareness stage"),
            "ads/hypotheses.csv": "ad,launched,hypothesis,result_that_proves_it,what_a_loss_teaches\n",
            "verdicts/results.csv": "ad,days,spend,results,cost_per_result,verdict,deciding_number\n",
            "verdicts/decision-rules.md": md("Decision rules", "Target cost per result", "Spend gate before reading", "When to stop, rework or grow"),
            "learnings/batches.md": md("Learnings", "Batch (dates, bet, result, lesson)"),
            "customers/reviews.md": md("Reviews", "Ours (exact words, link, date)", "Competitors' (exact words, link, date)"),
            "customers/calls.md": md("Calls and surveys", "Exact words, who, date"),
            "market/comments.md": md("Comments and forums", "Under our ads", "Community threads on the category"),
        },
    },
    "sale-season": {
        "about": "One playbook for a big sale season that ads, email, site, offer and support all run from, so no team promises what another doesn't show.",
        "files": {
            "promo/promo.md": md("The sale", "Dates", "Separate sale campaign; share of spend the evergreen campaigns keep"),
            "launch/day-one.md": md("Day-one ads", "Best evergreen ads with the sale on top", "Last year's sale winners"),
            "winners/winners.md": md("Winners", "When a strong ad gets an ad set of its own; moving and still ads kept in separate sets"),
            "pacing/pacing.md": md("Pacing", "Start date", "Budget steps"),
            "email/email.md": md("Email", "Deepest discount and flash sales (list only)", "Send calendar"),
            "offer/offer.md": md("Offer", "Offer, guarantee and stock wording used on ads, site and support"),
            "exit/exit.md": md("Ending the sale", "How prospecting ads switch to a season offer without naming the sale"),
            "guardrails/guardrails.md": md("Guardrails", "Blended return floor", "Acquisition cost ceiling", "Stock minimum per product"),
        },
    },
    "brand": {
        "about": "Everything a creative agent reads before a brief: products, what may be claimed, the brand kit, the shot list and the ads that already worked.",
        "files": {
            "products/catalog.csv": "sku,name,price,image,landing_page,hero (y/n)\n",
            "products/claims.md": md("Claims", "What we may say, with proof", "What we never say"),
            "brand-kit/palette.md": md("Palette", "Colour, code, where it goes"),
            "brand-kit/typography.md": md("Typography", "Fonts, sizes, weights"),
            "collections/current.md": md("Current collection or campaign", "Brief", "Hero products"),
            "art-direction/shot-list.md": md("Shot list", "Angles", "Props", "Models", "Light"),
            "art-direction/references.md": md("Visual references", "What to copy the structure from, and why"),
            "voice/tone.md": md("Tone", "How we sound", "Three lines we would never write"),
            "voice/winning-ads.md": md("Ads that worked", "Opening, script, result, date"),
        },
    },
    "product-visuals": {
        "about": "The reference an image model gets ahead of any prompt for a product being worn or used, with the pose, the camera position and the lighting decided up front.",
        "files": {
            "brand.md": md("Brand", "Products and fabrics or materials", "Who wears or uses it", "Mood words", "Never"),
            "poses/poses.md": md("Poses", "Standing", "Walking", "Seated", "Close detail"),
            "camera/angles.md": md("Camera angles", "Angle, lens feel, when it reads well on a phone"),
            "light/presets.md": md("Light", "Preset, look, which kind of brand it suits"),
            "references/ads.csv": "brand_kind,format,shot,pose,angle,light,days_running,link\n",
            "rules/prompt-template.md": "# Prompt template\n\nProduct (exact name, material, colour) · who wears it · pose · camera angle · light · setting · framing · what must stay true to the product photo\n\n" + F + "\n",
            "rules/checks.md": "# Image checks before anything is published\n\n- The product matches the product photo (colour, cut, logo, texture).\n- Hands, faces and fabric folds look physical.\n- Light direction is the same on the person and the product.\n- Nothing is claimed in the image that the product page doesn't support.\n- A person approves every image.\n",
        },
    },
    "team-os": {
        "about": "One assistant per teammate, all reading the same memory, with a coordinator that keeps them in step from first signal to signed deal.",
        "files": {
            "shared-memory/context.md": md("Context", "ICP", "Tone", "Prices and the discount limit", "Who approves what"),
            "shared-memory/deals.csv": "deal,company,owner,stage,value,next_step,last_touch\n",
            "shared-memory/decisions.md": md("Decisions", "Date, decision, why, who decided, when to revisit"),
            "shared-memory/feed.md": md("Team feed", "Date, assistant, what happened, link"),
            "workflows/discount-approval.md": "# Discount over the limit\n\nThe approver gets one card: seat count, annual price with and without the discount, the request as the buyer put it, what we receive for it, and the two most similar past deals. One approver, one reminder, then the deal owner hears. The reason is written down with the decision. An assistant never approves a discount.\n",
            "workflows/security-questionnaire.md": "# Security questionnaire\n\nEach question is answered from current documents (with the document and its date), marked to confirm when the source is over six months old or past answers disagree, or left open with a named owner and date. Never claim a certificate, control or policy the documents don't show. Keep approved answers for the next one.\n",
            "workflows/account-handover.md": "# New account owner\n\nFrom everything the team knows, each fact with who and where: how we found them, stage and value, price and who approved the discount, champion and signer, what we promised and by when, what they asked for, what nobody knows. Ends with one first action and a draft hello to the champion.\n",
            "workflows/weekly-pipeline.md": "# Weekly pipeline review\n\nDeals without a next step, deals quiet for two weeks, close dates passed, value changed since last week. Each with the owner and one proposed action.\n",
        },
    },
}


def make(a):
    k = KINDS[a.kind]
    out = pathlib.Path(a.out)
    files = dict(k["files"])
    files["README.md"] = f"# {a.kind} brain\n\n{k['about']}\n\nFill every file that still holds the fill-in marker. Every fact gets a source and a date. A person approves anything that goes out.\n"
    files["upkeep.md"] = UPKEEP
    clash = [p for p in files if (out / p).exists()]
    if clash and not a.force:
        raise ValueError(f"{len(clash)} file(s) already exist in {out} (first: {clash[0]}); use --force to overwrite")
    for p, text in files.items():
        f = out / p
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text, encoding="utf-8")
    print(f"Wrote {len(files)} file(s) for the {a.kind} brain in {out}.")
    return 0


def check(a):
    d = pathlib.Path(a.dir)
    missing, unfilled = [], []
    for p in list(KINDS[a.kind]["files"]) + ["README.md", "upkeep.md"]:
        f = d / p
        if not f.exists():
            missing.append(p)
        elif F in f.read_text(encoding="utf-8", errors="replace"):
            unfilled.append(p)
        elif f.suffix == ".csv" and len(f.read_text(encoding="utf-8").strip().splitlines()) < 2:
            unfilled.append(p + " (no rows yet)")
    for p in missing:
        print("  MISSING " + p)
    for p in unfilled:
        print("  TO FILL " + p)
    print(f"{len(missing)} missing, {len(unfilled)} still to fill.")
    return 1 if missing or unfilled else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = ap.add_subparsers(dest="cmd", required=True)
    s.add_parser("list")
    p = s.add_parser("make"); p.add_argument("--kind", required=True, choices=sorted(KINDS)); p.add_argument("--out", required=True); p.add_argument("--force", action="store_true")
    p = s.add_parser("check"); p.add_argument("--kind", required=True, choices=sorted(KINDS)); p.add_argument("--dir", required=True)
    a = ap.parse_args()
    try:
        if a.cmd == "list":
            for k in sorted(KINDS):
                print(f"{k:16} {KINDS[k]['about']}")
            return 0
        return make(a) if a.cmd == "make" else check(a)
    except (OSError, ValueError) as e:
        print(f"bad input: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
