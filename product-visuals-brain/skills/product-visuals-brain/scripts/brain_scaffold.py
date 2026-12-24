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


def md(title, *sections, note=""):
    out = [f"# {title}", ""] + ([note, ""] if note else [])
    for s in sections:
        out += [f"## {s}", F, ""]
    return "\n".join(out)


KINDS = {
    "abm": {
        "about": "Account-based work on every target account, not only the top few: what won before, who is in each buying group, which pages went out and who passed them on, and which signals really led to meetings.",
        "files": {
            "accounts/tiers.md": md("Tier rules", "Tier 1: size, sector, country, and what these accounts get", "Tier 2", "Tier 3", note="Filters anyone can apply without asking. Start from the traits at least 60% of won deals share."),
            "deals/won-and-lost.md": md("Won and lost deals", "Won (deal, size, cycle length, why we won, source)", "Lost (deal, who we lost to, why, source)", "What the wins share"),
            "accounts/accounts.csv": "account,domain,tier,owner,decision_maker,champion,users,signals,last_touch\n",
            "pages/pages.csv": "account,page_url,recipient,date_sent,viewers,first_view,unknown_viewers,latest_view,who_next\n",
            "calls/call-notes.md": md("Call notes", "Call (date, account, who joined)", "What they said, in their words", "Questions left open"),
            "positioning/positioning.md": md("Positioning", "What we do in one line", "Case studies we may name", "Numbers for the value calculator, with their source"),
            "signals/signal-yield.csv": "account,signal,acted_on,meeting\n",
            "agents/agents.md": "# Agents that read this brain\n\n| Agent | Reads | Writes | Stops at |\n|---|---|---|---|\n| Intent reader | tiers, accounts, signal yield | this week's accounts, each with its signal, link and date | the list; a person picks |\n| Brief writer | the account's row, call notes, won and lost deals | one page per account; blanks stay blank | the brief |\n| Page writer | the brief, positioning | the page and two short messages | a person's review; nothing goes out without a yes |\n| Upkeep | everything new this week | proposed changes with their source | a person's yes on each change |\n",
        },
    },
    "sales": {
        "about": "Buyer finding, research and first drafts that all draw on one record of your ICP, every past conversation and your writing voice.",
        "files": {
            "icp/icp.md": md("Who we sell to", "Companies that fit", "Who we turn down", "Evidence from won deals"),
            "offer/offer.md": md("Offer and proof", "What we sell, and what it doesn't do", "The one line", "Approved proof (customer, result, source, date)"),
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
            "accounts/call-notes.md": md("Call notes", "Call (date, company, domain, people)", "What they said, in their words", "Agreed next step, owner, date"),
            "graph/signals.md": md("Signals", "Hiring", "Funding", "Product use", note="One line each: company · domain · what happened · link · date. Write the company exactly as in accounts/companies.csv, so its signals, people and calls can be joined."),
            "graph/people.md": md("People", "Champions", "Buyers", "Blockers", note="One line each: name · title · company · domain · what we know · source and date. Work facts only."),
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
            "ads/tags.md": "# Ad tags\n\nEvery ad gets one value from each list. Change the lists to fit your account, then keep them fixed so batches compare.\n\n## Angle\nOne short name per promise, for example: saves time, fits anywhere, no more embarrassment.\n[fill in]\n\n## Format\ntalking head · demo · before and after · customer clip · list · static with text · carousel\n\n## Audience\nOne line per group you target.\n[fill in]\n\n## Awareness stage\nGo by the first line of the ad.\n- unaware: doesn't know they have the problem\n- problem: knows the problem, not that it can be fixed\n- solution: knows the kind of fix, not ours\n- product: knows ours, not convinced\n- most: ready, waiting for a reason\n",
            "ads/hypotheses.csv": "ad,launched,hypothesis,result_that_proves_it,what_a_loss_teaches\n",
            "verdicts/results.csv": "ad,days,spend,results,cost_per_result,verdict,deciding_number\n",
            "verdicts/decision-rules.md": "# Decision rules\n\n## Target cost per result, counted in the store or CRM\n[fill in]\n\n## Spend gate\nNo verdict before an ad has spent about twice the target. Under it, an ad is unread, not losing.\n[fill in the amount]\n\n## When to stop, rework or grow (starting rules)\n- **Stop:** past the gate with no result, or cost per result over 1.5 times the target.\n- **Rework:** above target but within 1.5 times. Change one thing.\n- **Grow:** on target three full days in a row. Raise by a fifth, then wait three days.\n- **Replace soon:** cost per result up three weeks running, or clicks falling while frequency rises.\n\nFull days only. Every stop, raise and launch waits for a person's yes.\n",
            "learnings/batches.md": md("Learnings", "Batch (dates, bet, result, lesson)"),
            "customers/reviews.md": md("Reviews", "Ours (exact words, link, date)", "Competitors' (exact words, link, date)"),
            "customers/calls.md": md("Calls and surveys", "Exact words, who, date"),
            "market/comments.md": md("Comments and forums", "Under our ads", "Community threads on the category"),
        },
    },
    "sale-season": {
        "about": "One playbook for a big sale season that ads, email, site, offer and support all run from, so no team promises what another doesn't show.",
        "files": {
            "promo/promo.md": "# The sale\n\n## Dates (start, end, last delivery date)\n[fill in]\n\n## Campaigns\nThe sale runs in its own campaign with its own budget. Evergreen campaigns stay on and keep about 70% of prospecting spend; change this only with last season's numbers in hand.\n[fill in the split and the reason]\n",
            "launch/day-one.md": "# Day-one ads\n\nLaunch with ads that have already sold. New ideas wait for day three.\n\n## Best evergreen ads of the last 30 days, with the sale line on top (ad, cost per sale, link)\n[fill in]\n\n## Last year's sale winners (ad, dates, cost per sale, what to update)\n[fill in]\n",
            "winners/winners.md": "# Winners\n\n**An ad gets its own ad set when** it is past the spend gate and on target for two full days during the sale (three outside it), and it takes more than half its ad set's spend or is starved by one that does.\n\n- Copy it across and leave the original running until the copy has two days on target.\n- Moving and still ads never share an ad set.\n- One winner per set. Its budget starts at what it already spends.\n- When it is under target for two days, it goes back to the test set, not into the bin.\n\n## Your changes to these rules\n[fill in]\n",
            "pacing/pacing.md": "# Pacing\n\n- Start raising a week or two before the sale, a fifth at a time, never more than one step a day.\n- Before each step, all guardrails pass on yesterday's full day.\n- On the last day, plan the way down: back to normal within three days of the end.\n\n## Start date and budget steps (date, daily budget, who approves)\n[fill in]\n",
            "email/email.md": "# Email\n\nThe deepest discount goes to the list and never to ads, so nobody learns to wait for an ad. Only people who agreed to marketing.\n\n## Deepest discount and flash sales (list only)\n[fill in]\n\n## Send calendar (date, who gets it, offer, link, product stock checked)\n[fill in]\n",
            "offer/offer.md": "# Offer\n\nOne wording, copied everywhere. If it changes, it changes here first, then on the site, in ads, in email and in support replies the same hour.\n\n## Offer wording\n[fill in]\n\n## Guarantee and returns wording\n[fill in]\n\n## Stock wording (only when true, with the number it is based on)\n[fill in]\n",
            "exit/exit.md": "# Ending the sale\n\n1. The day before it ends: list every ad, page, email flow and support reply that names the sale.\n2. At the end: switch those off, or swap in the season line below. No ad promises a price the site no longer has.\n3. Prospecting keeps the winning angle and drops the sale's name and price.\n4. The day after: read new customers, blended return, stock left and refunds against last season, and write three lessons.\n\n## The season line that replaces the sale\n[fill in]\n",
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
            "poses/poses.md": "# Poses\n\nA starting set. Keep the six to ten that suit the brand and delete the rest.\n\n## Standing\n- weight on one leg, three-quarter turn, looking away from camera\n- side on, product towards camera, hands empty\n- leaning on a wall, one shoulder forward\n\n## Walking\n- mid-step towards camera, product in the front third\n- walking away, head turned back\n\n## Seated\n- on a step or low wall, elbows on knees\n- on a chair turned sideways, product on the lap or beside it\n\n## Close detail\n- hands using the part people ask about\n- seam, fastening or texture filling the frame\n- the product flat, straight from above\n\n## Not for this brand\n[fill in]\n",
            "camera/angles.md": "# Camera angles\n\n| Angle | Lens feel | On a phone |\n|---|---|---|\n| eye level, full figure | natural, 50 mm | reads well if the figure fills four fifths of the height |\n| hip height, looking slightly up | 35 mm, close | makes bags, trousers and shoes the subject |\n| straight on, waist up | 85 mm, soft background | best for tops, jewellery and faces |\n| from above, flat | no distortion | sets and contents; keep under seven objects |\n| macro | very shallow focus | texture and fastenings; one per set |\n\n## The brand's defaults (pick two or three)\n[fill in]\n",
            "light/presets.md": "# Light\n\n| Preset | Look | Suits |\n|---|---|---|\n| window from the left | soft, one side darker, true colours | everyday clothes, homeware, skincare |\n| open shade outdoors | even, no hard shadows | outdoor and travel products |\n| low sun behind | warm rim, some flare | lifestyle; not for colour-critical shots |\n| hard sun, side | crisp shadow, high contrast | bold colours, sportswear |\n| studio, large soft light | clean, pale background | product pages and marketplaces |\n| on-camera flash | flat, direct, a little raw | youth and night-out brands |\n\n## The brand's defaults (pick two or three)\n[fill in]\n",
            "references/ads.csv": "brand_kind,format,shot,pose,angle,light,days_running,link\n",
            "rules/prompt-template.md": "# Prompt template\n\nFill every slot. An empty slot is a choice the image model makes for you.\n\n- **Product:** exact name, material, colour as on the product page\n- **Worn or used by:**\n- **Pose:** from poses/poses.md\n- **Camera:** from camera/angles.md\n- **Light:** from light/presets.md\n- **Setting:** place, surface, season\n- **Framing:** size, where the product sits, space left for text\n- **Must stay true to the attached photo:** colour, cut, logo, texture, number of straps, buttons and pockets\n- **Attached:** the product photo and one photo of it in use\n",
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
            "workflows/signals.md": "# Funding and hiring signals\n\nWeekday mornings. Raises from the last 60 days and live job ads for the work we help with, at companies that fit the ICP in shared-memory/context.md. Each one goes to the feed with company, what happened, link, date and who to contact. Skip customers, open deals in deals.csv and anyone contacted in the past 90 days. No signal today is a normal result.\n",
            "workflows/first-message.md": "# First message\n\nFrom one signal, to one person. Line one states the public event as a plain fact. One line on the problem it usually brings, in the buyer's words. One question. Under 90 words by email, under 300 characters on LinkedIn, no link, no meeting ask, no figure that isn't in shared-memory/context.md. Up to two follow-ups, three and five days apart, each with something new; any reply stops them. The draft goes to its approver; the assistant never sends.\n",
            "workflows/proposal-from-call.md": "# Proposal from call notes\n\nSame day. Their problem in their words, what we'll do, what is not included, price from the price list in shared-memory/context.md, proof we may use, timeline, the next step agreed on the call. Whatever the call left open (signer, start date, budget) appears as a question. A discount over the limit goes through discount-approval.md before the buyer sees it. The deal's row in deals.csv gets the new stage and next step once a person approves.\n",
            "workflows/quiet-deals.md": "# Quiet deals\n\nA deal is quiet after 14 days with no activity, or as soon as its next step has passed. For each: the last thing they said, one likely reason, and one draft with something new in it (an answer they were waiting for, a change on their side, a smaller next step). After two unanswered nudges, propose closing it with a date to look again. The deal's owner sends.\n",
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
