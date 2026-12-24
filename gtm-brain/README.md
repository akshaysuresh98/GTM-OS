# GTM brain

A folder of notes only becomes a brain when the pieces are joined, each agent knows which files to read before it acts, and someone keeps it current. This one is built around those three things.

> Please read the [Disclaimer](#disclaimer) before using this with real data or real people.

## The team

| Role | Runs | Hands to |
|---|---|---|
| Outreach agent | on request or per signal | a person to approve |
| Ops agent | on request | the person who asked |
| Upkeep | Friday | a person: proposed brain changes |

Each role's rules, what it never does and where a person decides are in [skills/gtm-brain/SKILL.md](skills/gtm-brain/SKILL.md).

## Try it

```bash
bash gtm-brain/examples/run-example.sh
```

It runs every check in the skill on made-up sample files, starting with the job list: a named owner for every job, an approver for anything that writes, sends or spends, a cap on paid jobs and output that waits for review. `skills/gtm-brain/examples/` shows what a finished result looks like.

## Use it

1. Fill `skills/gtm-brain/templates/context.md`, or point the team at a [company-brain](../company-brain/) folder.
2. Edit the job list with your owners, approvers and times, and run the lint again.
3. Set up one role at a time in the agent app you use, test it on about ten records by hand, then schedule it.
4. Run the checks from the skill's folder (`cd gtm-brain/skills/gtm-brain`). They work as written on the sample files; put your own export in their place:

```bash
python3 scripts/schedule_check.py lint --jobs templates/jobs.csv                   # the schedule: owners, approvers, caps
python3 scripts/brain_scaffold.py check --kind gtm --dir templates/brain           # exit 1: lists what is still to fill in the empty layout
```

## Disclaimer

Provided as is under GPL-3.0, with no warranty. The team drafts and proposes; a person approves every send, post, publish, CRM change and budget change. Follow each platform's rules and the email, data-protection and advertising-disclosure law where you operate. AI output can be wrong, so keep the human review steps. Not legal advice. Not affiliated with or endorsed by any tool vendor.
