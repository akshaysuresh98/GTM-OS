# LinkedIn lead gen team

Cramming lead generation into a single assistant tends to flatten every message to the middle. This setup gives a dozen agents one job each under a single principle: no lead hears from us until there's a genuine reason for them to answer. A person approves each note, message and booking.

> Please read the [Disclaimer](#disclaimer) before using this with real data or real people.

## The team

| Step | Role | Hands to |
|---|---|---|
| Find | ICP builder | everyone (the ICP card) |
| Find | Signal finder | list builder |
| Find | List builder | enricher |
| Find | Enricher | researcher |
| Reach | Researcher | note writer |
| Reach | Note writer | first message, once they accept |
| Reach | First message | follow-ups after 24 hours, or reply handler |
| Reach | Follow-ups | reply handler |
| Convert | Reply handler | call booker for the interested |
| Convert | Call booker | the CRM and the team |
| Feed | Giveaway posts | signal finder (every commenter is a signal) |
| Learn | Reporter | the team, every Monday |

Each role's rules, what it never does and where a person decides are in [skills/linkedin-lead-gen-team/SKILL.md](skills/linkedin-lead-gen-team/SKILL.md).

## Try it

```bash
bash linkedin-lead-gen-team/examples/run-example.sh
```

It checks the team's starting job list (`skills/linkedin-lead-gen-team/templates/jobs.csv`): a named owner for every job, an approver for anything that writes, sends or spends, a cap on paid jobs and output that waits for review.

## Use it

1. Fill `skills/linkedin-lead-gen-team/templates/context.md`, or point the team at a [company-brain](../company-brain/) folder.
2. Edit the job list with your owners, approvers and times, and run the lint again.
3. Set up one role at a time in the agent app you use, test it on about ten records by hand, then schedule it.
4. Run the checks from the GTM-OS root:

```bash
python3 growth-plays/skills/growth-plays/scripts/own_history.py rate --history past-weeks.csv --current this-week.csv
python3 signal-engine/skills/signal-engine/scripts/draft_gate.py check note.txt --type linkedin --proof proof.md
python3 signal-engine/skills/signal-engine/scripts/slop_check.py drafts/*.md
python3 agent-teams/skills/agent-teams/scripts/schedule_check.py lint --jobs jobs.csv
```

## Disclaimer

Provided as is under GPL-3.0, with no warranty. The team drafts and proposes; a person approves every send, post, publish, CRM change and budget change. Follow each platform's rules and the email, data-protection and advertising-disclosure law where you operate. AI output can be wrong, so keep the human review steps. Not legal advice. Not affiliated with or endorsed by any tool vendor.
