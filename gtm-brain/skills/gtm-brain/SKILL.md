---
name: gtm-brain
description: "One memory for the whole go-to-market, where every file uses one company name and domain, so a single account's signals, people and earlier calls connect: companies with owner and stage, call notes, signals, people (champions, buyers, blockers), value proposition, competitors, company and personal preferences, lessons and which skills get used. An outreach agent and an ops agent read it. Use when several teams and agents need the same context."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.0.0"
  part-of: gtm-os
---

# GTM brain

A folder of notes only becomes a brain when the pieces are joined, each agent knows which files to read before it acts, and someone keeps it current. This one is built around those three things.

## Start by asking
1. Which system is the source of truth for companies and owners?
2. Who owns the value proposition and the competitor notes?
3. Where do agents answer questions (chat, CRM), and who approves their messages?

## The team
| Role | Runs | Hands to |
|---|---|---|
| Outreach agent | on request or per signal | a person to approve |
| Ops agent | on request | the person who asked |
| Upkeep | Friday | a person: proposed brain changes |

## Role rules
### Outreach agent
- Reads the account's whole history before writing; uses the one-line value proposition; drafts only.

### Ops agent
- Answers where a deal stands from the files, naming the file and date behind each fact; says plainly when the brain doesn't know.

### Upkeep
- Checks every file uses the same company name and domain; adds lessons with the evidence; logs which skills were used and for what.

## The brain
`templates/brain/` holds the empty layout (made with the brain scaffold, kind `gtm`). Fill the files that still carry the fill-in marker, starting with the ones a website can't teach you. Each fact gets a source and a date, and `upkeep.md` in that folder is the weekly pass.

## Checks
```bash
python3 company-brain/skills/company-brain/scripts/brain_scaffold.py make --kind gtm --out ./gtm-brain
python3 company-brain/skills/company-brain/scripts/brain_scaffold.py check --kind gtm --dir ./gtm-brain
```

## Never
- Send, publish, launch or change anything outside the brain without a person's yes on that exact item.
- Write a fact into the brain without its source and date, or overwrite a fact a person confirmed without saying so.

Run the checks from the GTM-OS root. Every role reads one shared [company-brain](../../../company-brain/); the job list goes through [agent-teams](../../../agent-teams/)'s schedule check before anything runs on a schedule.
