# Lead magnet machine

Posts that bring leads are built, not improvised: from what buyers already read, from a real insight or a timely topic with its evidence, and from a giveaway worth asking for. Commenters are tiered before anyone gets a message.

> Please read the [Disclaimer](#disclaimer) before using this with real data or real people.

## The team

| Role | Runs | Hands to |
|---|---|---|
| Business model | once, then quarterly | scanner |
| Scanner | weekly | content analyst |
| Content analyst | weekly | writer |
| Writer and visual | per post | a person to approve |
| Commenter desk | after each post | a person to approve |

Each role's rules, what it never does and where a person decides are in [skills/lead-magnet-machine/SKILL.md](skills/lead-magnet-machine/SKILL.md).

## Try it

```bash
bash lead-magnet-machine/examples/run-example.sh
```

It checks the team's starting job list (`skills/lead-magnet-machine/templates/jobs.csv`): a named owner for every job, an approver for anything that writes, sends or spends, a cap on paid jobs and output that waits for review.

## Use it

1. Fill `skills/lead-magnet-machine/templates/context.md`, or point the team at a [company-brain](../company-brain/) folder.
2. Edit the job list with your owners, approvers and times, and run the lint again.
3. Set up one role at a time in the agent app you use, test it on about ten records by hand, then schedule it.
4. Run the checks from the GTM-OS root:

```bash
python3 growth-plays/skills/growth-plays/scripts/content_numbers.py outliers --items posts.csv
python3 signal-engine/skills/signal-engine/scripts/draft_gate.py check dm.txt --type linkedin --proof proof.md
python3 signal-engine/skills/signal-engine/scripts/slop_check.py post.txt
```

## Disclaimer

Provided as is under GPL-3.0, with no warranty. The team drafts and proposes; a person approves every send, post, publish, CRM change and budget change. Follow each platform's rules and the email, data-protection and advertising-disclosure law where you operate. AI output can be wrong, so keep the human review steps. Not legal advice. Not affiliated with or endorsed by any tool vendor.
