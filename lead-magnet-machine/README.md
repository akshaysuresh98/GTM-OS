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

It runs every check in the skill on made-up sample files, starting with the job list: a named owner for every job, an approver for anything that writes, sends or spends, a cap on paid jobs and output that waits for review. `skills/lead-magnet-machine/examples/` shows what a finished result looks like.

## Use it

1. Fill `skills/lead-magnet-machine/templates/context.md`, or point the team at a [company-brain](../company-brain/) folder.
2. Edit the job list with your owners, approvers and times, and run the lint again.
3. Set up one role at a time in the agent app you use, test it on about ten records by hand, then schedule it.
4. Run the checks from the skill's folder (`cd lead-magnet-machine/skills/lead-magnet-machine`). They work as written on the sample files; put your own export in their place:

```bash
python3 scripts/schedule_check.py lint --jobs templates/jobs.csv                   # the schedule: owners, approvers, caps
python3 scripts/content_numbers.py outliers --items examples/niche-posts.csv --x 3 --days 30 --min-accounts 1 --today 2026-12-21   # posts far above their author's usual
python3 scripts/draft_gate.py check examples/post.txt --type post --proof examples/proof.md
python3 scripts/draft_gate.py check examples/dm-tier1.txt --type reply --proof examples/proof.md
python3 scripts/slop_check.py examples/post.txt
```

## Disclaimer

Provided as is under GPL-3.0, with no warranty. The team drafts and proposes; a person approves every send, post, publish, CRM change and budget change. Follow each platform's rules and the email, data-protection and advertising-disclosure law where you operate. AI output can be wrong, so keep the human review steps. Not legal advice. Not affiliated with or endorsed by any tool vendor.
