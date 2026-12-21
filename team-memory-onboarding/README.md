# Team memory onboarding

The memory is only as good as its first lesson. Teach it from the website, correct what it got wrong, and only then let it find buyers and draft outreach.

> Please read the [Disclaimer](#disclaimer) before using this with real data or real people.

## The team

| Role | Runs | Hands to |
|---|---|---|
| Learner | once, then monthly | a person to correct |
| Finder | each morning once approved | researcher |
| Researcher and writer | per buyer | a person to approve |

Each role's rules, what it never does and where a person decides are in [skills/team-memory-onboarding/SKILL.md](skills/team-memory-onboarding/SKILL.md).

## Try it

```bash
bash team-memory-onboarding/examples/run-example.sh
```

It checks the team's starting job list (`skills/team-memory-onboarding/templates/jobs.csv`): a named owner for every job, an approver for anything that writes, sends or spends, a cap on paid jobs and output that waits for review.

## Use it

1. Fill `skills/team-memory-onboarding/templates/context.md`, or point the team at a [company-brain](../company-brain/) folder.
2. Edit the job list with your owners, approvers and times, and run the lint again.
3. Set up one role at a time in the agent app you use, test it on about ten records by hand, then schedule it.
4. Run the checks from the GTM-OS root:

```bash
python3 company-brain/skills/company-brain/scripts/brain_scaffold.py make --kind sales --out ./team-memory
python3 company-brain/skills/company-brain/scripts/brain_scaffold.py check --kind sales --dir ./team-memory
```

## Disclaimer

Provided as is under GPL-3.0, with no warranty. The team drafts and proposes; a person approves every send, post, publish, CRM change and budget change. Follow each platform's rules and the email, data-protection and advertising-disclosure law where you operate. AI output can be wrong, so keep the human review steps. Not legal advice. Not affiliated with or endorsed by any tool vendor.
