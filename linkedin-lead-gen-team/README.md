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

It runs every check in the skill on made-up sample files, starting with the job list: a named owner for every job, an approver for anything that writes, sends or spends, a cap on paid jobs and output that waits for review. `skills/linkedin-lead-gen-team/examples/` shows what a finished result looks like.

## Use it

1. Fill `skills/linkedin-lead-gen-team/templates/context.md`, or point the team at a [company-brain](../company-brain/) folder.
2. Edit the job list with your owners, approvers and times, and run the lint again.
3. Set up one role at a time in the agent app you use, test it on about ten records by hand, then schedule it.
4. Run the checks from the skill's folder (`cd linkedin-lead-gen-team/skills/linkedin-lead-gen-team`). They work as written on the sample files; put your own export in their place:

```bash
python3 scripts/schedule_check.py lint --jobs templates/jobs.csv                   # the schedule: owners, approvers, caps
python3 scripts/draft_gate.py check examples/invite-note.txt --type note                                  # under 200 characters, no link
python3 scripts/draft_gate.py check examples/first-message.txt --type linkedin --max-chars 600 --proof examples/proof.md
python3 scripts/slop_check.py examples/first-message.txt
python3 scripts/own_history.py rate --history examples/campaigns-history.csv --current examples/campaigns-now.csv   # exit 1: replies are fine, few are positive
```

## Disclaimer

Provided as is under GPL-3.0, with no warranty. The team drafts and proposes; a person approves every send, post, publish, CRM change and budget change. Follow each platform's rules and the email, data-protection and advertising-disclosure law where you operate. AI output can be wrong, so keep the human review steps. Not legal advice. Not affiliated with or endorsed by any tool vendor.
