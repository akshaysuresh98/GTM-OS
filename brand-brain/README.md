# Brand brain

A chat model forgets the brand every time. This brain gives it the catalog, the rules and the winners, so a request turns into on-brand drafts that a person picks from.

> Please read the [Disclaimer](#disclaimer) before using this with real data or real people.

## The team

| Role | Runs | Hands to |
|---|---|---|
| Moodboard agent | per request | a person: pick a direction |
| Visual agent | after a direction is picked | a person: approve assets |

Each role's rules, what it never does and where a person decides are in [skills/brand-brain/SKILL.md](skills/brand-brain/SKILL.md).

## Try it

```bash
bash brand-brain/examples/run-example.sh
```

It checks the team's starting job list (`skills/brand-brain/templates/jobs.csv`): a named owner for every job, an approver for anything that writes, sends or spends, a cap on paid jobs and output that waits for review.

## Use it

1. Fill `skills/brand-brain/templates/context.md`, or point the team at a [company-brain](../company-brain/) folder.
2. Edit the job list with your owners, approvers and times, and run the lint again.
3. Set up one role at a time in the agent app you use, test it on about ten records by hand, then schedule it.
4. Run the checks from the GTM-OS root:

```bash
python3 company-brain/skills/company-brain/scripts/brain_scaffold.py make --kind brand --out ./brand-brain
python3 company-brain/skills/company-brain/scripts/brain_scaffold.py check --kind brand --dir ./brand-brain
```

## Disclaimer

Provided as is under GPL-3.0, with no warranty. The team drafts and proposes; a person approves every send, post, publish, CRM change and budget change. Follow each platform's rules and the email, data-protection and advertising-disclosure law where you operate. AI output can be wrong, so keep the human review steps. Not legal advice. Not affiliated with or endorsed by any tool vendor.
