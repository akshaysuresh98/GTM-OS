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

It runs every check in the skill on made-up sample files, starting with the job list: a named owner for every job, an approver for anything that writes, sends or spends, a cap on paid jobs and output that waits for review. `skills/team-memory-onboarding/examples/` shows what a finished result looks like.

## Use it

1. Fill `skills/team-memory-onboarding/templates/context.md`, or point the team at a [company-brain](../company-brain/) folder.
2. Edit the job list with your owners, approvers and times, and run the lint again.
3. Set up one role at a time in the agent app you use, test it on about ten records by hand, then schedule it.
4. Run the checks from the skill's folder (`cd team-memory-onboarding/skills/team-memory-onboarding`). They work as written on the sample files; put your own export in their place:

```bash
python3 scripts/schedule_check.py lint --jobs templates/jobs.csv                   # the schedule: owners, approvers, caps
python3 scripts/brain_scaffold.py check --kind sales --dir templates/team-memory         # exit 1: the empty layout still has everything to fill
python3 scripts/draft_gate.py check examples/first-draft.txt --type first-email --proof examples/proof.md
```

## Disclaimer

Provided as is under GPL-3.0, with no warranty. The team drafts and proposes; a person approves every send, post, publish, CRM change and budget change. Follow each platform's rules and the email, data-protection and advertising-disclosure law where you operate. AI output can be wrong, so keep the human review steps. Not legal advice. Not affiliated with or endorsed by any tool vendor.
