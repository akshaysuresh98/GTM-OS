# Signal DM system

Never message a cold list. Score each person who just did something, write to the ones who clear the bar, and follow up three times with something new each time.

> Please read the [Disclaimer](#disclaimer) before using this with real data or real people.

## The team

| Role | Runs | Hands to |
|---|---|---|
| Signal finder | daily | scorer |
| Scorer | per person | writer, at the bar or above |
| Writer | per person | a person to approve |
| Follow-ups and replies | daily | a person to approve |

Each role's rules, what it never does and where a person decides are in [skills/signal-dm-system/SKILL.md](skills/signal-dm-system/SKILL.md).

## Try it

```bash
bash signal-dm-system/examples/run-example.sh
```

It runs every check in the skill on made-up sample files, starting with the job list: a named owner for every job, an approver for anything that writes, sends or spends, a cap on paid jobs and output that waits for review. `skills/signal-dm-system/examples/` shows what a finished result looks like.

## Use it

1. Fill `skills/signal-dm-system/templates/context.md`, or point the team at a [company-brain](../company-brain/) folder.
2. Edit the job list with your owners, approvers and times, and run the lint again.
3. Set up one role at a time in the agent app you use, test it on about ten records by hand, then schedule it.
4. Run the checks from the skill's folder (`cd signal-dm-system/skills/signal-dm-system`). They work as written on the sample files; put your own export in their place:

```bash
python3 scripts/schedule_check.py lint --jobs templates/jobs.csv                   # the schedule: owners, approvers, caps
python3 scripts/lead_tracker.py check --tracker examples/leads.csv --never examples/never.csv --waits 3,4,7 --today 2026-12-21   # who is due on day 3, 7 and 14; reused angles; never-contact
python3 scripts/draft_gate.py check examples/dm.txt --type linkedin --proof examples/proof.md      # length, one question, no link, no unsourced figure
python3 scripts/draft_gate.py check examples/invite-note.txt --type note                           # an invite note: under 200 characters
```

## Disclaimer

Provided as is under GPL-3.0, with no warranty. The team drafts and proposes; a person approves every send, post, publish, CRM change and budget change. Follow each platform's rules and the email, data-protection and advertising-disclosure law where you operate. AI output can be wrong, so keep the human review steps. Not legal advice. Not affiliated with or endorsed by any tool vendor.
